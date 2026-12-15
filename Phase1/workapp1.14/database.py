from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# from pathlib import Path | No longer needed with PostgreSQL

import os

from dotenv import load_dotenv

load_dotenv()


# No longer needed with PostgreSQL
# DATABASE_PATH = Path(__file__).with_name('workouts.db') # Takes current file path and replaces the filename with 'workouts.db', creating a Path object for the database file inside current folder.
# DEFAULT_DATABASE_URL = f'sqlite:///{DATABASE_PATH}' # Creates a database URL (aka connection string) for SQLite using the Path object. 
# DATABASE_URL = os.getenv('DATABASE_URL', DEFAULT_DATABASE_URL) 
# Checks for an environment variable named 'DATABASE_URL' provided by the user. If it exists, it uses that value as the database URL. If not, it falls back to the default SQLite URL we just created.

DATABASE_URL = os.getenv('DATABASE_URL')

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL environment variable is not set") 
# We use RuntimeError instead of HTTPException because this is not an HTTP request, but rather a configuration 
# issue that prevents the application from starting.

engine = create_engine(DATABASE_URL, 
                    #    connect_args={'check_same_thread': False} | No longer needed with PostgreSQL
                       echo=True)

Base = declarative_base()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()