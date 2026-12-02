from uuid import UUID, uuid4

from django.db import connection
from django.db.models.expressions import RawSQL

from src.domain.entities.alerta_incidencia import AlertaIncidencia
from src.domain.repositories.alerta_incidencia_repository import (
    AlertaIncidenciaRepository,
)
from src.domain.value_objects import EstadoAlerta
from src.infrastructure.mappers.alerta_incidencia_mapper import (
    AlertaIncidenciaMapper,
)
from src.infrastructure.models.alerta_incidencia import (
    AlertaIncidencia as AlertaIncidenciaModel,
)
from src.infrastructure.models.linea import Linea as LineaModel
from src.infrastructure.models.usuario_linea import UsuarioLinea as UsuarioLineaModel


class DjangoAlertaIncidenciaRepository(AlertaIncidenciaRepository):
    def find_all(self, estado: EstadoAlerta | None = None) -> list[AlertaIncidencia]:
        consulta = self._consulta()
        if estado is not None:
            consulta = consulta.filter(estado=estado.value)

        modelos = list(consulta.order_by("-created_at"))
        lineas = self._lineas([modelo.chofer_id for modelo in modelos])
        alertas = []
        for modelo in modelos:
            linea_id, linea_nombre = lineas.get(modelo.chofer_id, (None, None))
            alertas.append(AlertaIncidenciaMapper.to_domain(modelo, linea_id, linea_nombre))
        return alertas

    def find_by_id(self, alerta_id: UUID) -> AlertaIncidencia | None:
        modelo = self._consulta().filter(id=alerta_id).first()
        if modelo is None:
            return None
        linea_id, linea_nombre = self._linea(modelo.chofer_id)
        return AlertaIncidenciaMapper.to_domain(modelo, linea_id, linea_nombre)

    def save(self, alerta: AlertaIncidencia) -> AlertaIncidencia:
        alerta_id = alerta.id or uuid4()

        # la geometria se escribe con sql crudo porque el proyecto no usa gis
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO alerta_incidencia
                    (id, chofer_id, unidad_id, tipo, origen_disparo, ubicacion,
                     descripcion, audio_url, estado, created_at, expira_at)
                VALUES
                    (%s, %s, %s, %s, %s,
                     ST_SetSRID(ST_MakePoint(%s, %s), 4326),
                     %s, %s, %s, %s, %s)
                """,
                [
                    alerta_id,
                    alerta.chofer_id,
                    alerta.unidad_id,
                    alerta.tipo.value,
                    alerta.origen_disparo.value,
                    alerta.longitud,
                    alerta.latitud,
                    alerta.descripcion,
                    alerta.audio_url,
                    alerta.estado.value,
                    alerta.created_at,
                    alerta.expira_at,
                ],
            )

        guardada = self.find_by_id(alerta_id)
        return guardada if guardada is not None else alerta

    def update_estado(self, alerta_id: UUID, estado: EstadoAlerta) -> AlertaIncidencia | None:
        actualizados = AlertaIncidenciaModel.objects.filter(id=alerta_id).update(
            estado=estado.value
        )
        if actualizados == 0:
            return None
        return self.find_by_id(alerta_id)

    @staticmethod
    def _consulta():
        return AlertaIncidenciaModel.objects.select_related("chofer", "unidad").annotate(
            lat=RawSQL("ST_Y(ubicacion)", []),
            lng=RawSQL("ST_X(ubicacion)", []),
        )

    @classmethod
    def _linea(cls, chofer_id: UUID) -> tuple[int | None, str | None]:
        return cls._lineas([chofer_id]).get(chofer_id, (None, None))

    @staticmethod
    def _lineas(
        chofer_ids: list[UUID],
    ) -> dict[UUID, tuple[int | None, str | None]]:
        if not chofer_ids:
            return {}

        filas = list(
            UsuarioLineaModel.objects.filter(usuario_id__in=chofer_ids).values(
                "usuario_id", "linea_id"
            )
        )
        nombres = dict(
            LineaModel.objects.filter(id__in={fila["linea_id"] for fila in filas}).values_list(
                "id", "nombre"
            )
        )
        return {
            fila["usuario_id"]: (fila["linea_id"], nombres.get(fila["linea_id"])) for fila in filas
        }
