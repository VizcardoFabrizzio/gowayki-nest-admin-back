from abc import ABC, abstractmethod
from uuid import UUID

from src.domain.entities.alerta_incidencia import AlertaIncidencia
from src.domain.value_objects import EstadoAlerta


class AlertaIncidenciaRepository(ABC):
    @abstractmethod
    def find_all(self, estado: EstadoAlerta | None = None) -> list[AlertaIncidencia]:
        pass

    @abstractmethod
    def find_by_id(self, alerta_id: UUID) -> AlertaIncidencia | None:
        pass

    @abstractmethod
    def save(self, alerta: AlertaIncidencia) -> AlertaIncidencia:
        pass

    @abstractmethod
    def update_estado(self, alerta_id: UUID, estado: EstadoAlerta) -> AlertaIncidencia | None:
        pass
