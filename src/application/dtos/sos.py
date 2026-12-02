from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class CrearAlertaSOSDTO:
    chofer_id: UUID
    tipo: str
    origen_disparo: str
    latitud: float
    longitud: float
    unidad_id: int | None = None
    descripcion: str | None = None
    audio_url: str | None = None


@dataclass(frozen=True)
class ListarAlertasSOSDTO:
    estado: str | None = None
