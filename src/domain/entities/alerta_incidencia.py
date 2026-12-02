from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.domain.value_objects import EstadoAlerta, OrigenDisparo, TipoAlerta


@dataclass(frozen=True)
class AlertaIncidencia:
    id: UUID | None
    chofer_id: UUID
    tipo: TipoAlerta
    origen_disparo: OrigenDisparo
    latitud: float
    longitud: float
    estado: EstadoAlerta
    created_at: datetime
    unidad_id: int | None = None
    descripcion: str | None = None
    audio_url: str | None = None
    expira_at: datetime | None = None
    chofer_nombre: str | None = None
    unidad_placa: str | None = None
    linea_id: int | None = None
    linea_nombre: str | None = None
