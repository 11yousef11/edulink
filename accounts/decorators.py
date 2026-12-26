from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect


def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.info(request, "Please log in first.")
                return redirect_to_login(request.get_full_path())
            profile = getattr(request.user, "profile", None)
            if profile is None or profile.role != role:
                messages.error(request, "This page is only for " + role + "s.")
                return redirect("home")
            return view(request, *args, **kwargs)
        return wrapper
    return decorator
