import datetime

from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, transaction
from django.utils import timezone


class AvailabilitySlot(models.Model):
    MIN_MINUTES = 15
    MAX_MINUTES = 240
    MAX_DAYS = 90

    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="slots")
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_removed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "start_time"]

    def __str__(self):
        return self.tutor.username + " " + str(self.date) + " " + self.start_time.strftime("%H:%M") + "-" + self.end_time.strftime("%H:%M")

    def starts_at(self):
        return timezone.make_aware(datetime.datetime.combine(self.date, self.start_time))

    def ends_at(self):
        return timezone.make_aware(datetime.datetime.combine(self.date, self.end_time))

    def has_started(self):
        return timezone.now() >= self.starts_at()

    def has_ended(self):
        return timezone.now() >= self.ends_at()

    def tutor_is_approved(self):
        profile = getattr(self.tutor, "profile", None)
        return profile is not None and profile.is_tutor() and profile.is_approved

    def active_booking(self):
        return self.bookings.exclude(status=Booking.CANCELLED).first()

    def is_free(self):
        return not self.bookings.exclude(status=Booking.CANCELLED).exists()

    def duration_minutes(self):
        return int((self.ends_at() - self.starts_at()).total_seconds() // 60)

    def clean(self):
        if self.date is None or self.start_time is None or self.end_time is None:
            return
        if self.tutor_id is not None:
            profile = getattr(self.tutor, "profile", None)
            if profile is None or not profile.is_tutor():
                raise ValidationError("Only tutors can have time slots.")
        if self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time.")
        if self.starts_at() <= timezone.now():
            raise ValidationError("You cannot add a time slot in the past.")
        if self.date > timezone.localdate() + datetime.timedelta(days=self.MAX_DAYS):
            raise ValidationError("Choose a date in the next " + str(self.MAX_DAYS) + " days.")
        if not self.MIN_MINUTES <= self.duration_minutes() <= self.MAX_MINUTES:
            raise ValidationError("A session takes from 15 minutes to 4 hours.")
        overlap = AvailabilitySlot.objects.filter(
            tutor_id=self.tutor_id,
            is_removed=False,
            date=self.date,
            start_time__lt=self.end_time,
            end_time__gt=self.start_time,
        ).exclude(pk=self.pk)
        if overlap.exists():
            other = overlap.first()
            raise ValidationError(
                "This time overlaps with your slot " + other.start_time.strftime("%H:%M") + " - " + other.end_time.strftime("%H:%M") + "."
            )


class Booking(models.Model):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    DONE = "done"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (CONFIRMED, "Confirmed"),
        (CANCELLED, "Cancelled"),
        (DONE, "Done"),
    ]

    TRANSITIONS = {
        PENDING: [CONFIRMED, CANCELLED],
        CONFIRMED: [DONE, CANCELLED],
        CANCELLED: [],
        DONE: [],
    }

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    slot = models.ForeignKey(AvailabilitySlot, on_delete=models.CASCADE, related_name="bookings")
    course = models.ForeignKey("courses.Course", on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    note = models.TextField(blank=True, max_length=1000)
    cancelled_by = models.CharField(max_length=10, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.student.username + " - " + str(self.slot) + " (" + self.status + ")"

    def is_expired(self):
        return self.status == self.PENDING and self.slot.has_started()

    def clean(self):
        if self.slot_id is None or self.student_id is None:
            return
        if self.pk is not None:
            old_status = Booking.objects.get(pk=self.pk).status
            if self.status != old_status:
                error = self.status_error(old_status, self.status)
                if error:
                    raise ValidationError(error)
            return
        if self.status != self.PENDING:
            raise ValidationError("A new booking starts as pending.")
        if not self.slot.tutor_is_approved():
            raise ValidationError("This tutor is not available for bookings.")
        if self.student_id == self.slot.tutor_id:
            raise ValidationError("You cannot book your own time slot.")
        student_profile = getattr(self.student, "profile", None)
        if student_profile is None or not student_profile.is_student():
            raise ValidationError("Only students can book sessions.")
        if self.slot.is_removed:
            raise ValidationError("The tutor removed this time, choose another one.")
        if self.slot.has_started():
            raise ValidationError("This time has already started or ended, choose another one.")
        if not self.slot.is_free():
            raise ValidationError("This time slot is already booked.")
        same_time = Booking.objects.filter(
            student_id=self.student_id,
            status__in=[self.PENDING, self.CONFIRMED],
            slot__date=self.slot.date,
            slot__start_time__lt=self.slot.end_time,
            slot__end_time__gt=self.slot.start_time,
        )
        if same_time.exists():
            raise ValidationError("You already have a session at this time.")

    def book(self):
        with transaction.atomic():
            User.objects.select_for_update().get(pk=self.student_id)
            slot = AvailabilitySlot.objects.select_for_update().filter(pk=self.slot_id).first()
            if slot is None:
                raise ValidationError("The tutor removed this time, choose another one.")
            self.slot = slot
            self.full_clean()
            self.save()

    def status_error(self, old_status, new_status, user=None):
        if new_status not in self.TRANSITIONS[old_status]:
            return "A booking cannot go from " + old_status + " to " + new_status + "."
        if user is not None:
            is_tutor = user.id == self.slot.tutor_id
            if not is_tutor and user.id != self.student_id:
                return "This booking is not yours."
            if new_status == self.CONFIRMED and not is_tutor:
                return "Only the tutor can confirm a booking."
            if new_status == self.DONE and not is_tutor:
                return "Only the tutor can mark a session as done."
        if new_status == self.CONFIRMED:
            if self.slot.has_started():
                return "This session time has passed, it can only be cancelled."
            if not self.slot.tutor_is_approved():
                if user is None:
                    return "An admin has to approve the tutor first."
                return "An admin has to approve your account before you accept bookings."
        if new_status == self.DONE and not self.slot.has_ended():
            return "The session can be marked as done only after it ends."
        if new_status == self.CANCELLED and old_status == self.CONFIRMED and self.slot.has_started():
            return "A confirmed session cannot be cancelled after it starts."
        return ""

    def change_status(self, new_status, user):
        with transaction.atomic():
            old_status = Booking.objects.select_for_update().get(pk=self.pk).status
            error = self.status_error(old_status, new_status, user)
            if error:
                raise ValidationError(error)
            self.status = new_status
            if new_status == self.CANCELLED:
                if user.id == self.slot.tutor_id:
                    self.cancelled_by = "tutor"
                else:
                    self.cancelled_by = "student"
            self.save()
        return old_status


class Review(models.Model):
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="review")
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return str(self.rating) + " stars for " + self.booking.slot.tutor.username

    def clean(self):
        if self.booking_id is None:
            return
        if self.booking.status != Booking.DONE:
            raise ValidationError("You can review only after the session is done.")
        if self.pk is None and Review.objects.filter(booking_id=self.booking_id).exists():
            raise ValidationError("You already reviewed this session.")


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=200, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.user.username + ": " + self.message
