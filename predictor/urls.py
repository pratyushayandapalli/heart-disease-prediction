from django.urls import path
from . import views

urlpatterns = [
    path("", views.clinical_predict, name="clinical_predict"),
    path("public/", views.public_predict, name="public_predict"),
    path("download-pdf/", views.download_pdf, name="download_pdf"),
]