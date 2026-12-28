from django.contrib import admin, messages

from tutoring.notices import tutor_approved

from .forms import ProfileAdminForm
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    form = ProfileAdminForm
    list_display = ["user", "role", "is_approved", "specialization", "hourly_rate", "last_activity"]
    list_filter = ["role", "is_approved"]
    search_fields = ["user__username", "user__first_name", "user__last_name", "specialization"]
    list_editable = ["is_approved"]
    actions = ["approve_tutors", "unapprove_tutors"]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.is_tutor() and obj.is_approved and "is_approved" in form.changed_data:
            tutor_approved(obj.user)

    @admin.action(description="Approve selected tutors")
    def approve_tutors(self, request, queryset):
        profiles = queryset.filter(role=Profile.TUTOR, is_approved=False)
        for profile in profiles:
            profile.is_approved = True
            profile.save()
            tutor_approved(profile.user)
        self.message_user(request, str(len(profiles)) + " tutor(s) approved.", messages.SUCCESS)

    @admin.action(description="Remove approval from selected tutors")
    def unapprove_tutors(self, request, queryset):
        count = queryset.filter(role=Profile.TUTOR).update(is_approved=False)
        self.message_user(request, str(count) + " tutor(s) unapproved.", messages.WARNING)
