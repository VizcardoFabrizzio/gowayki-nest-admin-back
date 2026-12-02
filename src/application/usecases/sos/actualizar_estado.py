from uuid import UUID

from src.domain.entities.alerta_incidencia import AlertaIncidencia
from src.domain.exceptions import ConflictoError, NoEncontradoError, ValidacionError
from src.domain.repositories.alerta_incidencia_repository import (
    AlertaIncidenciaRepository,
)
from src.domain.value_objects import EstadoAlerta


class ActualizarEstadoAlertaUseCase:
    def __init__(self, alertas: AlertaIncidenciaRepository) -> None:
        self._alertas = alertas

    def ejecutar(self, alerta_id: UUID, estado: str) -> AlertaIncidencia:
        alerta = self._alertas.find_by_id(alerta_id)
        if alerta is None:
            raise NoEncontradoError("La alerta no existe.")

        try:
            nuevo_estado = EstadoAlerta((estado or "").strip().upper())
        except ValueError as exc:
            raise ValidacionError("El estado debe ser ATENDIDA o CERRADA.") from exc
        if nuevo_estado is EstadoAlerta.ACTIVA:
            raise ValidacionError("El estado debe ser ATENDIDA o CERRADA.")
        if alerta.estado is EstadoAlerta.CERRADA:
            raise ConflictoError("La alerta ya está cerrada.")

        actualizada = self._alertas.update_estado(alerta_id, nuevo_estado)
        if actualizada is None:
            raise NoEncontradoError("La alerta no existe.")
        return actualizada
