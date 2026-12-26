from django.urls import path

from . import views

urlpatterns = [
    path("tutors/", views.tutor_list, name="tutor_list"),
    path("tutors/<int:pk>/", views.tutor_detail, name="tutor_detail"),
    path("slots/<int:slot_id>/book/", views.book_slot, name="book_slot"),
    path("bookings/", views.my_bookings, name="my_bookings"),
    path("bookings/<int:pk>/update/", views.booking_update, name="booking_update"),
    path("bookings/<int:pk>/review/", views.review_create, name="review_create"),
    path("tutor/dashboard/", views.tutor_dashboard, name="tutor_dashboard"),
    path("tutor/bookings/", views.tutor_bookings, name="tutor_bookings"),
    path("tutor/slots/", views.tutor_slots, name="tutor_slots"),
    path("tutor/slots/<int:pk>/delete/", views.slot_delete, name="slot_delete"),
    path("notifications/", views.notifications, name="notifications"),
]
