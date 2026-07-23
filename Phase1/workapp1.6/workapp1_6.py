# More testing, swapping from passlib to argon for password hashing, gitignore, env configuration
# Change 1_6 in this file, test_workouts, conftest, AND MIGRATIONS between versions
from fastapi import FastAPI, HTTPException, Depends

from database import engine, Base, get_db
from models import Workout, User, WorkoutExercise, ExerciseSet
from schemas import WorkoutCreate, WorkoutResponse, WorkoutUpdate, UserCreate, UserResponse, UserLogin, LoginResponse

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from fastapi.security import OAuth2PasswordRequestForm
from security import hash_password, verify_password, create_access_token, get_current_user

api = FastAPI()

# Base.metadata.create_all(bind=engine) This line is commented out because we are now using Alembic for database migrations. 
# Alembic will handle the creation and updating of database tables based on the models defined in models.py.

@api.get('/workouts/{workout_id}', response_model=WorkoutResponse)
def view_single_workout(workout_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    workout = db.execute(select(Workout).where(Workout.id == workout_id, 
                                               Workout.user_id == current_user.id)
                                               ).scalar_one_or_none()

    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found.")
    
    return workout

@api.post('/workouts', response_model=WorkoutResponse)
def create_workout(workout: WorkoutCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    new_workout = Workout(
        workout_type=workout.workout_type,
        notes=workout.notes,
        user_id=current_user.id
    )

    for exercise_data in workout.exercises:
        new_exercise = WorkoutExercise(
            exercise_name = exercise_data.exercise_name,
            position = exercise_data.position
        )

        for set_data in exercise_data.sets:
            new_set = ExerciseSet(
                set_number = set_data.set_number,
                reps = set_data.reps,
                weight = set_data.weight,
                rpe = set_data.rpe
            )

            new_exercise.sets.append(new_set)

        new_workout.exercises.append(new_exercise)
    
    db.add(new_workout)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Invalid duplicate set number or positionf")
    db.refresh(new_workout)
    
    return new_workout

@api.get('/workouts', response_model=list[WorkoutResponse])
def view_workouts(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Session is the type hint.
    # Depends(get_db) tells FastAPI to create and inject a database session.
    
    workouts = db.execute(select(Workout).where(Workout.user_id == current_user.id)).scalars().all()
    # Could also do workouts = current_user.workouts, but this is more explicit and shows the query being made.
    # This also returns an empty list automatically if no workouts are logged.

    sorted_workouts = sorted(workouts, key=lambda w: w.date, reverse=True)

    return sorted_workouts


@api.delete('/workouts/{workout_id}', response_model=WorkoutResponse)
def delete_workout(workout_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    workout = db.execute(select(Workout).where(Workout.id == workout_id,
                                               Workout.user_id == current_user.id
                                               )).scalar_one_or_none()

    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found.")
    
    db.delete(workout)
    db.commit()

    return workout

@api.put('/workouts/{workout_id}', response_model=WorkoutResponse)
def edit_workout(workout_id: str, updated_workout: WorkoutUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    workout = db.execute(select(Workout).where(Workout.id == workout_id,
                                               Workout.user_id == current_user.id
                                               )).scalar_one_or_none()
    
    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")

    if updated_workout.workout_type is not None:
        workout.workout_type = updated_workout.workout_type
    if updated_workout.notes is not None:
        workout.notes = updated_workout.notes

    db.commit()
    return workout

@api.post('/users', response_model=UserResponse)
def create_user(user: UserCreate, db: Session = Depends(get_db)):

    if db.execute(select(User).where(User.username == user.username)).scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="Username taken")
    
    if db.execute(select(User).where(User.email == user.email)).scalar_one_or_none() is not None:
        raise HTTPException(status_code=409, detail="Email taken")

    hashed_password = hash_password(user.password)

    new_user = User(
        username = user.username,
        hashed_password = hashed_password,
        email = user.email
    )

    db.add(new_user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback() # rollback means to undo the changes made to the database in the current transaction. 
                      # This is necessary because if an IntegrityError occurs, it means that the database is in an 
                      # inconsistent state and we need to revert back to the previous state before the transaction began.
        raise HTTPException(status_code=409, detail="Username or email already exists")
    
    db.refresh(new_user)

    return new_user

@api.post('/login', response_model=LoginResponse)
def user_login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    found_account = db.execute(select(User).where(User.username == form_data.username)).scalar_one_or_none()

    if found_account is None:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    password_valid = verify_password(form_data.password, found_account.hashed_password)

    if not password_valid:
        raise HTTPException(status_code=401, detail="Invalid username or password")

    if found_account.hashed_password.startswith("$2"):
        found_account.hashed_password = hash_password(form_data.password)
        db.commit() # We altered the values inside the ORM model, so we have to save (commit) them.

    token = create_access_token(found_account.id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }