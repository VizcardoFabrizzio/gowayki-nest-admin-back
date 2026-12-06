from dataclasses import dataclass


@dataclass(frozen=True)
class Subruta:
    """Subruta de una linea, compartida con la API Java (solo lectura)."""

    id: int
    linea_id: int | None
    linea_codigo: str
    linea_nombre: str
    codigo: str
    nombre: str
    activa: bool = True
