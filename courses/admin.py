from django.contrib import admin

from .forms import EnrollmentForm
from .models import Category, Course, Enrollment, Lesson


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 0
    show_change_link = True
    fields = ["order", "title", "duration_minutes"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ["name"]}


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ["title", "tutor", "category", "level", "price", "is_published", "created_at"]
    list_filter = ["is_published", "level", "category"]
    search_fields = ["title", "description", "tutor__username"]
    list_editable = ["is_published"]
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ["title", "course", "order", "duration_minutes"]
    list_filter = ["course"]
    search_fields = ["title", "course__title"]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    form = EnrollmentForm
    list_display = ["student", "course", "enrolled_at", "progress_percent"]
    list_filter = ["course"]
    search_fields = ["student__username", "course__title"]
    filter_horizontal = ["completed_lessons"]

    @admin.display(description="Progress")
    def progress_percent(self, obj):
        return str(obj.progress()) + "%"
