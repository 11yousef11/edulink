from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Avg, Count, Max, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import role_required
from accounts.models import Profile

from .forms import CourseForm, LessonForm
from .models import Category, Course, Enrollment, Lesson


def visible_courses():
    return Course.objects.filter(
        is_published=True,
        tutor__profile__role=Profile.TUTOR,
        tutor__profile__is_approved=True,
    ).select_related("tutor", "category").annotate(lesson_count=Count("lessons", distinct=True)).order_by("-created_at")


def is_owner(user, course):
    return user.is_authenticated and course.tutor_id == user.id


def home(request):
    profile = getattr(request.user, "profile", None)
    if profile is not None and profile.is_tutor():
        return redirect("tutor_dashboard")
    if profile is not None and profile.is_student():
        return redirect("my_learning")
    courses = visible_courses()[:5]
    tutors = Profile.objects.filter(role=Profile.TUTOR, is_approved=True).select_related("user").annotate(
        rating=Avg("user__slots__bookings__review__rating"),
    ).order_by("-rating")[:3]
    stats = {
        "courses": visible_courses().count(),
        "tutors": Profile.objects.filter(role=Profile.TUTOR, is_approved=True).count(),
    }
    return render(request, "home.html", {"courses": courses, "tutors": tutors, "stats": stats})


def course_list(request):
    courses = visible_courses()
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    level = request.GET.get("level", "")
    for word in q.split():
        courses = courses.filter(
            Q(title__icontains=word) | Q(description__icontains=word)
            | Q(tutor__first_name__icontains=word) | Q(tutor__last_name__icontains=word)
        )
    if category:
        courses = courses.filter(category__slug=category)
    if level:
        courses = courses.filter(level=level)
    paginator = Paginator(courses, 6)
    page = paginator.get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "courses/course_list.html", {
        "page": page,
        "categories": Category.objects.all(),
        "levels": Course.LEVEL_CHOICES,
        "q": q,
        "category": category,
        "level": level,
        "query_string": params.urlencode(),
        "total": paginator.count,
    })


def course_detail(request, pk):
    course = get_object_or_404(Course.objects.select_related("tutor", "category", "tutor__profile"), pk=pk)
    enrollment = None
    done_ids = []
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    visible = visible_courses().filter(pk=pk).exists()
    if not visible and not is_owner(request.user, course) and enrollment is None:
        raise Http404("Course not found")
    lessons = course.lessons.all()
    next_lesson = lessons.first()
    open_ids = []
    if enrollment:
        done_ids = list(enrollment.completed_lessons.values_list("id", flat=True))
        open_ids = enrollment.open_ids()
        next_lesson = enrollment.next_lesson() or next_lesson
    total_minutes = 0
    for lesson in lessons:
        total_minutes += lesson.duration_minutes
    favorites = request.session.get("favorites", [])
    return render(request, "courses/course_detail.html", {
        "next_lesson": next_lesson,
        "course": course,
        "visible": visible,
        "lessons": lessons,
        "total_minutes": total_minutes,
        "enrollment": enrollment,
        "done_ids": done_ids,
        "open_ids": open_ids,
        "is_favorite": course.pk in favorites,
        "is_owner": is_owner(request.user, course),
        "student_count": course.enrollments.count(),
    })


@role_required("student")
def enroll(request, pk):
    if request.method != "POST":
        return redirect("course_detail", pk=pk)
    course = get_object_or_404(visible_courses(), pk=pk)
    if Enrollment.objects.filter(student=request.user, course=course).exists():
        messages.error(request, "You are already enrolled in this course.")
        return redirect("course_detail", pk=pk)
    try:
        Enrollment.objects.create(student=request.user, course=course)
    except IntegrityError:
        messages.error(request, "You are already enrolled in this course.")
        return redirect("course_detail", pk=pk)
    messages.success(request, "You are enrolled in " + course.title + ".")
    first = course.lessons.first()
    if first:
        return redirect("lesson_detail", pk=pk, lesson_id=first.pk)
    return redirect("course_detail", pk=pk)


def lesson_detail(request, pk, lesson_id):
    if not request.user.is_authenticated:
        messages.info(request, "Please log in to open lessons.")
        return redirect_to_login(request.get_full_path())
    course = get_object_or_404(Course, pk=pk)
    lesson = get_object_or_404(Lesson, pk=lesson_id, course=course)
    enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
    if enrollment is None and not is_owner(request.user, course):
        messages.error(request, "Enroll in the course first to open its lessons.")
        return redirect("course_detail", pk=pk)
    lessons = list(course.lessons.all())
    open_ids = [item.id for item in lessons]
    if enrollment:
        open_ids = enrollment.open_ids()
        if lesson.id not in open_ids:
            current = enrollment.next_lesson()
            messages.info(request, "Finish lesson " + str(current.order) + " first.")
            return redirect("lesson_detail", pk=pk, lesson_id=current.pk)
    index = lessons.index(lesson)
    previous_lesson = lessons[index - 1] if index > 0 else None
    next_lesson = lessons[index + 1] if index < len(lessons) - 1 else None
    done_ids = []
    if enrollment:
        done_ids = list(enrollment.completed_lessons.values_list("id", flat=True))
    return render(request, "courses/lesson_detail.html", {
        "course": course,
        "lesson": lesson,
        "lessons": lessons,
        "enrollment": enrollment,
        "done_ids": done_ids,
        "open_ids": open_ids,
        "previous_lesson": previous_lesson,
        "next_lesson": next_lesson,
        "position": index + 1,
    })


