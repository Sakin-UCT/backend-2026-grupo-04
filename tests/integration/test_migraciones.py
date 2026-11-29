from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import inspect

from app.infrastructure.database import Base, engine

pytestmark = pytest.mark.integration

RAIZ = Path(__file__).resolve().parents[2]

TABLAS_ESPERADAS = {
    "categorias_estacion",
    "clientes",
    "estaciones",
    "reservas",
    "usuarios",
    "refresh_tokens",
    "tokens_recuperacion",
}


def _configuracion_alembic() -> Config:
    cfg = Config(str(RAIZ / "alembic.ini"))
    cfg.set_main_option("script_location", str(RAIZ / "migrations"))
    return cfg


def test_existe_una_sola_cabeza_de_migraciones():
    script = ScriptDirectory.from_config(_configuracion_alembic())

    assert len(script.get_heads()) == 1


def test_upgrade_head_crea_todas_las_tablas(bd_migrada):
    tablas = set(inspect(engine).get_table_names())

    assert TABLAS_ESPERADAS <= tablas


def test_modelos_coinciden_con_la_base_migrada(bd_migrada):
    with engine.connect() as conexion:
        contexto = MigrationContext.configure(conexion)
        diferencias = compare_metadata(contexto, Base.metadata)

    assert diferencias == [], f"Diferencias entre modelos y migraciones: {diferencias}"