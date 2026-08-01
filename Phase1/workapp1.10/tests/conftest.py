from pathlib import Path
import os
import sys
import tempfile

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from dotenv import load_dotenv

APP_DIRECTORY = Path(__file__).resolve().parents[1] # .resolve() gets the absolute path of the file, 
                                                    # and .parents[1] goes up two levels in the directory structure to reach the workapp1.5 folder.
PROJECT_ROOT = APP_DIRECTORY.parents[1] # .parents[1] goes up one more level to reach the workoutapp2 folder, which is the root of the project.

sys.path.insert(0, str(APP_DIRECTORY)) # Inserts the workapp1.5 folder into the system path so that we can import modules from it.

load_dotenv(PROJECT_ROOT / '.env') # Loads environment variables from the .env file located in the project root directory.
TEST_DATABASE_URL = os.getenv('TEST_DATABASE_URL')

if not TEST_DATABASE_URL:
    raise RuntimeError('TEST_DATABASE_URL environment variable not set.')

os.environ['DATABASE_URL'] = TEST_DATABASE_URL
# os.environ is like Python's dictionary for environment variables. This sets the DATABASE_URL variable equal to the test one for pytest, so we don't use actual data when testing.

ALEMBIC_CONFIG = Config(str(PROJECT_ROOT / "alembic.ini")) # Creates an Alembic configuration object using the alembic.ini file located in the project root. 
# Simply, we use this to tell Alembic where to find its configuration file, which contains settings for database migrations.

from database import engine
from workapp1_10 import api
# We import these afterwards because they depend on the DATABASE_URL environment variable being set to the test database path. 
# Otherwise, they would try to connect to the production database instead of the temporary test database.

@pytest.fixture
def client():
    engine.dispose() # Dispose of the existing engine to ensure a clean state for the test database.
    command.downgrade(ALEMBIC_CONFIG, 'base') # We need to downgrade before as well because if we run the tests multiple times, 
                                              # the database will already be at the head state, and we need to reset it to the base state before upgrading it again.
    command.upgrade(ALEMBIC_CONFIG, "head") # Same as running alembic upgrade head in terminal.

    with TestClient(api) as test_client: # We use with statement to ensure that the TestClient is properly closed after the test is done.
        yield test_client # Passes created TestClient instance for the FastAPI application and yields it to the test functions.
        # Yield the prepared test client to the test function. Pytest resumes here
        # after the test finishes, then runs the cleanup code below.
    
    engine.dispose()

    command.downgrade(ALEMBIC_CONFIG, 'base') # Downgrades the database to the base state after the test is done, effectively cleaning up the test database.