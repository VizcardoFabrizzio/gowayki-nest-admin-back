from uuid import UUID

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from src.application.dtos.sos import CrearAlertaSOSDTO, ListarAlertasSOSDTO
from src.domain.entities.alerta_incidencia import AlertaIncidencia
from src.infrastructure.container import (
    actualizar_estado_alerta_use_case,
    crear_alerta_sos_use_case,
    listar_alertas_sos_use_case,
)
from src.presentation.permissions import EsAdminOJefeRuta
from src.presentation.serializers.sos import (
    ActualizarEstadoAlertaSerializer,
    AlertaSOSSerializer,
    CrearAlertaSOSSerializer,
)


def _alerta_json(alerta: AlertaIncidencia) -> dict:
    return {
        "id": str(alerta.id),
        "choferId": str(alerta.chofer_id),
        "choferNombre": alerta.chofer_nombre,
        "unidadId": alerta.unidad_id,
        "unidadPlaca": alerta.unidad_placa,
        "lineaId": alerta.linea_id,
        "lineaNombre": alerta.linea_nombre,
        "tipo": alerta.tipo.value,
        "origenDisparo": alerta.origen_disparo.value,
        "latitud": alerta.latitud,
        "longitud": alerta.longitud,
        "descripcion": alerta.descripcion,
        "audioUrl": alerta.audio_url,
        "estado": alerta.estado.value,
        "createdAt": alerta.created_at,
        "expiraAt": alerta.expira_at,
    }


class AlertaSOSListView(APIView):
    permission_classes = [EsAdminOJefeRuta]

    @extend_schema(responses=AlertaSOSSerializer(many=True))
    def get(self, request):
        estado = request.query_params.get("estado")
        alertas = listar_alertas_sos_use_case().ejecutar(ListarAlertasSOSDTO(estado=estado))
        return Response([_alerta_json(alerta) for alerta in alertas])

    @extend_schema(request=CrearAlertaSOSSerializer, responses={201: AlertaSOSSerializer})
    def post(self, request):
        datos = CrearAlertaSOSSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        alerta = crear_alerta_sos_use_case().ejecutar(
            CrearAlertaSOSDTO(
                chofer_id=datos.validated_data["choferId"],
                tipo=datos.validated_data["tipo"],
                origen_disparo=datos.validated_data["origenDisparo"],
                latitud=datos.validated_data["latitud"],
                longitud=datos.validated_data["longitud"],
                unidad_id=datos.validated_data.get("unidadId"),
                descripcion=datos.validated_data.get("descripcion"),
                audio_url=datos.validated_data.get("audioUrl"),
            )
        )
        return Response(_alerta_json(alerta), status=status.HTTP_201_CREATED)


class AlertaSOSActivasView(APIView):
    permission_classes = [EsAdminOJefeRuta]

    @extend_schema(responses=AlertaSOSSerializer(many=True))
    def get(self, request):
        alertas = listar_alertas_sos_use_case().ejecutar(ListarAlertasSOSDTO(estado="ACTIVA"))
        return Response([_alerta_json(alerta) for alerta in alertas])


class AlertaSOSDetailView(APIView):
    permission_classes = [EsAdminOJefeRuta]

    @extend_schema(request=ActualizarEstadoAlertaSerializer, responses=AlertaSOSSerializer)
    def patch(self, request, alerta_id: UUID):
        datos = ActualizarEstadoAlertaSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        alerta = actualizar_estado_alerta_use_case().ejecutar(
            alerta_id, datos.validated_data["estado"]
        )
        return Response(_alerta_json(alerta))
