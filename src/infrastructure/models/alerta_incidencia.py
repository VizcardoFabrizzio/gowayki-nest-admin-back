import uuid

from django.db import models

from src.infrastructure.models.unidad import Unidad
from src.infrastructure.models.usuario import Usuario


class AlertaIncidencia(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    chofer = models.ForeignKey(
        Usuario,
        on_delete=models.DO_NOTHING,
        db_column="chofer_id",
        related_name="alertas",
    )
    unidad = models.ForeignKey(
        Unidad,
        on_delete=models.DO_NOTHING,
        db_column="unidad_id",
        null=True,
        blank=True,
        related_name="alertas",
    )
    tipo = models.CharField(max_length=20)
    origen_disparo = models.CharField(max_length=20)
    descripcion = models.CharField(max_length=255, null=True, blank=True)
    audio_url = models.CharField(max_length=255, null=True, blank=True)
    estado = models.CharField(max_length=20, default="ACTIVA")
    created_at = models.DateTimeField()
    expira_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        managed = False
        app_label = "core"
        db_table = "alerta_incidencia"
