# WorkoutApp

A FastAPI backend for multi-user workout tracking. Users can securely create accounts and create, view, update, and delete only their own detailed workouts, exercises, and sets.

## Tech Stack
- Python 
- FastAPI
- PostgreSQL
- SQLAlchemy
- Alembic
- Pydantic
- JWT
- Argon2
- pytest
- psycopg

## Features
- Secure registration and JWT login
- Private, user-owned workout history
- Detailed workouts with exercises and sets
- Add, edit, and delete workouts, exercises, and sets
- PostgreSQL persistence with Alembic migrations
- Automated test coverage

## Roadmap
- Create a complementary, user-friendly frontend with React and JavaScript
- Create more fields for the user to enter various forms of workouts such as cardio or yoga
- Implement a simple AI coach using LangChain, and eventually LangGraph, which can give information based on user's logged data

## Local Setup
- Create and activate a virtual environment
- Install dependencies with `pip install -r requirements.txt`
- Copy .env.example to .env and fill in SECRET_KEY, DATABASE_URL, and TEST_DATABASE_URL
- Start PostgreSQL and create the development/test databases
- Run alembic upgrade head
- Start the API from Phase1/workapp1.9 with the command: `uvicorn workapp1_9:api --reload`

## Testing
```bash
python -m pytest Phase1/workapp1.9/tests -q
```

## API Documentation
After starting the server, interactive Swagger documentation is available at `http://127.0.0.1:8000/docs`.