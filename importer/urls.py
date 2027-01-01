from django.urls import path

from . import views

app_name = "importer"

urlpatterns = [
    path("", views.upload_view, name="upload"),
    path("preview/<str:preview_id>/", views.preview_view, name="preview"),
    path("preview/<str:preview_id>/errors.csv", views.download_errors_view, name="download_errors"),
]
