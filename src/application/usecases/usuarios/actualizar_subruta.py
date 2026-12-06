from uuid import UUID

from src.application.dtos.usuario import ActualizarSubrutaDTO
from src.domain.entities.usuario import Usuario
from src.domain.exceptions import AccesoDenegadoError, NoEncontradoError, ValidacionError
from src.domain.repositories.subruta_repository import SubrutaRepository
from src.domain.repositories.usuario_repository import UsuarioRepository
from src.domain.value_objects import Rol


class ActualizarSubrutaUseCase:
    def __init__(
        self,
        usuarios: UsuarioRepository,
        subrutas: SubrutaRepository,
    ) -> None:
        self._usuarios = usuarios
        self._subrutas = subrutas

    def ejecutar(
        self,
        actor: Usuario,
        usuario_id: UUID,
        datos: ActualizarSubrutaDTO,
    ) -> Usuario:
        usuario = self._usuarios.find_by_id(usuario_id)
        if usuario is None:
            raise NoEncontradoError("El usuario no existe.")

        subruta = self._subrutas.find_by_id(datos.subruta_id)
        if subruta is None:
            raise NoEncontradoError("La subruta no existe.")

        if actor.rol is Rol.JEFE_RUTA:
            if usuario.id != actor.id:
                raise AccesoDenegadoError("Solo puede asignar la subruta a su propia cuenta.")
            if actor.linea_id is None or subruta.linea_id != actor.linea_id:
                raise AccesoDenegadoError("Solo puede elegir subrutas de su linea.")
        elif actor.rol is not Rol.ADMIN:
            raise AccesoDenegadoError("No tiene permisos para asignar subrutas.")

        if subruta.linea_id is None:
            raise ValidacionError("La subruta no tiene linea asignada.")
        if usuario.linea_id is not None and usuario.linea_id != subruta.linea_id:
            raise ValidacionError("La subruta no pertenece a la linea del usuario.")

        return self._usuarios.asignar_subruta(usuario_id, subruta)
