from rest_framework import serializers

from src.presentation.serializers.usuario import UsuarioSerializer


class LoginSerializer(serializers.Serializer):
    dni = serializers.CharField(required=False, allow_blank=True, default="")
    pin = serializers.CharField(required=False, allow_blank=True, default="", trim_whitespace=False)


class RegistroSerializer(serializers.Serializer):
    nombre = serializers.CharField(required=False, allow_blank=True, default="")
    dni = serializers.CharField(required=False, allow_blank=True, default="")
    telefono = serializers.CharField(required=False, allow_blank=True, default="")
    email = serializers.CharField(required=False, allow_blank=True, allow_null=True, default=None)
    pin = serializers.CharField(required=False, allow_blank=True, default="", trim_whitespace=False)
    rol = serializers.CharField(required=False, allow_blank=True, default="JEFE_RUTA")
    lineaId = serializers.IntegerField(required=False, allow_null=True, default=None)


class AuthResponseSerializer(serializers.Serializer):
    exito = serializers.BooleanField()
    mensaje = serializers.CharField()
    usuario = UsuarioSerializer()
    token = serializers.CharField()


class RegistroResponseSerializer(serializers.Serializer):
    exito = serializers.BooleanField()
    mensaje = serializers.CharField()
