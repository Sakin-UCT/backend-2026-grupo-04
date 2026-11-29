from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.infrastructure.models.cliente_model import ClienteModel
from app.domain.cliente import Cliente
from app.domain.excepciones import ConflictoError
from app.infrastructure.mappers.cliente_mapper import (
    a_dominio as cliente_to_domain,
    a_modelo as cliente_to_model,
)


class ClienteRepository:
    def __init__(self, db: Session):
        self.db = db

    def obtener_todos(self) -> list[Cliente]:
        modelos = self.db.query(ClienteModel).all()
        return [cliente_to_domain(m) for m in modelos]

    def obtener_por_id(self, cliente_id: int) -> Cliente | None:
        modelo = (
            self.db.query(ClienteModel).filter(ClienteModel.id == cliente_id).first()
        )
        return cliente_to_domain(modelo) if modelo else None

    def guardar(self, cliente: Cliente) -> Cliente:
        modelo = cliente_to_model(cliente)
        try:
            self.db.add(modelo)
            self.db.commit()
            self.db.refresh(modelo)
            return cliente_to_domain(modelo)
        except IntegrityError:
            self.db.rollback()
            raise ConflictoError("El correo ya está registrado.")

    def actualizar(self, cliente: Cliente) -> Cliente | None:
        modelo = (
            self.db.query(ClienteModel).filter(ClienteModel.id == cliente.id).first()
        )
        if not modelo:
            return None

        modelo.nombre = cliente.nombre
        modelo.correo = cliente.correo
        modelo.telefono = cliente.telefono

        try:
            self.db.commit()
            self.db.refresh(modelo)
            return cliente_to_domain(modelo)
        except IntegrityError:
            self.db.rollback()
            raise ConflictoError("El correo ya pertenece a otro cliente.")

    def eliminar(self, cliente_id: int) -> bool:
        modelo = (
            self.db.query(ClienteModel).filter(ClienteModel.id == cliente_id).first()
        )
        if not modelo:
            return False
        try:
            self.db.delete(modelo)
            self.db.commit()
            return True
        except IntegrityError:
            self.db.rollback()
            raise ConflictoError(
                "No se puede eliminar el cliente porque tiene reservas asociadas."
            )
