from src.domain.entities.subruta import Subruta
from src.domain.repositories.subruta_repository import SubrutaRepository
from src.infrastructure.mappers.subruta_mapper import SubrutaMapper
from src.infrastructure.models.subruta import Subruta as SubrutaModel


class DjangoSubrutaRepository(SubrutaRepository):
    def find_by_id(self, subruta_id: int) -> Subruta | None:
        modelo = SubrutaModel.objects.filter(id=subruta_id).first()
        return SubrutaMapper.to_domain(modelo) if modelo else None
