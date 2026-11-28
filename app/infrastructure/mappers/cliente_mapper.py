from app.domain.cliente import Cliente
from app.infrastructure.models.cliente_model import ClienteModel


def a_dominio(modelo: ClienteModel) -> Cliente:
    return Cliente(
        id=modelo.id,
        nombre=modelo.nombre,
        correo=modelo.correo,
        telefono=modelo.telefono,
        fecha_registro=modelo.fecha_registro,
    )


def a_modelo(entidad: Cliente) -> ClienteModel:
    return ClienteModel(
        id=entidad.id,
        nombre=entidad.nombre,
        correo=entidad.correo,
        telefono=entidad.telefono,
<<<<<<< HEAD
=======
        fecha_registro=entidad.fecha_registro,
>>>>>>> 98d26363c416bf3f4f2eb65ebf6c7d994a6683a9
    )
