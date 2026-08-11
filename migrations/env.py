# MAKE SURE TO CHANGE WORKAPP VERSION BETWEEN UPDATES

from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).parent.parent # Exits the env file into the migrations folder, then exits the migrations folder into the project root folder.
APP_DIRECTORY = PROJECT_ROOT / 'Phase1' / 'workapp1.12' # Navigates into the Phase1 folder, then into the workapp1.5 folder.
sys.path.insert(0, str(APP_DIRECTORY)) # Inserts the workapp1.5 folder into the system path so that we can import modules from it.

# We can now import our models and database configuration from the workapp1.5 folder

from database import Base, DATABASE_URL  # Import the Base object and database URL from your database module

import models  # Import your models to ensure they are registered with the Base metadata
# Even though we never directly use models, importing it ensures that all model classes are registered with SQLAlchemy's metadata, 
# which is necessary for Alembic to detect changes in the database schema. Alemba can only see the old schema without this import, 
# and it won't know what changes have been made to the models, so it won't generate the correct migration scripts.

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config
config.set_main_option("sqlalchemy.url", DATABASE_URL) 

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
