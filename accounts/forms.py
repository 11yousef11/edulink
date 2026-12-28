import re

from django import forms
from django.contrib.auth.forms import PasswordChangeForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


def unique_email(email, user):
    email = email.lower()
    if User.objects.filter(email__iexact=email).exclude(pk=user.pk).exists():
        raise forms.ValidationError("This email is already used by another account.")
    return email


def read_phone(phone):
    digits = ""
    for char in phone:
        if char.isdecimal():
            digits += str(int(char))
        elif char not in " -":
            digits += char
    if digits and not re.fullmatch(r"05[0-9]{8}", digits):
        raise forms.ValidationError("Phone number must be 10 digits and start with 05.")
    return digits


def check_tutor(form, data):
    if data.get("role") != Profile.TUTOR:
        return
    if not data.get("specialization"):
        form.add_error("specialization", "Tutors must write their specialization.")
    rate = data.get("hourly_rate")
    if rate is None and "hourly_rate" not in form.errors:
        form.add_error("hourly_rate", "Tutors must set an hourly rate.")
    elif rate is not None and rate < 0:
        form.add_error("hourly_rate", "Hourly rate cannot be negative.")


class SignupForm(UserCreationForm):
    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    email = forms.EmailField()
    role = forms.ChoiceField(choices=Profile.ROLE_CHOICES, widget=forms.RadioSelect, initial=Profile.STUDENT)
    specialization = forms.CharField(max_length=100, required=False)
    hourly_rate = forms.DecimalField(max_digits=6, decimal_places=2, min_value=0, required=False)

    class Meta(UserCreationForm.Meta):
        fields = ["username", "first_name", "last_name", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].help_text = ""
        self.fields["username"].widget.attrs.pop("autofocus", None)
        self.fields["first_name"].widget.attrs["autofocus"] = True
        self.fields["specialization"].label = "What do you teach?"
        self.fields["hourly_rate"].label = "Price per hour in dollars"
        self.fields["password1"].help_text = "At least 8 characters, not only numbers."
        self.fields["password2"].label = "Repeat the password"
        self.fields["password2"].help_text = ""

    def clean_email(self):
        return unique_email(self.cleaned_data["email"], self.instance)

    def clean(self):
        data = super().clean()
        check_tutor(self, data)
        return data


class UserForm(forms.ModelForm):
    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

    def clean_email(self):
        return unique_email(self.cleaned_data["email"], self.instance)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["phone", "bio", "specialization", "hourly_rate"]
        widgets = {
            "phone": forms.TextInput(attrs={"type": "tel"}),
            "bio": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.is_tutor():
            del self.fields["specialization"]
            del self.fields["hourly_rate"]
        else:
            self.fields["specialization"].label = "What do you teach?"
            self.fields["specialization"].required = True
            self.fields["hourly_rate"].label = "Price per hour in dollars"
            self.fields["hourly_rate"].required = True
        self.fields["phone"].label = "Phone (optional)"
        self.fields["bio"].label = "About you (optional)"

    def clean_phone(self):
        return read_phone(self.cleaned_data["phone"])

    def clean_hourly_rate(self):
        rate = self.cleaned_data.get("hourly_rate")
        if rate is not None and rate < 0:
            raise forms.ValidationError("Hourly rate cannot be negative.")
        return rate


class ProfileAdminForm(forms.ModelForm):
    def clean_phone(self):
        return read_phone(self.cleaned_data["phone"])

    def clean(self):
        data = super().clean()
        check_tutor(self, data)
        return data


class PasswordForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["new_password1"].help_text = "At least 8 characters, not only numbers."
        self.fields["new_password2"].label = "Repeat the new password"
        self.fields["new_password2"].help_text = ""
