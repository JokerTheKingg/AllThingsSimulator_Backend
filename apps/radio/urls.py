from django.urls import re_path

from .views import RadioStationListView

app_name = "radio"

urlpatterns = [
    # Без обов'язкового слеша — як /api/tools.
    re_path(r"^radio/stations/?$", RadioStationListView.as_view(), name="stations"),
]
