import datetime

from django import forms
from django.utils import timezone

from .models import AvailabilitySlot, Booking, Review


class SlotForm(forms.ModelForm):
    class Meta:
        model = AvailabilitySlot
        fields = ["date", "start_time", "end_time"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
        }
        labels = {
            "start_time": "From",
            "end_time": "To",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = timezone.localdate()
        self.fields["date"].widget.attrs["min"] = today.isoformat()
        self.fields["date"].widget.attrs["max"] = (today + datetime.timedelta(days=AvailabilitySlot.MAX_DAYS)).isoformat()


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["course", "note"]
        widgets = {
            "note": forms.Textarea(attrs={"rows": 4, "placeholder": "Lesson 4: why does my loop never stop?"}),
        }
        labels = {
            "course": "About a course (optional)",
            "note": "What should the tutor prepare?",
        }

    def __init__(self, *args, **kwargs):
        courses = kwargs.pop("courses")
        super().__init__(*args, **kwargs)
        self.fields["course"].queryset = courses
        self.fields["course"].required = False
        self.fields["course"].empty_label = "No specific course"


class ReviewForm(forms.ModelForm):
    RATING_CHOICES = [(5, "5 stars"), (4, "4 stars"), (3, "3 stars"), (2, "2 stars"), (1, "1 star")]

    rating = forms.TypedChoiceField(choices=RATING_CHOICES, coerce=int, widget=forms.RadioSelect, error_messages={"required": "Choose from 1 to 5 stars."})

    class Meta:
        model = Review
        fields = ["rating", "comment"]
        widgets = {
            "comment": forms.Textarea(attrs={"rows": 4}),
        }
        labels = {
            "comment": "Comment (optional)",
        }
