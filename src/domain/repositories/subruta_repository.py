from abc import ABC, abstractmethod

from src.domain.entities.subruta import Subruta


class SubrutaRepository(ABC):
    @abstractmethod
    def find_by_id(self, subruta_id: int) -> Subruta | None:
        pass
