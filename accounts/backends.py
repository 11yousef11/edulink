from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import User


class UsernameBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if not User.objects.filter(username=username).exists():
            user = User.objects.filter(username__iexact=username).first()
            if user:
                username = user.username
        return super().authenticate(request, username, password, **kwargs)
