import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from accounts.decorators import role_required
from accounts.models import Profile
from courses.models import Course, Enrollment

from .forms import BookingForm, ReviewForm, SlotForm
from .models import AvailabilitySlot, Booking, Review
from .notices import booking_changed, booking_requested, session_reviewed


def approved_tutors():
    return User.objects.filter(profile__role=Profile.TUTOR, profile__is_approved=True).select_related("profile")


def tutor_rating(tutor):
    return Review.objects.filter(booking__slot__tutor=tutor).aggregate(avg=Avg("rating"), count=Count("id"))


def sessions_per_week(tutor):
    today = timezone.localdate()
    weeks = []
    for i in range(7, -1, -1):
        last = today - datetime.timedelta(days=i * 7)
        first = last - datetime.timedelta(days=6)
        done = Booking.objects.filter(slot__tutor=tutor, status=Booking.DONE, slot__date__range=(first, last))
        weeks.append({"first": first, "last": last, "count": done.count()})
    return weeks


def slots_not_over(tutor):
    now = timezone.localtime()
    return AvailabilitySlot.objects.filter(tutor=tutor, is_removed=False).filter(
        Q(date__gt=now.date()) | Q(date=now.date(), end_time__gt=now.time())
    )


def upcoming_free_slots(tutor):
    now = timezone.localtime()
    slots = slots_not_over(tutor).exclude(date=now.date(), start_time__lte=now.time())
    return slots.exclude(bookings__status__in=[Booking.PENDING, Booking.CONFIRMED, Booking.DONE]).distinct()


def first_error(error):
    if hasattr(error, "message_dict"):
        for field_errors in error.message_dict.values():
            return field_errors[0]
    return error.messages[0]


def tutor_list(request):
    tutors = approved_tutors().annotate(
        rating=Avg("slots__bookings__review__rating"),
        course_count=Count("courses", filter=Q(courses__is_published=True), distinct=True),
    )
    q = request.GET.get("q", "").strip()
    for word in q.split():
        tutors = tutors.filter(
            Q(first_name__icontains=word) | Q(last_name__icontains=word)
            | Q(profile__specialization__icontains=word) | Q(profile__bio__icontains=word)
        )
    tutors = tutors.order_by("-rating", "first_name")
    for tutor in tutors:
        tutor.next_slot = upcoming_free_slots(tutor).first()
    return render(request, "tutoring/tutor_list.html", {"tutors": tutors, "q": q})


def tutor_detail(request, pk):
    tutor = get_object_or_404(approved_tutors(), pk=pk)
    reviews = Review.objects.filter(booking__slot__tutor=tutor).select_related("booking__student")
    courses = Course.objects.filter(tutor=tutor, is_published=True).annotate(lesson_count=Count("lessons")).order_by("-created_at")
    return render(request, "tutoring/tutor_detail.html", {
        "tutor": tutor,
        "rating": tutor_rating(tutor),
        "reviews": reviews[:10],
        "slots": upcoming_free_slots(tutor),
        "courses": courses,
    })


@role_required("student")
def book_slot(request, slot_id):
    slot = get_object_or_404(AvailabilitySlot.objects.select_related("tutor", "tutor__profile"), pk=slot_id)
    tutor = slot.tutor
    if not slot.tutor_is_approved():
        messages.error(request, "This tutor is not available for bookings.")
        return redirect("tutor_list")
    try:
        Booking(student=request.user, slot=slot).clean()
    except ValidationError as e:
        messages.error(request, first_error(e))
        return redirect("tutor_detail", pk=tutor.pk)
    courses = Course.objects.filter(tutor=tutor, enrollments__student=request.user)
    if request.method == "POST":
        form = BookingForm(request.POST, courses=courses)
        form.instance.student = request.user
        form.instance.slot = slot
        if form.is_valid():
            booking = form.save(commit=False)
            try:
                booking.book()
            except ValidationError as e:
                messages.error(request, first_error(e))
                return redirect("tutor_detail", pk=tutor.pk)
            messages.success(request, booking_requested(booking))
            return redirect("my_bookings")
        messages.error(request, "Please fix the errors below.")
    else:
        initial = {}
        course_id = request.GET.get("course", "")
        if course_id.isdecimal() and courses.filter(pk=int(course_id)).exists():
            initial["course"] = int(course_id)
        form = BookingForm(courses=courses, initial=initial)
    return render(request, "tutoring/book_slot.html", {"slot": slot, "tutor": tutor, "form": form})


@role_required("student")
def my_bookings(request):
    bookings = Booking.objects.filter(student=request.user).select_related("slot", "slot__tutor", "course", "review")
    bookings = bookings.order_by("-slot__date", "-slot__start_time")
    status = request.GET.get("status", "")
    if status in dict(Booking.STATUS_CHOICES):
        bookings = bookings.filter(status=status)
    return render(request, "tutoring/my_bookings.html", {
        "bookings": bookings,
        "status": status,
        "statuses": Booking.STATUS_CHOICES,
    })


@login_required
def booking_update(request, pk):
    if request.method != "POST":
        return redirect("home")
    booking = get_object_or_404(
        Booking.objects.select_related("slot", "slot__tutor", "student"),
        Q(student=request.user) | Q(slot__tutor=request.user),
        pk=pk,
    )
    new_status = request.POST.get("status", "")
    if new_status not in dict(Booking.STATUS_CHOICES):
        messages.error(request, "Unknown booking status.")
    else:
        try:
            old_status = booking.change_status(new_status, request.user)
        except ValidationError as e:
            messages.error(request, first_error(e))
        else:
            messages.success(request, booking_changed(booking, old_status))
    if request.user.id == booking.slot.tutor_id:
        return redirect("tutor_bookings")
    return redirect("my_bookings")


