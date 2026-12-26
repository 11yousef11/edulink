from django.contrib import admin, messages

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "role", "is_approved", "specialization", "hourly_rate", "last_activity"]
    list_filter = ["role", "is_approved"]
    search_fields = ["user__username", "user__first_name", "user__last_name", "specialization"]
    list_editable = ["is_approved"]
    actions = ["approve_tutors", "unapprove_tutors"]

    @admin.action(description="Approve selected tutors")
    def approve_tutors(self, request, queryset):
        count = queryset.filter(role=Profile.TUTOR).update(is_approved=True)
        self.message_user(request, str(count) + " tutor(s) approved.", messages.SUCCESS)

    @admin.action(description="Remove approval from selected tutors")
    def unapprove_tutors(self, request, queryset):
        count = queryset.filter(role=Profile.TUTOR).update(is_approved=False)
        self.message_user(request, str(count) + " tutor(s) unapproved.", messages.WARNING)
