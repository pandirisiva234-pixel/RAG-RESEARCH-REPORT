from django.urls import path
from .views import (
    DocumentUploadView,
    DocumentListView,
    DeleteDocumentView,
    UpdateDocumentView,
    QueryView,
)

urlpatterns = [
    path("upload/",                     DocumentUploadView.as_view(),  name="document-upload"),
    path("",                            DocumentListView.as_view(),    name="document-list"),
    path("<uuid:document_id>/delete/",  DeleteDocumentView.as_view(),  name="document-delete"),
    path("<uuid:document_id>/update/",  UpdateDocumentView.as_view(),  name="document-update"),  # NEW
    path("query/",                      QueryView.as_view(),           name="document-query"),
]