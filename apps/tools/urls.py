from django.urls import re_path

from .views import ToolDetailView, ToolListView

app_name = "tools"

urlpatterns = [
    # Слеш на кінці необов'язковий: фронт кличе /api/tools і /api/tools/{slug}
    # без нього, і зайвий 301-редірект тут не потрібен.
    re_path(r"^tools/?$", ToolListView.as_view(), name="list"),
    re_path(r"^tools/(?P<slug>[-\w]+)/?$", ToolDetailView.as_view(), name="detail"),
]
