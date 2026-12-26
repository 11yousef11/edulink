from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from . import views

urlpatterns = [
    path("courses/", views.CourseList.as_view(), name="api_courses"),
    path("courses/<int:pk>/", views.CourseDetail.as_view(), name="api_course_detail"),
    path("bookings/", views.BookingList.as_view(), name="api_bookings"),
    path("token/", obtain_auth_token, name="api_token"),
]
