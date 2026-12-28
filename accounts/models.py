from django.contrib.auth.models import User
from django.db import models


class Profile(models.Model):
    STUDENT = "student"
    TUTOR = "tutor"
    ROLE_CHOICES = [
        (STUDENT, "Student"),
        (TUTOR, "Tutor"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=STUDENT)
    is_approved = models.BooleanField(default=False)
    specialization = models.CharField(max_length=100, blank=True)
    hourly_rate = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    last_activity = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username + " (" + self.role + ")"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.user.get_full_name():
            self.user.first_name = self.user.username
            self.user.save()

    def is_student(self):
        return self.role == self.STUDENT

    def is_tutor(self):
        return self.role == self.TUTOR
