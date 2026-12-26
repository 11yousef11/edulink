from django.urls import path

from . import views

urlpatterns = [
    path("", views.course_list, name="course_list"),
    path("<int:pk>/", views.course_detail, name="course_detail"),
    path("<int:pk>/enroll/", views.enroll, name="enroll"),
    path("<int:pk>/favorite/", views.favorite_toggle, name="favorite_toggle"),
    path("<int:pk>/lessons/<int:lesson_id>/", views.lesson_detail, name="lesson_detail"),
    path("<int:pk>/lessons/<int:lesson_id>/toggle/", views.lesson_toggle, name="lesson_toggle"),
    path("favorites/", views.favorites, name="favorites"),
    path("my-learning/", views.my_learning, name="my_learning"),
    path("mine/", views.tutor_courses, name="tutor_courses"),
    path("new/", views.course_create, name="course_create"),
    path("<int:pk>/edit/", views.course_edit, name="course_edit"),
    path("<int:pk>/delete/", views.course_delete, name="course_delete"),
    path("<int:pk>/lessons/new/", views.lesson_create, name="lesson_create"),
    path("<int:pk>/lessons/<int:lesson_id>/edit/", views.lesson_edit, name="lesson_edit"),
    path("<int:pk>/lessons/<int:lesson_id>/delete/", views.lesson_delete, name="lesson_delete"),
]
