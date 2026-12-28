from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

COVER_STARTS = {
    "png": b"\x89PNG",
    "jpg": b"\xff\xd8\xff",
    "jpeg": b"\xff\xd8\xff",
    "webp": b"RIFF",
}
COVER_MAX_SIZE = 5 * 1024 * 1024


class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=70, unique=True, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Course(models.Model):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    LEVEL_CHOICES = [
        (BEGINNER, "Beginner"),
        (INTERMEDIATE, "Intermediate"),
        (ADVANCED, "Advanced"),
    ]

    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="courses")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="courses")
    title = models.CharField(max_length=120)
    description = models.TextField()
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default=BEGINNER)
    price = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    cover = models.FileField(upload_to="covers/", blank=True)
    is_published = models.BooleanField(default=False)
    students = models.ManyToManyField(settings.AUTH_USER_MODEL, through="Enrollment", related_name="enrolled_courses")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        old = Course.objects.filter(pk=self.pk).values_list("cover", flat=True).first()
        super().save(*args, **kwargs)
        if old and old != self.cover.name:
            self.cover.storage.delete(old)

    def delete(self, *args, **kwargs):
        old = self.cover.name
        result = super().delete(*args, **kwargs)
        if old:
            self.cover.storage.delete(old)
        return result

    def clean(self):
        self.clean_cover()
        if self.tutor_id is None:
            return
        profile = getattr(self.tutor, "profile", None)
        if profile is None or not profile.is_tutor():
            raise ValidationError("Only tutors can have courses.")

    def clean_cover(self):
        if not self.cover or self.cover._committed:
            return
        ending = self.cover.name.split(".")[-1].lower()
        if ending not in COVER_STARTS:
            raise ValidationError({"cover": "Use a PNG, JPG or WebP picture."})
        if self.cover.size > COVER_MAX_SIZE:
            raise ValidationError({"cover": "The picture is larger than 5 MB."})
        self.cover.seek(0)
        start = self.cover.read(12)
        self.cover.seek(0)
        real = start.startswith(COVER_STARTS[ending])
        if ending == "webp" and start[8:] != b"WEBP":
            real = False
        if not real:
            raise ValidationError({"cover": "This file is not a real picture."})

    def get_absolute_url(self):
        return reverse("course_detail", args=[self.pk])

    def number_lessons(self):
        for number, lesson in enumerate(self.lessons.all(), 1):
            if lesson.order != number:
                lesson.order = number
                lesson.save()


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=120)
    content = models.TextField()
    order = models.PositiveIntegerField(default=1)
    duration_minutes = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(fields=["course", "order"], name="unique_lesson_order"),
        ]

    def __str__(self):
        return str(self.order) + ". " + self.title

    def clean(self):
        if self.order == 0:
            raise ValidationError({"order": "Order starts from 1."})
        if self.duration_minutes == 0:
            raise ValidationError({"duration_minutes": "A lesson takes at least 1 minute."})


class Enrollment(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    completed_lessons = models.ManyToManyField(Lesson, blank=True, related_name="completed_by")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-enrolled_at"]
        constraints = [
            models.UniqueConstraint(fields=["student", "course"], name="unique_enrollment"),
        ]

    def __str__(self):
        return self.student.username + " in " + self.course.title

    def clean(self):
        if self.student_id is None:
            return
        profile = getattr(self.student, "profile", None)
        if profile is None or not profile.is_student():
            raise ValidationError("Only students can enroll in courses.")

    def progress(self):
        total = self.course.lessons.count()
        if total == 0:
            return 0
        done = self.completed_lessons.filter(course=self.course).count()
        percent = round(done / total * 100)
        if percent == 100 and done < total:
            return 99
        return percent

    def steps(self):
        done = self.completed_lessons.filter(course=self.course).count()
        steps = []
        for number in range(self.course.lessons.count()):
            steps.append(number < done)
        return steps

    def next_lesson(self):
        done_ids = list(self.completed_lessons.values_list("id", flat=True))
        return self.course.lessons.exclude(id__in=done_ids).first()

    def open_ids(self):
        ids = list(self.completed_lessons.values_list("id", flat=True))
        lesson = self.next_lesson()
        if lesson:
            ids.append(lesson.id)
        return ids
