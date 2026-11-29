"""Pruebas de integración de los repositorios de negocio contra PostgreSQL."""

from datetime import date, datetime, timezone
from uuid import uuid4

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.domain.categoria import Categoria
from app.domain.cliente import Cliente
from app.domain.estacion import Estacion, EstadoEstacion
from app.domain.excepciones import ConflictoError
from app.domain.reserva import EstadoReserva, Reserva
from app.infrastructure.repositories.categoria_repo import CategoriaRepository
from app.infrastructure.repositories.cliente_repo import ClienteRepository
from app.infrastructure.repositories.estacion_repo import EstacionRepository
from app.infrastructure.repositories.reserva_repo import ReservaRepository

pytestmark = pytest.mark.integration

FECHA = date(2031, 5, 20)


def _unico(prefijo: str) -> str:
    return f"{prefijo}{uuid4().hex[:8]}"


def _nuevo_cliente(correo: str | None = None) -> Cliente:
    return Cliente(
        nombre="Cliente Prueba",
        correo=correo or f"{_unico('c')}@gamer.cl",
        telefono="+56900000000",
        fecha_registro=datetime.now(timezone.utc),
    )


def _nueva_reserva(
    cliente,
    estacion,
    turno="10:00-11:00",
    costo=4000.0,
    estado=EstadoReserva.CONFIRMADA,
) -> Reserva:
    return Reserva(
        cliente_id=cliente.id,
        estacion_id=estacion.id,
        fecha=FECHA,
        turno=turno,
        costo=costo,
        estado=estado,
    )


@pytest.fixture
def categoria(db_session):
    return CategoriaRepository(db_session).guardar(
        Categoria(
            nombre=_unico("Cat-"),
            tarifa_hora=4000.0,
            descripcion="Categoría de prueba",
            plataforma="PC",
        )
    )


@pytest.fixture
def cliente(db_session):
    return ClienteRepository(db_session).guardar(_nuevo_cliente())


@pytest.fixture
def estacion(db_session, categoria):
    return EstacionRepository(db_session).guardar(
        Estacion(codigo=_unico("E-"), ubicacion="Box 1", categoria_id=categoria.id)
    )


# --- Categorías -------------------------------------------------------------


def test_categoria_guardar_obtener_y_listar(db_session, categoria):
    repo = CategoriaRepository(db_session)

    assert categoria.id is not None
    assert repo.obtener_por_id(categoria.id).nombre == categoria.nombre
    assert categoria.id in [c.id for c in repo.obtener_todos()]
    assert repo.obtener_por_id(-1) is None


def test_categoria_con_nombre_repetido_lanza_conflicto(db_session, categoria):
    repo = CategoriaRepository(db_session)

    with pytest.raises(ConflictoError):
        repo.guardar(Categoria(nombre=categoria.nombre, tarifa_hora=1000.0))


# --- Clientes ---------------------------------------------------------------


def test_cliente_guardar_obtener_y_listar(db_session, cliente):
    repo = ClienteRepository(db_session)

    assert cliente.id is not None
    assert repo.obtener_por_id(cliente.id).correo == cliente.correo
    assert cliente.id in [c.id for c in repo.obtener_todos()]
    assert repo.obtener_por_id(-1) is None


def test_cliente_actualizar_cambia_los_datos(db_session, cliente):
    repo = ClienteRepository(db_session)
    cliente.nombre = "Nombre Nuevo"
    cliente.telefono = "+56911111111"

    actualizado = repo.actualizar(cliente)

    assert actualizado.nombre == "Nombre Nuevo"
    assert repo.obtener_por_id(cliente.id).telefono == "+56911111111"


def test_cliente_actualizar_inexistente_devuelve_none(db_session):
    repo = ClienteRepository(db_session)

    assert repo.actualizar(Cliente(id=-1, nombre="X", correo="x@gamer.cl")) is None


