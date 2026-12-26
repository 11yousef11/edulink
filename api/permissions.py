from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    message = "Only students can use bookings."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        profile = getattr(user, "profile", None)
        return profile is not None and profile.role == "student"
