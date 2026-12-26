from django.core.exceptions import ValidationError as ModelValidationError
from rest_framework import serializers

from courses.models import Course, Enrollment, Lesson
from tutoring.models import AvailabilitySlot, Booking


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "order", "title", "duration_minutes", "content"]


class CourseSerializer(serializers.ModelSerializer):
    tutor = serializers.CharField(source="tutor.get_full_name", read_only=True)
    category = serializers.CharField(source="category.name", read_only=True)
    lesson_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = ["id", "title", "description", "level", "price", "category", "tutor", "lesson_count", "created_at"]


class CourseDetailSerializer(CourseSerializer):
    lessons = serializers.SerializerMethodField()

    class Meta(CourseSerializer.Meta):
        fields = CourseSerializer.Meta.fields + ["lessons"]

    def get_lessons(self, course):
        request = self.context.get("request")
        user = request.user if request else None
        can_read = False
        if user is not None and user.is_authenticated:
            if course.tutor_id == user.id:
                can_read = True
            elif Enrollment.objects.filter(student=user, course=course).exists():
                can_read = True
        lessons = course.lessons.all()
        if can_read:
            return LessonSerializer(lessons, many=True).data
        return [{"id": l.id, "order": l.order, "title": l.title, "duration_minutes": l.duration_minutes} for l in lessons]


class SlotSerializer(serializers.ModelSerializer):
    tutor = serializers.CharField(source="tutor.get_full_name", read_only=True)

    class Meta:
        model = AvailabilitySlot
        fields = ["id", "tutor", "date", "start_time", "end_time"]


class BookingSerializer(serializers.ModelSerializer):
    slot = serializers.PrimaryKeyRelatedField(queryset=AvailabilitySlot.objects.all(), write_only=True)
    slot_info = SlotSerializer(source="slot", read_only=True)

    class Meta:
        model = Booking
        fields = ["id", "slot", "slot_info", "course", "status", "note", "created_at"]
        read_only_fields = ["status", "created_at"]

    def validate_course(self, course):
        if course is None:
            return course
        user = self.context["request"].user
        if not Enrollment.objects.filter(student=user, course=course).exists():
            raise serializers.ValidationError("You are not enrolled in this course.")
        return course

    def validate(self, data):
        if data.get("course") is not None and data["course"].tutor_id != data["slot"].tutor_id:
            raise serializers.ValidationError({"course": "This course does not belong to the tutor of the slot."})
        booking = Booking(student=self.context["request"].user, slot=data["slot"], course=data.get("course"), note=data.get("note", ""))
        try:
            booking.clean()
        except ModelValidationError as e:
            raise serializers.ValidationError({"slot": e.messages})
        return data
