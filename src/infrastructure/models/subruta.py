from django.db import models


class Subruta(models.Model):
    id = models.IntegerField(primary_key=True)
    linea_codigo = models.CharField(max_length=20)
    linea_nombre = models.CharField(max_length=100)
    codigo = models.CharField(max_length=50)
    nombre = models.CharField(max_length=255)
    operador = models.CharField(max_length=150, null=True, blank=True)
    color_hex = models.CharField(max_length=9, null=True, blank=True)
    route_id_ida = models.CharField(max_length=30, null=True, blank=True)
    route_id_retorno = models.CharField(max_length=30, null=True, blank=True)
    nombre_retorno = models.CharField(max_length=255, null=True, blank=True)
    activa = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    linea_id = models.IntegerField(null=True, blank=True)

    class Meta:
        managed = False
        app_label = "core"
        db_table = "subruta"
