import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

load_dotenv()


@pytest.fixture(scope="session")
def test_engine():
    from app.infrastructure.database import Base
    from app.infrastructure.models import (  # noqa: F401
        categoria_model,
        cliente_model,
        estacion_model,
        refresh_token_model,
        reserva_model,
        token_recuperacion_model,
        usuario_model,
    )

    test_url = os.getenv("TEST_DATABASE_URL")
    database_url = os.getenv("DATABASE_URL")

    if not test_url:
        pytest.fail("Falta configurar TEST_DATABASE_URL.")

    url = make_url(test_url)

    if url.get_backend_name() != "postgresql":
        pytest.fail("Las pruebas requieren PostgreSQL.")

    if not url.database or not url.database.endswith("_test"):
        pytest.fail(
            "La base de datos de pruebas debe terminar en _test."
        )

    if database_url and url == make_url(database_url):
        pytest.fail(
            "TEST_DATABASE_URL no puede ser igual a DATABASE_URL."
        )

    engine = create_engine(test_url)

    Base.metadata.create_all(bind=engine)

    try:
        yield engine
    finally:
        engine.dispose()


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