def test_cliente_actualizar_con_correo_ajeno_lanza_conflicto(db_session, cliente):
    repo = ClienteRepository(db_session)
    otro = repo.guardar(_nuevo_cliente())
    cliente.correo = otro.correo

    with pytest.raises(ConflictoError):
        repo.actualizar(cliente)


def test_cliente_con_correo_repetido_lanza_conflicto(db_session, cliente):
    repo = ClienteRepository(db_session)

    with pytest.raises(ConflictoError):
        repo.guardar(_nuevo_cliente(correo=cliente.correo))


def test_cliente_eliminar_existente_e_inexistente(db_session, cliente):
    repo = ClienteRepository(db_session)

    assert repo.eliminar(cliente.id) is True
    assert repo.obtener_por_id(cliente.id) is None
    assert repo.eliminar(cliente.id) is False


def test_cliente_con_reservas_no_se_puede_eliminar(db_session, cliente, estacion):
    ReservaRepository(db_session).guardar(_nueva_reserva(cliente, estacion))

    with pytest.raises(ConflictoError):
        ClienteRepository(db_session).eliminar(cliente.id)


# --- Estaciones -------------------------------------------------------------


def test_estacion_guardar_y_buscar(db_session, estacion):
    repo = EstacionRepository(db_session)

    assert estacion.id is not None
    assert estacion.estado == EstadoEstacion.DISPONIBLE
    assert repo.obtener_por_id(estacion.id).codigo == estacion.codigo
    assert repo.obtener_por_codigo(estacion.codigo).id == estacion.id
    assert repo.obtener_por_codigo("NO-EXISTE") is None
    assert repo.obtener_por_id(-1) is None
    assert estacion.id in [e.id for e in repo.obtener_todos()]


def test_estacion_actualizar_cambia_ubicacion_y_estado(db_session, estacion):
    repo = EstacionRepository(db_session)
    estacion.ubicacion = "Box 7"
    estacion.estado = EstadoEstacion.EN_MANTENCION

    actualizada = repo.actualizar(estacion)

    assert actualizada.ubicacion == "Box 7"
    assert actualizada.estado == EstadoEstacion.EN_MANTENCION


def test_estacion_actualizar_sin_id_o_inexistente_devuelve_none(db_session, categoria):
    repo = EstacionRepository(db_session)
    sin_id = Estacion(codigo="SIN-ID", ubicacion="X", categoria_id=categoria.id)
    inexistente = Estacion(
        id=-1, codigo="NO-EXISTE", ubicacion="X", categoria_id=categoria.id
    )

    assert repo.actualizar(sin_id) is None
    assert repo.actualizar(inexistente) is None


def test_estacion_con_codigo_repetido_lanza_conflicto(db_session, estacion):
    repo = EstacionRepository(db_session)

    with pytest.raises(ConflictoError):
        repo.guardar(
            Estacion(
                codigo=estacion.codigo,
                ubicacion="Otro box",
                categoria_id=estacion.categoria_id,
            )
        )


def test_estacion_con_categoria_inexistente_lanza_conflicto(db_session):
    repo = EstacionRepository(db_session)

    with pytest.raises(ConflictoError):
        repo.guardar(Estacion(codigo=_unico("E-"), ubicacion="X", categoria_id=-1))


def test_estacion_con_codigo_demasiado_largo_propaga_error_de_base(
    db_session, categoria
):
    repo = EstacionRepository(db_session)

    with pytest.raises(SQLAlchemyError):
        repo.guardar(
            Estacion(codigo="X" * 40, ubicacion="X", categoria_id=categoria.id)
        )


# --- Reservas ---------------------------------------------------------------


def test_reserva_guardar_obtener_y_listar(db_session, cliente, estacion):
    repo = ReservaRepository(db_session)

    creada = repo.guardar(_nueva_reserva(cliente, estacion))

    assert creada.id is not None
    assert creada.estado == EstadoReserva.CONFIRMADA
    assert repo.obtener_por_id(creada.id).turno == "10:00-11:00"
    assert creada.id in [r.id for r in repo.obtener_todos()]
    assert repo.obtener_por_id(-1) is None


