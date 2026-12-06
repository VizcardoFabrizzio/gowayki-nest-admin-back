from rest_framework import serializers

from src.domain.entities.usuario import Usuario


def usuario_json(usuario: Usuario) -> dict:
    return {
        "id": str(usuario.id),
        "nombre": usuario.nombre,
        "dni": usuario.dni,
        "telefono": usuario.telefono,
        "email": usuario.email,
        "fotoUrl": usuario.foto_url,
        "rol": usuario.rol.value,
        "isOnline": usuario.is_online,
        "lineaId": usuario.linea_id,
        "lineaNombre": usuario.linea_nombre,
        "subrutaId": usuario.subruta_id,
        "nombreSubruta": usuario.subruta_nombre,
    }


class ActualizarRolSerializer(serializers.Serializer):
    rol = serializers.CharField(required=False, allow_blank=True, default="")


class ActualizarSubrutaSerializer(serializers.Serializer):
    subrutaId = serializers.IntegerField()


class UsuarioSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    nombre = serializers.CharField()
    dni = serializers.CharField()
    telefono = serializers.CharField()
    email = serializers.CharField(allow_null=True)
    fotoUrl = serializers.CharField(allow_null=True)
    rol = serializers.CharField()
    isOnline = serializers.BooleanField()
    lineaId = serializers.IntegerField(allow_null=True)
    lineaNombre = serializers.CharField(allow_null=True)
    subrutaId = serializers.IntegerField(allow_null=True)
    nombreSubruta = serializers.CharField(allow_null=True)
