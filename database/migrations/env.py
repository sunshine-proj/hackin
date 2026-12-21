"""Alembic environment. Connection settings come from the API's Settings."""

from alembic import context
from sqlalchemy import create_engine, pool

from hackin_api.config import Settings

# Set this to the models' metadata when the first tables are added in Phase 1.
target_metadata = None


def run_migrations() -> None:
    engine = create_engine(Settings().database_url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    raise SystemExit("Offline migrations are not supported; connect to a database.")
run_migrations()
