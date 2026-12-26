from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import ProfileForm, SignupForm, UserForm
from .models import Profile

FIRST_STEP = ["role", "first_name", "last_name", "specialization", "hourly_rate"]


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = SignupForm()
    step = 1
    if request.method == "POST":
        form = SignupForm(request.POST)
        wanted = request.POST.get("step")
        first_step_ok = not any(name in form.errors for name in FIRST_STEP)
        if wanted == "1":
            form = SignupForm(initial=request.POST.dict())
        elif first_step_ok and wanted == "2":
            form = SignupForm(initial=request.POST.dict())
            step = 2
        elif first_step_ok and form.is_valid():
            with transaction.atomic():
                user = form.save()
                role = form.cleaned_data["role"]
                profile = Profile.objects.create(user=user, role=role)
                if role == Profile.TUTOR:
                    profile.specialization = form.cleaned_data["specialization"]
                    profile.hourly_rate = form.cleaned_data["hourly_rate"]
                    profile.save()
            login(request, user)
            if role == Profile.TUTOR:
                messages.success(request, "Account created. An admin has to approve you before students can see you.")
                return redirect("tutor_dashboard")
            messages.success(request, "Welcome to EduLink, " + user.first_name + ".")
            return redirect("course_list")
        elif first_step_ok:
            step = 2
    return render(request, "accounts/signup.html", {"form": form, "step": step})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    next_url = request.GET.get("next") or request.POST.get("next") or ""
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, "Logged in as " + user.username + ".")
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect("home")
    else:
        form = AuthenticationForm(request)
    return render(request, "accounts/login.html", {"form": form, "next": next_url})


def logout_view(request):
    if request.method == "POST":
        logout(request)
        messages.success(request, "You have logged out.")
    return redirect("home")


@login_required
def profile_view(request):
    if request.user.is_staff and not hasattr(request.user, "profile"):
        return redirect("admin:index")
    profile, created = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, instance=profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile saved.")
            return redirect("profile")
        messages.error(request, "Please fix the errors below.")
    else:
        user_form = UserForm(instance=request.user)
        profile_form = ProfileForm(instance=profile)
    return render(request, "accounts/profile.html", {
        "user_form": user_form,
        "profile_form": profile_form,
        "profile": profile,
    })
