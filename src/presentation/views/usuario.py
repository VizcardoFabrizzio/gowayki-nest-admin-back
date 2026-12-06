from uuid import UUID

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from src.application.dtos.usuario import ActualizarRolDTO, ActualizarSubrutaDTO
from src.infrastructure.container import (
    actualizar_rol_use_case,
    actualizar_subruta_use_case,
    eliminar_usuario_use_case,
    listar_usuarios_use_case,
)
from src.presentation.permissions import EsAdmin, EsAdminOJefeRuta
from src.presentation.serializers.usuario import (
    ActualizarRolSerializer,
    ActualizarSubrutaSerializer,
    UsuarioSerializer,
    usuario_json,
)


class UsuarioListView(APIView):
    permission_classes = [EsAdmin]

    @extend_schema(responses=UsuarioSerializer(many=True))
    def get(self, request):
        usuarios = listar_usuarios_use_case().ejecutar()
        return Response([usuario_json(usuario) for usuario in usuarios])


class UsuarioDetailView(APIView):
    permission_classes = [EsAdmin]

    @extend_schema(request=ActualizarRolSerializer, responses=UsuarioSerializer)
    def patch(self, request, usuario_id: UUID):
        datos = ActualizarRolSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        usuario = actualizar_rol_use_case().ejecutar(
            usuario_id,
            ActualizarRolDTO(rol=datos.validated_data["rol"]),
        )
        return Response(usuario_json(usuario))

    @extend_schema(responses={204: None})
    def delete(self, request, usuario_id: UUID):
        eliminar_usuario_use_case().ejecutar(usuario_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class UsuarioSubrutaView(APIView):
    permission_classes = [EsAdminOJefeRuta]

    @extend_schema(request=ActualizarSubrutaSerializer, responses=UsuarioSerializer)
    def patch(self, request, usuario_id: UUID):
        datos = ActualizarSubrutaSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        usuario = actualizar_subruta_use_case().ejecutar(
            request.user.usuario,
            usuario_id,
            ActualizarSubrutaDTO(subruta_id=datos.validated_data["subrutaId"]),
        )
        return Response(usuario_json(usuario))
