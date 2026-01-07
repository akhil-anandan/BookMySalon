from django.urls import path
from .views import ai_upload

urlpatterns = [
    path("upload/", ai_upload, name="ai_upload"),
]
