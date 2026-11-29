from pydantic import BaseModel, EmailStr, field_validator

from app.presentation.schemas.auth_schemas import validar_password_segura


class SolicitudRecuperacion(BaseModel):
    correo: EmailStr


class RestablecerPassword(BaseModel):
    token: str
    nueva_password: str

    @field_validator("nueva_password")
    @classmethod
    def validar_nueva_password(cls, valor: str) -> str:
        return validar_password_segura(valor)


class MensajeRecuperacionResponse(BaseModel):
    mensaje: str
    token_debug: str | None = None
