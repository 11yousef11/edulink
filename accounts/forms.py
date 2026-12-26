from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile


class SignupForm(UserCreationForm):
    first_name = forms.CharField(max_length=50)
    last_name = forms.CharField(max_length=50)
    email = forms.EmailField()
    role = forms.ChoiceField(choices=Profile.ROLE_CHOICES, widget=forms.RadioSelect, initial=Profile.STUDENT)
    specialization = forms.CharField(max_length=100, required=False)
    hourly_rate = forms.DecimalField(max_digits=6, decimal_places=2, min_value=0, required=False)

    class Meta:
        model = User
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
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already used by another account.")
        return email

    def clean(self):
        data = super().clean()
        if data.get("role") == Profile.TUTOR:
            if not data.get("specialization"):
                self.add_error("specialization", "Tutors must write their specialization.")
            if data.get("hourly_rate") is None:
                self.add_error("hourly_rate", "Tutors must set an hourly rate.")
        return data


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in self.fields:
            self.fields[name].required = True

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This email is already used by another account.")
        return email


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["phone", "bio", "specialization", "hourly_rate"]
        widgets = {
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

    def clean_hourly_rate(self):
        rate = self.cleaned_data.get("hourly_rate")
        if rate is not None and rate < 0:
            raise forms.ValidationError("Hourly rate cannot be negative.")
        return rate
