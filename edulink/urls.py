from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from courses import views as course_views

admin.site.site_header = "EduLink Admin"
admin.site.site_title = "EduLink Admin"
admin.site.index_title = "Platform management"

urlpatterns = [
    path("", course_views.home, name="home"),
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("courses/", include("courses.urls")),
    path("api/", include("api.urls")),
    path("", include("tutoring.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "edulink.views.not_found"
handler403 = "edulink.views.forbidden"
