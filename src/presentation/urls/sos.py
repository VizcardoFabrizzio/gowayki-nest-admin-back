from django.urls import path

from src.presentation.views.sos import (
    AlertaSOSActivasView,
    AlertaSOSDetailView,
    AlertaSOSListView,
)

urlpatterns = [
    path("sos", AlertaSOSListView.as_view(), name="sos-list"),
    path("sos/activas", AlertaSOSActivasView.as_view(), name="sos-activas"),
    path("sos/<uuid:alerta_id>", AlertaSOSDetailView.as_view(), name="sos-detail"),
]
