from app.domain.reserva import EstadoReserva, Reserva
from app.infrastructure.models.reserva_model import ReservaModel


def a_dominio(modelo: ReservaModel) -> Reserva:
    return Reserva(
        id=modelo.id,
        cliente_id=modelo.cliente_id,
        estacion_id=modelo.estacion_id,
        fecha=modelo.fecha,
        turno=modelo.turno,
        costo=modelo.costo,
        estado=EstadoReserva(modelo.estado),
    )


def a_modelo(entidad: Reserva) -> ReservaModel:
    return ReservaModel(
        id=entidad.id,
        cliente_id=entidad.cliente_id,
        estacion_id=entidad.estacion_id,
        fecha=entidad.fecha,
        turno=entidad.turno,
        costo=entidad.costo,
        estado=EstadoReserva(entidad.estado).value,
    )
