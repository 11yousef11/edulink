from django.contrib import admin
from django.urls import reverse

from .models import AvailabilitySlot, Booking, Notification, Review
from .views import notify


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ["tutor", "date", "start_time", "end_time", "is_free", "is_removed"]
    list_filter = ["is_removed", "date", "tutor"]
    search_fields = ["tutor__username", "tutor__first_name", "tutor__last_name"]
    date_hierarchy = "date"

    @admin.display(boolean=True, description="Free")
    def is_free(self, obj):
        return obj.is_free()


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ["student", "tutor_name", "slot_date", "status", "course", "created_at"]
    list_filter = ["status", "slot__date"]
    search_fields = ["student__username", "slot__tutor__username", "note"]
    readonly_fields = ["cancelled_by", "created_at", "updated_at"]

    def get_readonly_fields(self, request, obj=None):
        if obj is None:
            return self.readonly_fields
        return ["student", "slot"] + self.readonly_fields

    def save_model(self, request, obj, form, change):
        changed = change and "status" in form.changed_data
        if changed and obj.status == Booking.CANCELLED:
            obj.cancelled_by = "admin"
        super().save_model(request, obj, form, change)
        if changed:
            text = "An admin changed your session on " + obj.slot.date.strftime("%b %d") + " to " + obj.status + "."
            notify(obj.student, text, reverse("my_bookings"))
            notify(obj.slot.tutor, text, reverse("tutor_bookings"))

    @admin.display(description="Tutor")
    def tutor_name(self, obj):
        return obj.slot.tutor.get_full_name() or obj.slot.tutor.username

    @admin.display(description="Date", ordering="slot__date")
    def slot_date(self, obj):
        return obj.slot.date


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["booking", "rating", "short_comment", "created_at"]
    list_filter = ["rating"]
    search_fields = ["comment", "booking__student__username", "booking__slot__tutor__username"]

    @admin.display(description="Comment")
    def short_comment(self, obj):
        if len(obj.comment) > 50:
            return obj.comment[:50] + "..."
        return obj.comment


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ["user", "message", "is_read", "created_at"]
    list_filter = ["is_read"]
    search_fields = ["user__username", "message"]
