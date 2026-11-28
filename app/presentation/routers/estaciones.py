from fastapi import APIRouter, Depends, Path, status
from sqlalchemy.orm import Session
<<<<<<< HEAD
from app.presentation.dependencies import get_db
from app.presentation.schemas.estacion_schema import (
    EstacionCreate,
    EstacionUpdate,
    EstacionResponse,
)
=======
>>>>>>> 98d26363c416bf3f4f2eb65ebf6c7d994a6683a9
from app.application.services.estacion_service import EstacionService
from app.infrastructure.repositories.categoria_repo import CategoriaRepository
from app.infrastructure.repositories.estacion_repo import EstacionRepository
from app.presentation.dependencies import get_db
from app.presentation.schemas.estacion_schema import EstacionCreate, EstacionResponse, EstacionUpdate
from app.presentation.security.permisos import requiere_perfil
from app.presentation.security.usuario_actual import get_usuario_actual

router = APIRouter(prefix="/estaciones", tags=["Estaciones"])


def get_estacion_service(db: Session = Depends(get_db)):
    estacion_repo = EstacionRepository(db)
    categoria_repo = CategoriaRepository(db)
    return EstacionService(estacion_repo, categoria_repo)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=EstacionResponse,
    dependencies=[Depends(get_usuario_actual)],
    summary="Crear una estación",
    description="Registra una estación nueva asociada a una categoría existente. "
    "Queda disponible por defecto.",
    responses={
        401: {"description": "Usuario no autenticado"},
        404: {"description": "La categoría indicada no existe"},
        409: {"description": "Ya existe una estación con ese código"},
        422: {"description": "Datos inválidos"},
    },
)
def crear_estacion(
    datos: EstacionCreate,
    service: EstacionService = Depends(get_estacion_service),
):
    return service.crear(datos)


@router.get(
    "",
    response_model=list[EstacionResponse],
    summary="Listar estaciones",
    description="Devuelve todas las estaciones registradas.",
)
def listar_estaciones(service: EstacionService = Depends(get_estacion_service)):
    return service.listar()


@router.get(
    "/{estacion_id}",
    response_model=EstacionResponse,
    summary="Obtener una estación por ID",
    description="Devuelve los datos de una estación.",
    responses={404: {"description": "La estación no existe"}},
)
def obtener_estacion(
    estacion_id: int = Path(..., ge=1, description="ID de la estación"),
    service: EstacionService = Depends(get_estacion_service),
):
    return service.obtener(estacion_id)


@router.patch(
    "/{estacion_id}",
    response_model=EstacionResponse,
    dependencies=[Depends(requiere_perfil("encargado"))],
    summary="Cambiar el estado de una estación",
    description="Marca la estación como disponible, en mantención o fuera de servicio.",
    responses={
        401: {"description": "Usuario no autenticado"},
        403: {"description": "Permisos insuficientes"},
        404: {"description": "La estación no existe"},
        422: {"description": "Estado inválido"},
    },
)
def cambiar_estado_estacion(
    datos: EstacionUpdate,
    estacion_id: int = Path(..., ge=1, description="ID de la estación"),
    service: EstacionService = Depends(get_estacion_service),
):
    return service.cambiar_estado(estacion_id, datos.estado)
