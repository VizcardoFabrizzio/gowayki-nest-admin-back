from rest_framework import serializers


class AlertaSOSSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    choferId = serializers.UUIDField()
    choferNombre = serializers.CharField(allow_null=True)
    unidadId = serializers.IntegerField(allow_null=True)
    unidadPlaca = serializers.CharField(allow_null=True)
    lineaId = serializers.IntegerField(allow_null=True)
    lineaNombre = serializers.CharField(allow_null=True)
    tipo = serializers.CharField()
    origenDisparo = serializers.CharField()
    latitud = serializers.FloatField()
    longitud = serializers.FloatField()
    descripcion = serializers.CharField(allow_null=True)
    audioUrl = serializers.CharField(allow_null=True)
    estado = serializers.CharField()
    createdAt = serializers.DateTimeField()
    expiraAt = serializers.DateTimeField(allow_null=True)


class CrearAlertaSOSSerializer(serializers.Serializer):
    choferId = serializers.UUIDField()
    unidadId = serializers.IntegerField(required=False, allow_null=True)
    tipo = serializers.CharField(max_length=20)
    origenDisparo = serializers.CharField(max_length=20)
    latitud = serializers.FloatField(min_value=-90, max_value=90)
    longitud = serializers.FloatField(min_value=-180, max_value=180)
    descripcion = serializers.CharField(
        max_length=255, required=False, allow_blank=True, allow_null=True
    )
    audioUrl = serializers.CharField(
        max_length=255, required=False, allow_blank=True, allow_null=True
    )


class ActualizarEstadoAlertaSerializer(serializers.Serializer):
    estado = serializers.CharField(max_length=20)
