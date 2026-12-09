import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.pool import StaticPool
import transaction
from webtest import TestApp

from ecommerce_api import main
from ecommerce_api.models import get_session_factory, get_tm_session
from ecommerce_api.models.meta import Base


@pytest.fixture
def dbengine():
    """Engine SQLite in-memory dengan StaticPool dan dukungan FOREIGN KEY aktif."""
    engine = create_engine(
        'sqlite:///:memory:',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, 'connect')
    def enable_sqlite_fk(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()

    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def dbsession(dbengine):
    """Sesi SQLAlchemy terisolasi per test case dengan rollback otomatis saat teardown."""
    session_factory = get_session_factory(dbengine)
    tm = transaction.TransactionManager(explicit=True)
    tm.begin()
    session = get_tm_session(session_factory, tm)
    try:
        yield session
    finally:
        tm.abort()


@pytest.fixture
def testapp(dbengine):
    """Instance WebTest TestApp untuk menguji endpoint HTTP REST API secara end-to-end."""
    settings = {
        'sqlalchemy.url': 'sqlite:///:memory:',
        'dbengine': dbengine,
        'tm.manager_hook': 'pyramid_tm.explicit_manager',
    }
    app = main({}, **settings)
    return TestApp(app)
