from django.urls import re_path

from .views import HealthView

app_name = "common"

urlpatterns = [
    re_path(r"^health/?$", HealthView.as_view(), name="health"),
]
