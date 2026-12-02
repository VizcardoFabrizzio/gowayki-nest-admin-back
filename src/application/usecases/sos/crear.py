from datetime import UTC, datetime, timedelta

from src.application.dtos.sos import CrearAlertaSOSDTO
from src.domain.entities.alerta_incidencia import AlertaIncidencia
from src.domain.exceptions import NoEncontradoError, ValidacionError
from src.domain.repositories.alerta_incidencia_repository import (
    AlertaIncidenciaRepository,
)
from src.domain.repositories.unidad_repository import UnidadRepository
from src.domain.repositories.usuario_repository import UsuarioRepository
from src.domain.value_objects import EstadoAlerta, OrigenDisparo, Rol, TipoAlerta

TIPOS_ALIAS = {"SOS": TipoAlerta.EMERGENCIA_SOS}
ORIGENES_ALIAS = {
    "BOTON_FISICO": OrigenDisparo.BOTON_BLE_FISICO,
    "BOTON_BLE": OrigenDisparo.BOTON_BLE_FISICO,
    "APP": OrigenDisparo.APP_PANTALLA,
}


class CrearAlertaSOSUseCase:
    def __init__(
        self,
        alertas: AlertaIncidenciaRepository,
        usuarios: UsuarioRepository,
        unidades: UnidadRepository,
    ) -> None:
        self._alertas = alertas
        self._usuarios = usuarios
        self._unidades = unidades

    def ejecutar(self, datos: CrearAlertaSOSDTO) -> AlertaIncidencia:
        if datos.chofer_id is None:
            raise ValidacionError("El chofer es obligatorio.")

        usuario = self._usuarios.find_by_id(datos.chofer_id)
        if usuario is None:
            raise NoEncontradoError("El chofer no existe.")
        if usuario.rol is not Rol.CHOFER:
            raise ValidacionError("El usuario debe ser un chofer.")

        tipo = self._tipo(datos.tipo)
        origen = self._origen(datos.origen_disparo)
        self._validar_coordenadas(datos.latitud, datos.longitud)
        self._validar_texto(datos.descripcion, "La descripción")
        self._validar_texto(datos.audio_url, "La URL del audio")

        unidad = None
        if datos.unidad_id is not None:
            unidad = self._unidades.find_by_id(datos.unidad_id)
            if unidad is None:
                raise NoEncontradoError("La unidad no existe.")

        ahora = datetime.now(UTC)
        alerta = AlertaIncidencia(
            id=None,
            chofer_id=usuario.id,
            tipo=tipo,
            origen_disparo=origen,
            latitud=datos.latitud,
            longitud=datos.longitud,
            estado=EstadoAlerta.ACTIVA,
            created_at=ahora,
            unidad_id=datos.unidad_id,
            descripcion=datos.descripcion,
            audio_url=datos.audio_url,
            expira_at=ahora + timedelta(minutes=30),
            chofer_nombre=usuario.nombre,
            unidad_placa=unidad.placa if unidad else None,
            linea_id=usuario.linea_id,
            linea_nombre=usuario.linea_nombre,
        )
        return self._alertas.save(alerta)

    @staticmethod
    def _tipo(valor: str) -> TipoAlerta:
        texto = (valor or "").strip().upper()
        if texto in TIPOS_ALIAS:
            return TIPOS_ALIAS[texto]
        try:
            return TipoAlerta(texto)
        except ValueError as exc:
            raise ValidacionError(
                "El tipo debe ser EMERGENCIA_SOS, ACCIDENTE, TRAFICO_DESVIO o MECANICA."
            ) from exc

    @staticmethod
    def _origen(valor: str) -> OrigenDisparo:
        texto = (valor or "").strip().upper()
        if texto in ORIGENES_ALIAS:
            return ORIGENES_ALIAS[texto]
        try:
            return OrigenDisparo(texto)
        except ValueError as exc:
            raise ValidacionError("El origen debe ser BOTON_BLE_FISICO o APP_PANTALLA.") from exc

    @staticmethod
    def _validar_coordenadas(latitud: float, longitud: float) -> None:
        if latitud is None or not -90 <= latitud <= 90:
            raise ValidacionError("La latitud debe estar entre -90 y 90.")
        if longitud is None or not -180 <= longitud <= 180:
            raise ValidacionError("La longitud debe estar entre -180 y 180.")

    @staticmethod
    def _validar_texto(valor: str | None, campo: str) -> None:
        if valor is not None and len(valor) > 255:
            raise ValidacionError(f"{campo} no puede superar los 255 caracteres.")
