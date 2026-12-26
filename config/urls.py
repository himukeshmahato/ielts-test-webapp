from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("writing.urls")),
]

# Friendly custom 404 page for any address that does not exist.
from django.shortcuts import render


def page_not_found(request, exception=None):
    return render(request, "404.html", status=404)


handler404 = page_not_found