@role_required("student")
def review_create(request, pk):
    booking = get_object_or_404(Booking.objects.select_related("slot__tutor"), pk=pk, student=request.user)
    if booking.status != Booking.DONE:
        messages.error(request, "You can review only after the session is done.")
        return redirect("my_bookings")
    if Review.objects.filter(booking=booking).exists():
        messages.error(request, "You already reviewed this session.")
        return redirect("my_bookings")
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.booking = booking
            try:
                review.full_clean()
                review.save()
            except ValidationError as e:
                messages.error(request, first_error(e))
                return redirect("my_bookings")
            except IntegrityError:
                messages.error(request, "You already reviewed this session.")
                return redirect("my_bookings")
            messages.success(request, session_reviewed(review))
            if not booking.slot.tutor_is_approved():
                return redirect("my_bookings")
            return redirect("tutor_detail", pk=booking.slot.tutor_id)
        messages.error(request, "Your review was not saved.")
    else:
        form = ReviewForm()
    return render(request, "tutoring/review_form.html", {"form": form, "booking": booking})


@role_required("tutor")
def tutor_dashboard(request):
    tutor = request.user
    bookings = Booking.objects.filter(slot__tutor=tutor)
    counts = {}
    for code, label in Booking.STATUS_CHOICES:
        counts[code] = bookings.filter(status=code).count()
    requests = bookings.filter(status=Booking.PENDING).select_related("slot")
    upcoming = bookings.filter(status=Booking.CONFIRMED, slot__in=slots_not_over(tutor))
    upcoming = upcoming.select_related("slot", "student").order_by("slot__date", "slot__start_time")[:5]
    reviews = Review.objects.filter(booking__slot__tutor=tutor).select_related("booking__student")[:5]
    courses = Course.objects.filter(tutor=tutor)
    today = timezone.localdate()
    week = []
    for i in range(7):
        day = today + datetime.timedelta(days=i)
        slots = AvailabilitySlot.objects.filter(tutor=tutor, date=day, is_removed=False).prefetch_related("bookings__student")
        week.append({"date": day, "slots": slots})
    weeks = sessions_per_week(tutor)
    return render(request, "tutoring/dashboard.html", {
        "week": week,
        "weeks": weeks,
        "session_total": sum(item["count"] for item in weeks),
        "top_courses": courses.annotate(student_total=Count("enrollments")).order_by("-student_total", "title")[:5],
        "course_count": courses.count(),
        "published_count": courses.filter(is_published=True).count(),
        "student_count": Enrollment.objects.filter(course__tutor=tutor).values("student").distinct().count(),
        "booking_count": bookings.count(),
        "counts": counts,
        "waiting": len([b for b in requests if not b.is_expired()]),
        "rating": tutor_rating(tutor),
        "upcoming": upcoming,
        "reviews": reviews,
        "profile": tutor.profile,
    })


@role_required("tutor")
def tutor_bookings(request):
    bookings = Booking.objects.filter(slot__tutor=request.user).select_related("slot", "student", "course", "review")
    bookings = bookings.order_by("-slot__date", "-slot__start_time")
    status = request.GET.get("status", "")
    if status in dict(Booking.STATUS_CHOICES):
        bookings = bookings.filter(status=status)
    return render(request, "tutoring/tutor_bookings.html", {
        "bookings": bookings,
        "status": status,
        "statuses": Booking.STATUS_CHOICES,
    })


@role_required("tutor")
def tutor_slots(request):
    if request.method == "POST":
        form = SlotForm(request.POST)
        form.instance.tutor = request.user
        with transaction.atomic():
            User.objects.select_for_update().get(pk=request.user.pk)
            added = form.is_valid()
            if added:
                form.save()
        if added:
            messages.success(request, "Time slot added.")
            return redirect("tutor_slots")
        messages.error(request, "The time slot was not added.")
    else:
        form = SlotForm()
    slots = slots_not_over(request.user).prefetch_related("bookings__student")
    return render(request, "tutoring/tutor_slots.html", {"form": form, "slots": slots})


@role_required("tutor")
def slot_delete(request, pk):
    slot = get_object_or_404(AvailabilitySlot, pk=pk, tutor=request.user, is_removed=False)
    if request.method == "POST":
        with transaction.atomic():
            slot = get_object_or_404(AvailabilitySlot.objects.select_for_update(), pk=pk)
            free = slot.is_free()
            if free and slot.bookings.exists():
                slot.is_removed = True
                slot.save()
            elif free:
                slot.delete()
        if free:
            messages.success(request, "Time slot deleted.")
        else:
            messages.error(request, "This slot has a booking. Cancel the booking first.")
        return redirect("tutor_slots")
    return render(request, "confirm_delete.html", {
        "object_name": slot.date.strftime("%A, %b %d") + ", " + slot.start_time.strftime("%H:%M") + " - " + slot.end_time.strftime("%H:%M"),
        "kind": "time slot",
        "cancel_url": reverse("tutor_slots"),
        "warning": "",
    })


@login_required
def notifications(request):
    items = request.user.notifications.all()[:50]
    unread_ids = list(request.user.notifications.filter(is_read=False).values_list("id", flat=True))
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, "tutoring/notifications.html", {"items": items, "unread_ids": unread_ids})
