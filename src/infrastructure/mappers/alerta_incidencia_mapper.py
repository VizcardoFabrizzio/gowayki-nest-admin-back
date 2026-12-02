from src.domain.entities.alerta_incidencia import AlertaIncidencia
from src.domain.value_objects import EstadoAlerta, OrigenDisparo, TipoAlerta
from src.infrastructure.models.alerta_incidencia import (
    AlertaIncidencia as AlertaIncidenciaModel,
)


class AlertaIncidenciaMapper:
    @staticmethod
    def to_domain(
        modelo: AlertaIncidenciaModel,
        linea_id: int | None = None,
        linea_nombre: str | None = None,
    ) -> AlertaIncidencia:
        return AlertaIncidencia(
            id=modelo.id,
            chofer_id=modelo.chofer_id,
            tipo=TipoAlerta(modelo.tipo),
            origen_disparo=OrigenDisparo(modelo.origen_disparo),
            latitud=float(modelo.lat),
            longitud=float(modelo.lng),
            estado=EstadoAlerta(modelo.estado),
            created_at=modelo.created_at,
            unidad_id=modelo.unidad_id,
            descripcion=modelo.descripcion,
            audio_url=modelo.audio_url,
            expira_at=modelo.expira_at,
            chofer_nombre=modelo.chofer.nombre if modelo.chofer_id else None,
            unidad_placa=modelo.unidad.placa if modelo.unidad_id else None,
            linea_id=linea_id,
            linea_nombre=linea_nombre,
        )