def test_reserva_actualizar_cambia_estado_y_costo(db_session, cliente, estacion):
    repo = ReservaRepository(db_session)
    creada = repo.guardar(_nueva_reserva(cliente, estacion))
    creada.estado = EstadoReserva.EN_CURSO
    creada.costo = 5000.0

    actualizada = repo.actualizar(creada)

    assert actualizada.estado == EstadoReserva.EN_CURSO
    assert actualizada.costo == 5000.0


def test_reserva_actualizar_sin_id_o_inexistente_devuelve_none(
    db_session, cliente, estacion
):
    repo = ReservaRepository(db_session)
    sin_id = _nueva_reserva(cliente, estacion)
    inexistente = _nueva_reserva(cliente, estacion)
    inexistente.id = -1

    assert repo.actualizar(sin_id) is None
    assert repo.actualizar(inexistente) is None


def test_reserva_eliminar_existente_e_inexistente(db_session, cliente, estacion):
    repo = ReservaRepository(db_session)
    creada = repo.guardar(_nueva_reserva(cliente, estacion))

    assert repo.eliminar(creada.id) is True
    assert repo.obtener_por_id(creada.id) is None
    assert repo.eliminar(creada.id) is False


def test_reserva_existe_conflicto_solo_con_reservas_activas(
    db_session, cliente, estacion
):
    repo = ReservaRepository(db_session)
    repo.guardar(_nueva_reserva(cliente, estacion, estado=EstadoReserva.CANCELADA))

    assert not repo.existe_conflicto(estacion.id, FECHA, "10:00-11:00")

    repo.guardar(_nueva_reserva(cliente, estacion))

    assert repo.existe_conflicto(estacion.id, FECHA, "10:00-11:00")
    assert not repo.existe_conflicto(estacion.id, FECHA, "11:00-12:00")


def test_reserva_activa_repetida_lanza_conflicto_rn1(db_session, cliente, estacion):
    repo = ReservaRepository(db_session)
    repo.guardar(_nueva_reserva(cliente, estacion))

    with pytest.raises(ConflictoError):
        repo.guardar(_nueva_reserva(cliente, estacion))


def test_reserva_con_turno_demasiado_largo_propaga_error_de_base(
    db_session, cliente, estacion
):
    repo = ReservaRepository(db_session)

    with pytest.raises(SQLAlchemyError):
        repo.guardar(_nueva_reserva(cliente, estacion, turno="10:00-11:00-extra"))


def test_reserva_listar_filtrado_por_fecha_con_orden_y_paginacion(
    db_session, cliente, estacion
):
    repo = ReservaRepository(db_session)
    repo.guardar(_nueva_reserva(cliente, estacion, "10:00-11:00", costo=1000.0))
    repo.guardar(_nueva_reserva(cliente, estacion, "11:00-12:00", costo=3000.0))
    repo.guardar(_nueva_reserva(cliente, estacion, "12:00-13:00", costo=2000.0))

    items, total = repo.listar_filtrado(
        fecha=FECHA, ordenar_por="costo", direccion="desc"
    )

    assert total == 3
    assert [r.costo for r in items] == [3000.0, 2000.0, 1000.0]

    items, total = repo.listar_filtrado(fecha=FECHA, pagina=2, limite=2)

    assert total == 3
    assert len(items) == 1

    items, total = repo.listar_filtrado(fecha=date(2031, 5, 21))

    assert total == 0
    assert items == []


def test_reserva_listar_filtrado_valida_los_parametros(db_session):
    repo = ReservaRepository(db_session)

    with pytest.raises(ValueError):
        repo.listar_filtrado(ordenar_por="columna_inexistente")
    with pytest.raises(ValueError):
        repo.listar_filtrado(direccion="arriba")
    with pytest.raises(ValueError):
        repo.listar_filtrado(pagina=0)
    with pytest.raises(ValueError):
        repo.listar_filtrado(limite=0)
