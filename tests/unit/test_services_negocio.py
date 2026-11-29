"""Pruebas unitarias de los services de negocio (repositorios simulados)."""

from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.application.services.categoria_service import CategoriaService
from app.application.services.cliente_service import ClienteService
from app.application.services.estacion_service import EstacionService
from app.application.services.reserva_service import ReservaService, calcular_costo
from app.domain.categoria import Categoria
from app.domain.cliente import Cliente
from app.domain.estacion import Estacion, EstadoEstacion
from app.domain.excepciones import (
    ConflictoError,
    RecursoNoEncontradoError,
    ReglaNegocioError,
)
from app.domain.reserva import EstadoReserva, Reserva

pytestmark = pytest.mark.unit


def _cliente(**cambios) -> Cliente:
    datos = {
        "id": 1,
        "nombre": "Ana Pruebas",
        "correo": "ana@gamer.cl",
        "telefono": "+56911112222",
    }
    datos.update(cambios)
    return Cliente(**datos)


def _categoria(**cambios) -> Categoria:
    datos = {"id": 1, "nombre": "PC Gama Alta", "tarifa_hora": 4500.0}
    datos.update(cambios)
    return Categoria(**datos)


def _estacion(estado=EstadoEstacion.DISPONIBLE) -> Estacion:
    return Estacion(
        id=1,
        codigo="PC-01",
        ubicacion="Box 1",
        categoria_id=1,
        estado=estado,
    )


def _reserva(estado=EstadoReserva.CONFIRMADA) -> Reserva:
    return Reserva(
        id=1,
        cliente_id=1,
        estacion_id=1,
        fecha=date(2030, 1, 10),
        turno="10:00-12:00",
        costo=9000.0,
        estado=estado,
    )


# --- ClienteService ---------------------------------------------------------


def test_cliente_crear_guarda_y_devuelve_el_cliente():
    repo = Mock()
    repo.guardar.side_effect = lambda cliente: cliente
    datos = SimpleNamespace(nombre="Ana", correo="ana@gamer.cl", telefono=None)

    creado = ClienteService(repo).crear(datos)

    assert creado.id is None
    assert creado.correo == "ana@gamer.cl"
    assert creado.fecha_registro is not None
    repo.guardar.assert_called_once()


def test_cliente_listar_devuelve_lo_que_entrega_el_repositorio():
    repo = Mock()
    repo.obtener_todos.return_value = [_cliente()]

    assert ClienteService(repo).listar() == [_cliente()]


def test_cliente_obtener_existente_y_no_existente():
    repo = Mock()
    repo.obtener_por_id.return_value = _cliente()
    servicio = ClienteService(repo)

    assert servicio.obtener(1).id == 1

    repo.obtener_por_id.return_value = None
    with pytest.raises(RecursoNoEncontradoError):
        servicio.obtener(99)


def test_cliente_actualizar_conserva_los_campos_no_enviados():
    repo = Mock()
    repo.obtener_por_id.return_value = _cliente()
    repo.actualizar.side_effect = lambda cliente: cliente
    datos = SimpleNamespace(nombre="Ana Nueva", correo=None, telefono=None)

    actualizado = ClienteService(repo).actualizar(1, datos)

    assert actualizado.nombre == "Ana Nueva"
    assert actualizado.correo == "ana@gamer.cl"
    assert actualizado.telefono == "+56911112222"


def test_cliente_actualizar_falla_si_el_repositorio_no_lo_encuentra():
    repo = Mock()
    repo.obtener_por_id.return_value = _cliente()
    repo.actualizar.return_value = None
    datos = SimpleNamespace(nombre="X", correo=None, telefono=None)

    with pytest.raises(RecursoNoEncontradoError):
        ClienteService(repo).actualizar(1, datos)


def test_cliente_eliminar_existente_y_no_existente():
    repo = Mock()
    repo.obtener_por_id.return_value = _cliente()
    servicio = ClienteService(repo)

    servicio.eliminar(1)
    repo.eliminar.assert_called_once_with(1)

    repo.obtener_por_id.return_value = None
    with pytest.raises(RecursoNoEncontradoError):
        servicio.eliminar(99)


