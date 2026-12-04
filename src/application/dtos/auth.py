from dataclasses import dataclass


@dataclass(frozen=True)
class RegistroDTO:
    nombre: str
    dni: str
    telefono: str
    email: str | None
    pin: str
    linea_id: int | None = None
    rol: str = "JEFE_RUTA"
