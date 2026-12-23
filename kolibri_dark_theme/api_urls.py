from django.urls import re_path

from . import views

urlpatterns = [
    re_path(r"^theme\.js$", views.theme_script, name="theme_script"),
    re_path(r"^theme$", views.theme_api, name="theme_api"),
]