# --- CategoriaService -------------------------------------------------------


def test_categoria_crear_y_listar():
    repo = Mock()
    repo.guardar.side_effect = lambda categoria: categoria
    repo.obtener_todos.return_value = [_categoria()]
    servicio = CategoriaService(repo)
    datos = SimpleNamespace(
        nombre="PS5", tarifa_hora=3500.0, descripcion=None, plataforma="Consola"
    )

    creada = servicio.crear(datos)

    assert creada.nombre == "PS5"
    assert creada.tarifa_hora == 3500.0
    assert servicio.listar() == [_categoria()]


def test_categoria_obtener_existente_y_no_existente():
    repo = Mock()
    repo.obtener_por_id.return_value = _categoria()
    servicio = CategoriaService(repo)

    assert servicio.obtener(1).nombre == "PC Gama Alta"

    repo.obtener_por_id.return_value = None
    with pytest.raises(RecursoNoEncontradoError):
        servicio.obtener(99)


# --- EstacionService --------------------------------------------------------


def _servicio_estacion(estacion=None, categoria=None):
    estacion_repo = Mock()
    estacion_repo.obtener_por_id.return_value = estacion
    estacion_repo.guardar.side_effect = lambda e: e
    estacion_repo.actualizar.side_effect = lambda e: e
    categoria_repo = Mock()
    categoria_repo.obtener_por_id.return_value = categoria
    return EstacionService(estacion_repo, categoria_repo), estacion_repo


def test_estacion_obtener_inexistente_lanza_no_encontrado():
    servicio, _ = _servicio_estacion(estacion=None)

    with pytest.raises(RecursoNoEncontradoError):
        servicio.obtener(99)


def test_estacion_validar_disponible_acepta_disponible():
    servicio, _ = _servicio_estacion(estacion=_estacion())

    assert servicio.validar_disponible(1).codigo == "PC-01"


@pytest.mark.parametrize(
    "estado",
    [EstadoEstacion.EN_MANTENCION, EstadoEstacion.FUERA_DE_SERVICIO],
)
def test_estacion_validar_disponible_rechaza_estados_no_disponibles(estado):
    servicio, _ = _servicio_estacion(estacion=_estacion(estado))

    with pytest.raises(ReglaNegocioError):
        servicio.validar_disponible(1)


def test_estacion_crear_con_categoria_existente():
    servicio, repo = _servicio_estacion(categoria=_categoria())
    datos = SimpleNamespace(codigo="PC-09", ubicacion="Box 9", categoria_id=1)

    creada = servicio.crear(datos)

    assert creada.codigo == "PC-09"
    assert creada.estado == EstadoEstacion.DISPONIBLE
    repo.guardar.assert_called_once()


def test_estacion_crear_con_categoria_inexistente():
    servicio, repo = _servicio_estacion(categoria=None)
    datos = SimpleNamespace(codigo="PC-09", ubicacion="Box 9", categoria_id=99)

    with pytest.raises(RecursoNoEncontradoError):
        servicio.crear(datos)

    repo.guardar.assert_not_called()


def test_estacion_listar_y_cambiar_estado():
    servicio, repo = _servicio_estacion(estacion=_estacion())
    repo.obtener_todos.return_value = [_estacion()]

    assert len(servicio.listar()) == 1

    actualizada = servicio.cambiar_estado(1, EstadoEstacion.EN_MANTENCION)
    assert actualizada.estado == EstadoEstacion.EN_MANTENCION


# --- ReservaService ---------------------------------------------------------


def _servicio_reserva(
    cliente=None, conflicto=False, reserva=None, estacion_valida=True
):
    reserva_repo = Mock()
    reserva_repo.obtener_por_id.return_value = reserva
    reserva_repo.existe_conflicto.return_value = conflicto
    reserva_repo.guardar.side_effect = lambda r: r
    reserva_repo.actualizar.side_effect = lambda r: r

    estacion_service = Mock()
    if estacion_valida:
        estacion_service.validar_disponible.return_value = _estacion()
    else:
        estacion_service.validar_disponible.side_effect = ReglaNegocioError(
            "Estación no disponible"
        )

    cliente_repo = Mock()
    cliente_repo.obtener_por_id.return_value = cliente

    categoria_repo = Mock()
    categoria_repo.obtener_por_id.return_value = _categoria()

    servicio = ReservaService(
        reserva_repo, estacion_service, cliente_repo, categoria_repo
    )
    return servicio, reserva_repo