@role_required("student")
def lesson_done(request, pk, lesson_id):
    if request.method != "POST":
        return redirect("lesson_detail", pk=pk, lesson_id=lesson_id)
    enrollment = get_object_or_404(Enrollment, student=request.user, course_id=pk)
    lesson = get_object_or_404(Lesson, pk=lesson_id, course_id=pk)
    if lesson.id not in enrollment.open_ids():
        return redirect("lesson_detail", pk=pk, lesson_id=lesson_id)
    enrollment.completed_lessons.add(lesson)
    messages.success(request, "Lesson completed. Progress: " + str(enrollment.progress()) + "%")
    next_lesson = enrollment.next_lesson() or lesson
    return redirect("lesson_detail", pk=pk, lesson_id=next_lesson.pk)


@role_required("student")
def my_learning(request):
    enrollments = Enrollment.objects.filter(student=request.user).select_related("course", "course__tutor", "course__category")
    current = None
    for enrollment in enrollments:
        if enrollment.next_lesson() is None:
            continue
        if current is None or (enrollment.progress() > 0 and current.progress() == 0):
            current = enrollment
    return render(request, "courses/my_learning.html", {"enrollments": enrollments, "current": current})


@role_required("student")
def favorite_toggle(request, pk):
    if request.method != "POST":
        return redirect("course_detail", pk=pk)
    course = get_object_or_404(visible_courses(), pk=pk)
    favorites = request.session.get("favorites", [])
    if course.pk in favorites:
        favorites.remove(course.pk)
        messages.info(request, "Removed from favorites.")
    else:
        favorites.append(course.pk)
        messages.success(request, "Added to favorites.")
    request.session["favorites"] = favorites
    next_url = request.POST.get("next")
    if next_url == "favorites":
        return redirect("favorites")
    return redirect("course_detail", pk=pk)


@role_required("student")
def favorites(request):
    ids = request.session.get("favorites", [])
    courses = visible_courses().filter(pk__in=ids)
    return render(request, "courses/favorites.html", {"courses": courses})


@role_required("tutor")
def tutor_courses(request):
    courses = Course.objects.filter(tutor=request.user).select_related("category").annotate(
        lesson_count=Count("lessons", distinct=True),
        student_count=Count("enrollments", distinct=True),
    ).order_by("-created_at")
    return render(request, "courses/tutor_courses.html", {"courses": courses})


@role_required("tutor")
def course_create(request):
    if request.method == "POST":
        form = CourseForm(request.POST, request.FILES)
        if form.is_valid():
            course = form.save(commit=False)
            course.tutor = request.user
            course.save()
            messages.success(request, "Course created. Now add its lessons.")
            return redirect("course_detail", pk=course.pk)
        messages.error(request, "Please fix the errors below.")
    else:
        form = CourseForm()
    return render(request, "courses/course_form.html", {"form": form, "title": "New course"})


@role_required("tutor")
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk, tutor=request.user)
    if request.method == "POST":
        form = CourseForm(request.POST, request.FILES, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, "Course updated.")
            return redirect("course_detail", pk=course.pk)
        messages.error(request, "Please fix the errors below.")
    else:
        form = CourseForm(instance=course)
    return render(request, "courses/course_form.html", {"form": form, "title": "Edit course", "course": course})


@role_required("tutor")
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk, tutor=request.user)
    if request.method == "POST":
        title = course.title
        course.delete()
        messages.success(request, "Course \"" + title + "\" deleted.")
        return redirect("tutor_courses")
    return render(request, "confirm_delete.html", {
        "object_name": course.title,
        "kind": "course",
        "cancel_url": course.get_absolute_url(),
        "warning": "All lessons and enrollments of this course will be deleted too.",
    })


@role_required("tutor")
def lesson_create(request, pk):
    course = get_object_or_404(Course, pk=pk, tutor=request.user)
    last_order = course.lessons.aggregate(last=Max("order"))["last"] or 0
    next_order = last_order + 1
    if request.method == "POST":
        form = LessonForm(request.POST, course=course)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            course.number_lessons()
            messages.success(request, "Lesson added.")
            return redirect("course_detail", pk=course.pk)
        messages.error(request, "Please fix the errors below.")
    else:
        form = LessonForm(course=course, initial={"order": next_order})
    return render(request, "courses/lesson_form.html", {"form": form, "course": course, "title": "New lesson"})


@role_required("tutor")
def lesson_edit(request, pk, lesson_id):
    course = get_object_or_404(Course, pk=pk, tutor=request.user)
    lesson = get_object_or_404(Lesson, pk=lesson_id, course=course)
    if request.method == "POST":
        form = LessonForm(request.POST, instance=lesson, course=course)
        if form.is_valid():
            form.save()
            course.number_lessons()
            messages.success(request, "Lesson updated.")
            return redirect("course_detail", pk=course.pk)
        messages.error(request, "Please fix the errors below.")
    else:
        form = LessonForm(instance=lesson, course=course)
    return render(request, "courses/lesson_form.html", {"form": form, "course": course, "title": "Edit lesson"})


@role_required("tutor")
def lesson_delete(request, pk, lesson_id):
    course = get_object_or_404(Course, pk=pk, tutor=request.user)
    lesson = get_object_or_404(Lesson, pk=lesson_id, course=course)
    if request.method == "POST":
        lesson.delete()
        course.number_lessons()
        messages.success(request, "Lesson deleted.")
        return redirect("course_detail", pk=course.pk)
    return render(request, "confirm_delete.html", {
        "object_name": lesson.title,
        "kind": "lesson",
        "cancel_url": course.get_absolute_url(),
        "warning": "Students lose the completion mark of this lesson.",
    })
