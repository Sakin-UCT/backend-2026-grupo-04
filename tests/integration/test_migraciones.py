import os
import subprocess
import sys
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url


@pytest.mark.integration
def test_migraciones():
    test_url = os.getenv("TEST_DATABASE_URL")

    assert test_url, "Falta configurar TEST_DATABASE_URL."

    url = make_url(test_url)

    assert url.get_backend_name() == "postgresql"
    assert url.database
    assert url.database.endswith("_test")

    esquema = f"migraciones_{uuid4().hex}"

    engine = create_engine(test_url)

    with engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{esquema}"'))

    url_esquema = url.update_query_dict(
        {"options": f"-csearch_path={esquema}"}
    )

    entorno = os.environ.copy()
    entorno["DATABASE_URL"] = url_esquema.render_as_string(
        hide_password=False
    )

    engine_esquema = create_engine(url_esquema)

    def ejecutar_alembic(*argumentos):
        resultado = subprocess.run(
            [sys.executable, "-m", "alembic", *argumentos],
            env=entorno,
            capture_output=True,
            text=True,
        )

        assert resultado.returncode == 0, (
            resultado.stdout + resultado.stderr
        )

        return resultado.stdout

    try:
        heads = ejecutar_alembic("heads")

        assert heads.count("(head)") == 1

        ejecutar_alembic("upgrade", "head")

        tablas = set(inspect(engine_esquema).get_table_names())

        tablas_esperadas = {
            "clientes",
            "categorias_estacion",
            "estaciones",
            "reservas",
            "usuarios",
            "refresh_tokens",
            "tokens_recuperacion",
            "alembic_version",
        }

        assert tablas_esperadas.issubset(tablas)

        columnas = {
            columna["name"]: columna
            for columna in inspect(engine_esquema).get_columns("usuarios")
        }

        assert "token_version" in columnas
        assert columnas["token_version"]["nullable"] is False

        ejecutar_alembic("check")

        ejecutar_alembic("downgrade", "base")

        tablas_restantes = set(
            inspect(engine_esquema).get_table_names()
        )

        assert not (
            tablas_esperadas - {"alembic_version"}
        ).intersection(tablas_restantes)

        ejecutar_alembic("upgrade", "head")

    finally:
        engine_esquema.dispose()

        with engine.begin() as connection:
            connection.execute(
                text(f'DROP SCHEMA "{esquema}" CASCADE')
            )

        engine.dispose()