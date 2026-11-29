import os
import subprocess
import sys
from uuid import uuid4

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

load_dotenv()


@pytest.fixture(scope="session")
def test_engine():
    test_url = os.getenv("TEST_DATABASE_URL")
    database_url = os.getenv("DATABASE_URL")

    if not test_url:
        pytest.fail("Falta configurar TEST_DATABASE_URL.")

    url = make_url(test_url)

    if url.get_backend_name() != "postgresql":
        pytest.fail("Las pruebas requieren PostgreSQL.")

    if not url.database or not url.database.endswith("_test"):
        pytest.fail("La base de datos de pruebas debe terminar en _test.")

    if database_url and url == make_url(database_url):
        pytest.fail("TEST_DATABASE_URL no puede ser igual a DATABASE_URL.")

    esquema = f"pruebas_{uuid4().hex}"

    engine_base = create_engine(url)

    with engine_base.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{esquema}"'))

    url_esquema = url.update_query_dict(
        {"options": f"-csearch_path={esquema}"}
    )

    engine = create_engine(url_esquema)

    entorno = os.environ.copy()
    entorno["DATABASE_URL"] = url_esquema.render_as_string(
        hide_password=False
    )

    try:
        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            env=entorno,
            check=True,
        )

        yield engine

    finally:
        engine.dispose()

        with engine_base.begin() as connection:
            connection.execute(
                text(f'DROP SCHEMA "{esquema}" CASCADE')
            )

        engine_base.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session

    finally:
        session.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()