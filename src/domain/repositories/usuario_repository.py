from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.domain.entities.usuario import Usuario


@dataclass(frozen=True)
class CredencialesUsuario:
    id: UUID
    pin_hash: str
    intentos_fallidos: int
    bloqueado_hasta: datetime | None


class UsuarioRepository(ABC):
    @abstractmethod
    def find_all(self) -> list[Usuario]:
        pass

    @abstractmethod
    def find_by_id(self, usuario_id: UUID) -> Usuario | None:
        pass

    @abstractmethod
    def find_by_dni(self, dni: str) -> Usuario | None:
        pass

    @abstractmethod
    def find_by_email(self, email: str) -> Usuario | None:
        pass

    @abstractmethod
    def find_auth_by_dni(self, dni: str) -> CredencialesUsuario | None:
        pass

    @abstractmethod
    def find_auth_by_email(self, email: str) -> CredencialesUsuario | None:
        pass

    @abstractmethod
    def save(
        self,
        usuario: Usuario,
        pin_hash: str | None = None,
        linea_id: int | None = None,
        subruta_id: int | None = None,
    ) -> Usuario:
        pass

    @abstractmethod
    def asignar_subruta(self, usuario_id: UUID, subruta_id: int) -> Usuario | None:
        """Asigna la subruta de un jefe. Devuelve None si no tiene línea asignada."""
        pass

    @abstractmethod
    def finalizar_turno_activo_fuera_de_subruta(self, usuario_id: UUID, subruta_id: int) -> int:
        """Cierra el turno activo del chofer si opera otra subruta. Devuelve los turnos cerrados."""
        pass

    @abstractmethod
    def update_login_state(
        self,
        usuario_id: UUID,
        is_online: bool,
        intentos_fallidos: int,
        bloqueado_hasta: datetime | None,
    ) -> None:
        pass

    @abstractmethod
    def delete(self, usuario_id: UUID) -> None:
        pass

    @abstractmethod
    def desactivar(self, usuario_id: UUID) -> None:
        """Borrado lógico: deja el historial intacto y revoca el acceso."""
        pass

    @abstractmethod
    def count_admins(self) -> int:
        pass

    @abstractmethod
    def exists_by_dni(self, dni: str, exclude_id: UUID | None = None) -> bool:
        pass

    @abstractmethod
    def exists_by_telefono(self, telefono: str, exclude_id: UUID | None = None) -> bool:
        pass

    @abstractmethod
    def exists_by_email(self, email: str, exclude_id: UUID | None = None) -> bool:
        pass
