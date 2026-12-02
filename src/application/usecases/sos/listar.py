from src.application.dtos.sos import ListarAlertasSOSDTO
from src.domain.entities.alerta_incidencia import AlertaIncidencia
from src.domain.exceptions import ValidacionError
from src.domain.repositories.alerta_incidencia_repository import (
    AlertaIncidenciaRepository,
)
from src.domain.value_objects import EstadoAlerta


class ListarAlertasSOSUseCase:
    def __init__(self, alertas: AlertaIncidenciaRepository) -> None:
        self._alertas = alertas

    def ejecutar(self, datos: ListarAlertasSOSDTO) -> list[AlertaIncidencia]:
        estado = None
        if datos.estado:
            try:
                estado = EstadoAlerta(datos.estado.strip().upper())
            except ValueError as exc:
                raise ValidacionError("El estado debe ser ACTIVA, ATENDIDA o CERRADA.") from exc
        return self._alertas.find_all(estado)
