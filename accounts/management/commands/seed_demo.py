import datetime

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.demo_lessons import LESSONS
from accounts.models import Profile
from courses.models import Category, Course, Enrollment, Lesson
from tutoring.models import AvailabilitySlot, Booking, Review

PASSWORD = "EduLink2027"

TUTORS = [
    ("tutor", "Sara", "Hamdan", "Python and Django", 15, "Software engineer who teaches Python, Django and clean code. I like small examples that you can run right away."),
    ("tutor2", "Omar", "Khalil", "Mathematics", 12, "Math teacher for ten years. Calculus, linear algebra and discrete math explained step by step."),
    ("tutor3", "Lina", "Masri", "English writing", 10, "I help students write clear reports and emails in English."),
]

COURSES = [
    ("tutor3", "Languages", "Writing better reports", "beginner", 0, "Plan, write and edit short reports that people actually read."),
    ("tutor3", "Languages", "Professional email in English", "beginner", 5, "Write polite and clear emails for university and work."),
    ("tutor2", "Mathematics", "Discrete math for IT students", "intermediate", 0, "Logic, sets, relations and counting, the math behind computer science."),
    ("tutor2", "Mathematics", "Calculus 1 made simple", "beginner", 10, "Limits, derivatives and their uses, explained with small solved examples."),
    ("tutor2", "Mathematics", "Linear algebra basics", "intermediate", 15, "Vectors, matrices, systems of equations and what they mean in practice."),
    ("tutor", "Web Development", "REST APIs with Django REST Framework", "advanced", 30, "Turn your Django models into a clean JSON API with serializers, permissions and token authentication."),
    ("tutor", "Programming", "Python from zero", "beginner", 0, "Start programming with Python. Variables, conditions, loops, functions and lists, with a small exercise after each idea."),
    ("tutor", "Web Development", "Django for beginners", "intermediate", 25, "Build a real website with Django. Models, views, templates, forms and the admin panel, ending with a deployed project."),
]

MORE_STUDENTS = [
    ("student3", "Huda", "Salem"),
    ("student4", "Adam", "Naji"),
    ("student5", "Mona", "Fares"),
    ("student6", "Tareq", "Odeh"),
]

MORE_ENROLLMENTS = {
    "Django for beginners": 4,
    "Python from zero": 3,
    "REST APIs with Django REST Framework": 2,
    "Calculus 1 made simple": 2,
    "Discrete math for IT students": 1,
    "Linear algebra basics": 1,
    "Professional email in English": 3,
    "Writing better reports": 1,
}

OLD_SESSIONS = {
    "tutor": (11, [3, 4, 2, 3, 1, 2, 1]),
    "tutor2": (12, [1, 2, 2, 1, 2, 1, 0]),
    "tutor3": (13, [1, 2, 0, 1, 1, 0, 0]),
}


