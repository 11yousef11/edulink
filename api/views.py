from django.core.exceptions import ValidationError as ModelValidationError
from django.urls import reverse
from rest_framework import generics, permissions
from rest_framework.exceptions import ValidationError

from courses.views import visible_courses
from tutoring.models import Booking, Notification

from .permissions import IsStudent
from .serializers import BookingSerializer, CourseDetailSerializer, CourseSerializer


class CourseList(generics.ListAPIView):
    serializer_class = CourseSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        courses = visible_courses()
        q = self.request.query_params.get("search")
        category = self.request.query_params.get("category")
        if q:
            courses = courses.filter(title__icontains=q)
        if category:
            courses = courses.filter(category__slug=category)
        return courses


class CourseDetail(generics.RetrieveAPIView):
    serializer_class = CourseDetailSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return visible_courses().prefetch_related("lessons")


class BookingList(generics.ListCreateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return Booking.objects.filter(student=self.request.user).select_related("slot", "slot__tutor")

    def perform_create(self, serializer):
        booking = Booking(student=self.request.user, **serializer.validated_data)
        try:
            booking.book()
        except ModelValidationError as e:
            raise ValidationError({"slot": e.messages})
        serializer.instance = booking
        Notification.objects.create(
            user=booking.slot.tutor,
            message=self.request.user.get_full_name() + " requested a session on " + booking.slot.date.strftime("%b %d") + ".",
            link=reverse("tutor_bookings"),
        )
