from app.domain.estacion import Estacion, EstadoEstacion
from app.infrastructure.models.estacion_model import EstacionModel


def a_dominio(modelo: EstacionModel) -> Estacion:
    return Estacion(
        id=modelo.id,
        codigo=modelo.codigo,
        ubicacion=modelo.ubicacion,
        categoria_id=modelo.categoria_id,
        estado=EstadoEstacion(modelo.estado),
    )


def a_modelo(entidad: Estacion) -> EstacionModel:
    return EstacionModel(
        id=entidad.id,
        codigo=entidad.codigo,
        ubicacion=entidad.ubicacion,
        categoria_id=entidad.categoria_id,
        estado=EstadoEstacion(entidad.estado).value,
    )
