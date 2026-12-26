from django import forms

from .models import Course, Enrollment, Lesson


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "category", "level", "price", "description", "cover", "is_published"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "cover": forms.ClearableFileInput(attrs={"accept": ".png,.jpg,.jpeg,.webp"}),
        }
        labels = {
            "price": "Price in dollars",
            "is_published": "Published, students can see it",
        }

    def clean_price(self):
        price = self.cleaned_data["price"]
        if price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 4:
            raise forms.ValidationError("Title is too short.")
        return title


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ["title", "order", "duration_minutes", "content"]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 10}),
        }
        labels = {
            "order": "Lesson number",
            "duration_minutes": "Minutes",
        }
        help_texts = {
            "content": "Start a line with # for a heading. Indent code with 4 spaces.",
        }

    def __init__(self, *args, **kwargs):
        self.course = kwargs.pop("course")
        super().__init__(*args, **kwargs)

    def clean_order(self):
        order = self.cleaned_data["order"]
        if order < 1:
            raise forms.ValidationError("Order starts from 1.")
        taken = Lesson.objects.filter(course=self.course, order=order).exclude(pk=self.instance.pk)
        if taken.exists():
            raise forms.ValidationError("Another lesson in this course already has this order.")
        return order


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["student", "course", "completed_lessons"]

    def clean(self):
        data = super().clean()
        for lesson in data.get("completed_lessons", []):
            if lesson.course != data.get("course"):
                self.add_error("completed_lessons", "Choose lessons of this course only.")
                break
        return data
