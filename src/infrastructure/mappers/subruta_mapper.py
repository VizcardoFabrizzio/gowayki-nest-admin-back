from src.domain.entities.subruta import Subruta
from src.infrastructure.models.subruta import Subruta as SubrutaModel


class SubrutaMapper:
    @staticmethod
    def to_domain(modelo: SubrutaModel) -> Subruta:
        return Subruta(
            id=modelo.id,
            linea_id=modelo.linea_id,
            linea_codigo=modelo.linea_codigo,
            linea_nombre=modelo.linea_nombre,
            codigo=modelo.codigo,
            nombre=modelo.nombre,
            activa=modelo.activa,
        )
