import re
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from src.domain.exceptions import ValidacionError


class Rol(StrEnum):
    CHOFER = "CHOFER"
    ADMIN = "ADMIN"
    JEFE_RUTA = "JEFE_RUTA"


class EstadoUnidad(StrEnum):
    OPERATIVA = "OPERATIVA"
    INACTIVA = "INACTIVA"
    MANTENIMIENTO = "MANTENIMIENTO"
    BAJA = "BAJA"

    @classmethod
    def del_panel(cls, valor: str) -> "EstadoUnidad":
        try:
            estado = cls(valor)
        except ValueError as exc:
            raise ValidacionError(
                "El estado debe ser OPERATIVA, INACTIVA o MANTENIMIENTO."
            ) from exc
        if estado is cls.BAJA:
            raise ValidacionError("El estado debe ser OPERATIVA, INACTIVA o MANTENIMIENTO.")
        return estado


class TipoSolicitud(StrEnum):
    JEFE_RUTA = "JEFE_RUTA"
    CHOFER = "CHOFER"
    CAMBIO_RUTA = "CAMBIO_RUTA"


class EstadoSolicitud(StrEnum):
    PENDIENTE = "PENDIENTE"
    APROBADA = "APROBADA"
    RECHAZADA = "RECHAZADA"


class TipoAlerta(StrEnum):
    EMERGENCIA_SOS = "EMERGENCIA_SOS"
    ACCIDENTE = "ACCIDENTE"
    TRAFICO_DESVIO = "TRAFICO_DESVIO"
    MECANICA = "MECANICA"


class OrigenDisparo(StrEnum):
    BOTON_BLE_FISICO = "BOTON_BLE_FISICO"
    APP_PANTALLA = "APP_PANTALLA"


class EstadoAlerta(StrEnum):
    ACTIVA = "ACTIVA"
    ATENDIDA = "ATENDIDA"
    CERRADA = "CERRADA"


@dataclass(frozen=True)
class Dni:
    valor: str

    def __post_init__(self) -> None:
        valor = self.valor.strip()
        if len(valor) != 8 or not valor.isdigit():
            raise ValidacionError("El DNI debe tener exactamente 8 dígitos.")
        object.__setattr__(self, "valor", valor)

    def __str__(self) -> str:
        return self.valor


@dataclass(frozen=True)
class Telefono:
    valor: str

    def __post_init__(self) -> None:
        valor = self.valor.strip()
        if len(valor) != 9 or not valor.isdigit():
            raise ValidacionError("El teléfono debe tener exactamente 9 dígitos.")
        object.__setattr__(self, "valor", valor)

    def __str__(self) -> str:
        return self.valor


@dataclass(frozen=True)
class Pin:
    valor: str

    def __post_init__(self) -> None:
        valor = self.valor.strip()
        if len(valor) < 4 or not valor.isdigit():
            raise ValidacionError("El PIN debe tener al menos 4 dígitos numéricos.")
        object.__setattr__(self, "valor", valor)

    def __str__(self) -> str:
        return self.valor


@dataclass(frozen=True)
class ColorHex:
    valor: str

    def __post_init__(self) -> None:
        valor = self.valor.strip()
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", valor):
            raise ValidacionError("El color debe tener el formato #RRGGBB.")
        object.__setattr__(self, "valor", valor)

    def __str__(self) -> str:
        return self.valor


@dataclass(frozen=True)
class PosicionGps:
    lat: float
    lng: float
    velocidad_kmh: float
    rumbo_grados: int
    ultima_actualizacion: datetime
