"""Alembic environment. Connection settings come from the API's Settings."""

from alembic import context
from sqlalchemy import create_engine, pool

from hackin_api.config import Settings
from hackin_api.models import Base


def run_migrations() -> None:
    engine = create_engine(Settings().database_url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    raise SystemExit("Offline migrations are not supported; connect to a database.")
run_migrations()
