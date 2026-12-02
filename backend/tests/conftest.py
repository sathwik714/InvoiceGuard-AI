import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.db.base import Base
from backend.db.dependencies import get_db
from backend.main import app
from backend.models.invoices import Invoice
from backend.models.invoice_status_history import InvoiceStatusHistory


@pytest.fixture(scope="session")
def test_engine():
    """
    Created  a database engine connected to the test database.
    """

    test_database_url = URL.create(
        drivername = "postgresql+psycopg",
        username = settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port = settings.DB_PORT,
        database="invoiceguard_test",

    )

    engine = create_engine(
        test_database_url,
        pool_pre_ping=True,
    )

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    yield engine

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind = connection,
        join_transaction_mode = "create_savepoint",
    )

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


    