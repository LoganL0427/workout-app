from pathlib import Path
import os
import sys
import tempfile

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

APP_DIRECTORY = Path(__file__).resolve().parents[1] # .resolve() gets the absolute path of the file, 
                                                    # and .parents[1] goes up two levels in the directory structure to reach the workapp1.5 folder.
PROJECT_ROOT = APP_DIRECTORY.parents[1] # .parents[1] goes up one more level to reach the workoutapp2 folder, which is the root of the project.

sys.path.insert(0, str(APP_DIRECTORY)) # Inserts the workapp1.5 folder into the system path so that we can import modules from it.

file_descriptor, database_filename = tempfile.mkstemp(suffix=".db") # Creates a temporary file with a .db suffix and returns a file descriptor and the filename.
os.close(file_descriptor)  # Close the file descriptor to avoid resource leaks

TEST_DATABASE_PATH = Path(database_filename)
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DATABASE_PATH}" # Sets database url to point to the temporary database file. 

ALEMBIC_CONFIG = Config(str(PROJECT_ROOT / "alembic.ini")) # Creates an Alembic configuration object using the alembic.ini file located in the project root. 
# Simply, we use this to tell Alembic where to find its configuration file, which contains settings for database migrations.

from database import engine
from workapp1_7 import api
# We import these afterwards because they depend on the DATABASE_URL environment variable being set to the test database path. 
# Otherwise, they would try to connect to the production database instead of the temporary test database.

@pytest.fixture
def client():
    engine.dispose() # Dispose of the existing engine to ensure a clean state for the test database.
    # Simply put, that means we are closing any existing connections to the database and clearing any cached state in the engine to ensure that the test database is in a clean state before we run the tests.

    if TEST_DATABASE_PATH.exists():
        TEST_DATABASE_PATH.unlink() # Remove the temporary database file if it exists to ensure a clean state for the test database.
    
    command.upgrade(ALEMBIC_CONFIG, "head") # Same as running alembic upgrade head in terminal.

    with TestClient(api) as test_client: # We use with statement to ensure that the TestClient is properly closed after the test is done.
        yield test_client # Passes created TestClient instance for the FastAPI application and yields it to the test functions.
        # Yield the prepared test client to the test function. Pytest resumes here
        # after the test finishes, then runs the cleanup code below.
    
    engine.dispose()

    if TEST_DATABASE_PATH.exists():
        TEST_DATABASE_PATH.unlink() 

    # Disposing and unlinking at the end again is a safety measure to ensure that the test database is cleaned up even if the test fails or raises an exception, 
    # but not technically necessary since we already did it at the beginning of the fixture.
