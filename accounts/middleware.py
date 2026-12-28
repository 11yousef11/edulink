from django.utils import timezone

from .models import Profile


class LastActivityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and not request.user.is_staff:
            profile, created = Profile.objects.get_or_create(user=request.user)
            if not request.user.get_full_name():
                profile.save()
        response = self.get_response(request)
        if request.user.is_authenticated:
            Profile.objects.filter(user=request.user).update(last_activity=timezone.now())
        return response