def _datos_reserva():
    return SimpleNamespace(
        cliente_id=1,
        estacion_id=1,
        fecha=date(2030, 1, 10),
        turno="10:00-12:00",
    )


def test_calcular_costo_es_tarifa_por_duracion_en_horas():
    assert calcular_costo(_categoria(tarifa_hora=4500.0), "10:00-12:00") == 9000.0
    assert calcular_costo(_categoria(tarifa_hora=4000.0), "10:00-10:30") == 2000.0


def test_reserva_crear_calcula_costo_y_queda_confirmada():
    servicio, repo = _servicio_reserva(cliente=_cliente())

    creada = servicio.crear(_datos_reserva())

    assert creada.costo == 9000.0
    assert creada.estado == EstadoReserva.CONFIRMADA
    repo.guardar.assert_called_once()


def test_reserva_crear_con_cliente_inexistente():
    servicio, repo = _servicio_reserva(cliente=None)

    with pytest.raises(RecursoNoEncontradoError):
        servicio.crear(_datos_reserva())

    repo.guardar.assert_not_called()


def test_reserva_crear_con_estacion_no_disponible_rn2():
    servicio, repo = _servicio_reserva(cliente=_cliente(), estacion_valida=False)

    with pytest.raises(ReglaNegocioError):
        servicio.crear(_datos_reserva())

    repo.guardar.assert_not_called()


def test_reserva_crear_con_turno_ocupado_rn1():
    servicio, repo = _servicio_reserva(cliente=_cliente(), conflicto=True)

    with pytest.raises(ConflictoError):
        servicio.crear(_datos_reserva())

    repo.guardar.assert_not_called()


def test_reserva_obtener_inexistente():
    servicio, _ = _servicio_reserva(reserva=None)

    with pytest.raises(RecursoNoEncontradoError):
        servicio.obtener(99)


def test_reserva_completar_sin_estar_en_curso_viola_rn3():
    servicio, repo = _servicio_reserva(reserva=_reserva(EstadoReserva.CONFIRMADA))

    with pytest.raises(ReglaNegocioError):
        servicio.cambiar_estado(1, EstadoReserva.COMPLETADA)

    repo.actualizar.assert_not_called()


def test_reserva_completar_desde_en_curso_es_valido():
    servicio, _ = _servicio_reserva(reserva=_reserva(EstadoReserva.EN_CURSO))

    actualizada = servicio.cambiar_estado(1, EstadoReserva.COMPLETADA)

    assert actualizada.estado == EstadoReserva.COMPLETADA


def test_reserva_cancelar_no_exige_estar_en_curso():
    servicio, _ = _servicio_reserva(reserva=_reserva(EstadoReserva.CONFIRMADA))

    actualizada = servicio.cambiar_estado(1, EstadoReserva.CANCELADA)

    assert actualizada.estado == EstadoReserva.CANCELADA


def test_reserva_eliminar_existente_y_no_existente():
    servicio, repo = _servicio_reserva(reserva=_reserva())

    servicio.eliminar(1)
    repo.eliminar.assert_called_once_with(1)

    repo.obtener_por_id.return_value = None
    with pytest.raises(RecursoNoEncontradoError):
        servicio.eliminar(99)


def test_reserva_listar_arma_la_paginacion():
    servicio, repo = _servicio_reserva()
    repo.listar_filtrado.return_value = ([_reserva()], 5)

    resultado = servicio.listar(None, "fecha", "asc", 1, 2)

    assert resultado["total"] == 5
    assert resultado["total_paginas"] == 3
    assert resultado["items"] == [_reserva()]
    repo.listar_filtrado.assert_called_once_with(None, "fecha", "asc", 1, 2)
