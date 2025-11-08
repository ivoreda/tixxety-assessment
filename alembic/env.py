from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from sqlalchemy import create_engine
from alembic import context
import os


# this is the Alembic Config object
config = context.config


# Interpret the config file for Python logging.
if config.config_file_name is not None:
fileConfig(config.config_file_name)


# set target metadata
from app.models.base import Base
from app.models import user, event, ticket # noqa: F401


target_metadata = Base.metadata


DB_URL = os.getenv("DATABASE_SYNC_URL")


# add PostGIS extension on start
CREATE_POSTGIS = "CREATE EXTENSION IF NOT EXISTS postgis"




def run_migrations_offline():
context.configure(url=DB_URL, target_metadata=target_metadata, literal_binds=True)
with context.begin_transaction():
context.execute(CREATE_POSTGIS)
context.run_migrations()


def run_migrations_online():
connectable = create_engine(DB_URL, poolclass=pool.NullPool)
with connectable.connect() as connection:
context.configure(connection=connection, target_metadata=target_metadata)
with context.begin_transaction():
connection.execute(CREATE_POSTGIS)
context.run_migrations()


if context.is_offline_mode():
run_migrations_offline()
else:
run_migrations_online()