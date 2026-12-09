from alembic import context
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import engine_from_config, pool

from ecommerce_api.models import get_database_url
from ecommerce_api.models.meta import Base

config = context.config
setup_logging(config.config_file_name)
settings = get_appsettings(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline():
    """Menjalankan migrasi dalam mode offline (tanpa koneksi DB langsung)."""
    url = get_database_url(settings)
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={'paramstyle': 'named'},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Menjalankan migrasi dalam mode online ke database PostgreSQL."""
    alembic_settings = dict(settings)
    alembic_settings['sqlalchemy.url'] = get_database_url(settings)

    connectable = engine_from_config(
        alembic_settings,
        prefix='sqlalchemy.',
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
