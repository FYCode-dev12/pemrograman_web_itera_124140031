import os
from dotenv import load_dotenv
from sqlalchemy import engine_from_config
from sqlalchemy.orm import configure_mappers, sessionmaker
import zope.sqlalchemy

# Import semua model agar terdaftar pada Base.metadata sebelum configure_mappers()
from .category import Category  # noqa: F401
from .product import Product  # noqa: F401

load_dotenv()

configure_mappers()


def get_database_url(settings=None):
    """Resolve URL database dari env DATABASE_URL kecuali saat mode testing SQLite."""
    settings = settings or {}
    if 'dbengine' in settings:
        return settings.get('sqlalchemy.url')

    configured_url = settings.get('sqlalchemy.url', '')
    if configured_url.startswith('sqlite'):
        return configured_url

    env_url = os.environ.get('DATABASE_URL')
    if env_url:
        return env_url

    if configured_url:
        return configured_url

    raise RuntimeError(
        'DATABASE_URL tidak ditemukan di environment maupun sqlalchemy.url pada file konfigurasi.'
    )


def get_engine(settings, prefix='sqlalchemy.'):
    config = dict(settings)
    config[f'{prefix}url'] = get_database_url(settings)
    return engine_from_config(config, prefix)


def get_session_factory(engine):
    factory = sessionmaker()
    factory.configure(bind=engine)
    return factory


def get_tm_session(session_factory, transaction_manager, request=None):
    """Membuat sesi SQLAlchemy yang terhubung dengan Pyramid transaction manager."""
    dbsession = session_factory(info={'request': request})
    zope.sqlalchemy.register(
        dbsession, transaction_manager=transaction_manager
    )
    return dbsession


def includeme(config):
    """Mendaftarkan engine, session factory, dan request.dbsession ke Pyramid Configurator."""
    settings = config.get_settings()
    settings['tm.manager_hook'] = 'pyramid_tm.explicit_manager'

    config.include('pyramid_tm')
    config.include('pyramid_retry')

    if 'dbengine' in settings:
        engine = settings['dbengine']
    else:
        engine = get_engine(settings)

    session_factory = get_session_factory(engine)
    config.registry['dbsession_factory'] = session_factory

    config.add_request_method(
        lambda r: get_tm_session(session_factory, r.tm, request=r),
        'dbsession',
        reify=True,
    )