class Command(BaseCommand):
    help = "Create demo accounts, courses, lessons, time slots and bookings"

    def make_user(self, username, first, last, email, role, approved=False, staff=False):
        user, created = User.objects.get_or_create(username=username, defaults={
            "first_name": first, "last_name": last, "email": email,
        })
        user.first_name = first
        user.last_name = last
        user.email = email
        user.set_password(PASSWORD)
        if staff:
            user.is_staff = True
            user.is_superuser = True
        user.save()
        if role:
            profile, created = Profile.objects.get_or_create(user=user, defaults={"role": role})
            profile.role = role
            profile.is_approved = approved
            profile.save()
        return user

    def add_old_sessions(self, tutor, students, hour, counts):
        now = timezone.now()
        for i, count in enumerate(counts):
            for n in range(count):
                age = datetime.timedelta(days=(i + 1) * 7 + n)
                date = timezone.localdate() - age
                slot = AvailabilitySlot.objects.create(tutor=tutor, date=date, start_time=datetime.time(hour, 0), end_time=datetime.time(hour + 1, 0))
                booking = Booking.objects.create(student=students[n], slot=slot, status=Booking.DONE)
                Booking.objects.filter(pk=booking.pk).update(created_at=now - age, updated_at=now - age)

    def handle(self, *args, **options):
        self.make_user("admin", "Site", "Admin", "admin@edulink.test", None, staff=True)
        tutors = {}
        for username, first, last, spec, rate, bio in TUTORS:
            user = self.make_user(username, first, last, username + "@edulink.test", Profile.TUTOR, approved=True)
            user.profile.specialization = spec
            user.profile.hourly_rate = rate
            user.profile.bio = bio
            user.profile.save()
            tutors[username] = user
        pending = self.make_user("newtutor", "Rami", "Saleh", "newtutor@edulink.test", Profile.TUTOR, approved=False)
        pending.profile.specialization = "Physics"
        pending.profile.hourly_rate = 8
        pending.profile.save()
        student = self.make_user("student", "Yara", "Nasser", "student@edulink.test", Profile.STUDENT)
        student2 = self.make_user("student2", "Khaled", "Aziz", "student2@edulink.test", Profile.STUDENT)

        courses = {}
        for username, category_name, title, level, price, description in COURSES:
            category, created = Category.objects.get_or_create(name=category_name)
            course, created = Course.objects.get_or_create(title=title, tutor=tutors[username], defaults={
                "category": category, "level": level, "price": price, "description": description, "is_published": True,
            })
            for i, (lesson_title, content) in enumerate(LESSONS[title]):
                Lesson.objects.update_or_create(course=course, order=i + 1, defaults={
                    "title": lesson_title,
                    "content": content,
                    "duration_minutes": 8 + i * 3,
                })
            courses[title] = course
        Category.objects.get_or_create(name="Design")
        Course.objects.get_or_create(title="Physics 101", tutor=pending, defaults={
            "category": Category.objects.get(name="Mathematics"), "level": "beginner", "price": 0,
            "description": "Waiting for the tutor to be approved.", "is_published": True,
        })

        enrollment, created = Enrollment.objects.get_or_create(student=student, course=courses["Django for beginners"])
        enrollment.completed_lessons.set(courses["Django for beginners"].lessons.all()[:2])
        Enrollment.objects.get_or_create(student=student, course=courses["Python from zero"])
        Enrollment.objects.get_or_create(student=student2, course=courses["Calculus 1 made simple"])

        today = timezone.localdate()
        for user in tutors.values():
            for day in range(1, 36):
                date = today + datetime.timedelta(days=day)
                if day > 7 and date.strftime("%a") not in ["Sun", "Wed"]:
                    continue
                for hour in (10, 14, 17):
                    start = datetime.time(hour, 0)
                    end = datetime.time(hour + 1, 0)
                    if not AvailabilitySlot.objects.filter(tutor=user, date=date, start_time__lt=end, end_time__gt=start).exists():
                        AvailabilitySlot.objects.create(tutor=user, date=date, start_time=start, end_time=end)

        if not Booking.objects.exists():
            past = today - datetime.timedelta(days=3)
            old_slot = AvailabilitySlot.objects.create(tutor=tutors["tutor"], date=past, start_time=datetime.time(16, 0), end_time=datetime.time(17, 0))
            done = Booking.objects.create(student=student, slot=old_slot, course=courses["Django for beginners"], status=Booking.DONE, note="My migration fails after I rename a field")
            Review.objects.create(booking=done, rating=5, comment="Very clear, she fixed my migration problem in ten minutes.")
            old_slot2 = AvailabilitySlot.objects.create(tutor=tutors["tutor2"], date=past, start_time=datetime.time(12, 0), end_time=datetime.time(13, 0))
            done2 = Booking.objects.create(student=student2, slot=old_slot2, status=Booking.DONE, note="Limits when both sides are zero")
            Review.objects.create(booking=done2, rating=4, comment="Good explanation, a bit fast.")
            old_slot3 = AvailabilitySlot.objects.create(tutor=tutors["tutor"], date=past - datetime.timedelta(days=1), start_time=datetime.time(18, 0), end_time=datetime.time(19, 0))
            Booking.objects.create(student=student, slot=old_slot3, status=Booking.DONE, note="When do I use extends and when include?")
            yesterday = today - datetime.timedelta(days=1)
            ended_slot = AvailabilitySlot.objects.create(tutor=tutors["tutor"], date=yesterday, start_time=datetime.time(15, 0), end_time=datetime.time(16, 0))
            Booking.objects.create(student=student2, slot=ended_slot, status=Booking.CONFIRMED, note="My first script does not run on Windows")
            next_slot = AvailabilitySlot.objects.filter(tutor=tutors["tutor"], date__gt=today).first()
            Booking.objects.create(student=student, slot=next_slot, course=courses["Django for beginners"], status=Booking.CONFIRMED, note="Lesson 5: my form saves twice when I refresh")
            pending_slot = AvailabilitySlot.objects.filter(tutor=tutors["tutor"], date__gt=today)[1]
            Booking.objects.create(student=student2, slot=pending_slot, status=Booking.PENDING, note="I know Python and want to start with Django. Where do I begin?")

        students = []
        for username, first, last in MORE_STUDENTS:
            students.append(self.make_user(username, first, last, username + "@edulink.test", Profile.STUDENT))
        for title, count in MORE_ENROLLMENTS.items():
            for user in students[:count]:
                Enrollment.objects.get_or_create(student=user, course=courses[title])
        if not Booking.objects.filter(student__in=students).exists():
            for username, (hour, counts) in OLD_SESSIONS.items():
                self.add_old_sessions(tutors[username], students, hour, counts)

        self.stdout.write(self.style.SUCCESS("Demo data ready. Password for every demo account: " + PASSWORD))
