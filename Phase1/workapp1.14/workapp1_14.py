# Added user settings
# Change file versions in this file, test_workouts, test_body_metrics, conftest, AND MIGRATIONS between versions
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base, get_db
from models import Workout, User, WorkoutExercise, ExerciseSet, BodyMetric
from schemas import (WorkoutCreate, WorkoutResponse, WorkoutUpdate, UserCreate, UserResponse, UserLogin, LoginResponse, WorkoutExerciseUpdate, WorkoutExerciseResponse,
                     WorkoutExerciseCreate, ExerciseSetCreate, ExerciseSetResponse, ExerciseSetUpdate, BodyMetricCreate, BodyMetricResponse, BodyMetricUpdate, UserProfileResponse,
                     UserEmailUpdate, UserPasswordUpdate, UserUnitSystemUpdate)

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from fastapi.security import OAuth2PasswordRequestForm
from security import hash_password, verify_password, create_access_token, get_current_user

api = FastAPI()

# CORS controls which browser-based frontend origins may read API responses.
# Authentication and ownership checks still decide whether requests may access data.

api.add_middleware(
    CORSMiddleware, # Using CORS as chosen middleware
    allow_origins=["http://localhost:5174",
                   "http://localhost:5173"], # Allows only our frontend to read API responses
    allow_credentials=False, # Tells browser to not send cookies/http authentication because jwt handles this in authorization header
    allow_methods=['*'], # Allows frontend to use every method (GET, POST, PATCH, DELETE, PUT, etc)
    allow_headers=['*'], # Allows every header from approved frontend (authorization, content-type, etc)
)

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
        date=workout.date,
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
    
    workouts = db.execute(select(Workout).where(Workout.user_id == current_user.id).order_by(Workout.date.desc())).scalars().all()
    # Could also do workouts = current_user.workouts, but this is more explicit and shows the query being made.
    # This also returns an empty list automatically if no workouts are logged.

    # sorted_workouts = sorted(workouts, key=lambda w: w.date, reverse=True) 
    # We dont need this anymore because we can sort inside execute since we use Postgres now.

    return workouts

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

@api.patch('/workouts/{workout_id}', response_model=WorkoutResponse)
def edit_workout(workout_id: str, updated_workout: WorkoutUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    workout = db.execute(select(Workout).where(Workout.id == workout_id,
                                               Workout.user_id == current_user.id
                                               )).scalar_one_or_none()
    
    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")

    if updated_workout.workout_type is not None:
        workout.workout_type = updated_workout.workout_type
    if 'notes' in updated_workout.model_fields_set: 
        workout.notes = updated_workout.notes
    if updated_workout.date is not None:
        workout.date = updated_workout.date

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

@api.patch('/workout-exercises/{exercise_id}', response_model=WorkoutExerciseResponse)
def edit_exercise(exercise_id: str, updated_exercise: WorkoutExerciseUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    found_exercise = db.execute(select(WorkoutExercise).join(Workout).where(
        WorkoutExercise.id == exercise_id,
        Workout.user_id == current_user.id
        )).scalar_one_or_none()
    # .join(Workout) is used to join the WorkoutExercise table with the Workout table so that we can access the user_id of the workout that the exercise belongs to.
    if found_exercise is None:
        raise HTTPException(status_code=404, detail="Exercise not found.")
    
    if updated_exercise.exercise_name is not None:
        found_exercise.exercise_name = updated_exercise.exercise_name
    if updated_exercise.position is not None:
        found_exercise.position = updated_exercise.position

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate position not allowed.")
    
    return found_exercise

@api.delete('/workout-exercises/{exercise_id}', response_model=WorkoutExerciseResponse)
def delete_exercise(exercise_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    found_exercise = db.execute(select(WorkoutExercise).join(Workout).where(
        WorkoutExercise.id == exercise_id,
        Workout.user_id == current_user.id
    )).scalar_one_or_none()

    if found_exercise is None:
        raise HTTPException(status_code=404, detail="Exercise not found.")
    
    db.delete(found_exercise)
    db.commit()

    return found_exercise

@api.patch('/exercise-sets/{set_id}', response_model=ExerciseSetResponse)
def edit_set(set_id: str, updated_set: ExerciseSetUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    found_set = db.execute(select(ExerciseSet).join(WorkoutExercise).join(Workout).where(
        ExerciseSet.id == set_id,
        Workout.user_id == current_user.id
    )).scalar_one_or_none()

    if found_set is None:
        raise HTTPException(status_code=404, detail="Set not found.")
    
    if updated_set.set_number is not None:
        found_set.set_number = updated_set.set_number
    if updated_set.reps is not None:
        found_set.reps = updated_set.reps
    if 'rpe' in updated_set.model_fields_set: 
        # model_fields_set is a set of the fields that were provided in the request body. This allows us to distinguish between a field that was 
        # not provided (and should not be updated) and a field that was provided with a value of None (which should be updated to None).
        # aka it determines if the user entered null as a value or left the field empty. If we just check "is not None", the two are indistinguishable
        found_set.rpe = updated_set.rpe
    if 'weight' in updated_set.model_fields_set:
        found_set.weight = updated_set.weight

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate set number not allowed")
    
    return found_set

@api.delete('/exercise-sets/{set_id}', response_model=ExerciseSetResponse)
def delete_set(set_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    found_set = db.execute(select(ExerciseSet).join(WorkoutExercise).join(Workout).where(
        ExerciseSet.id == set_id,
        Workout.user_id == current_user.id
    )).scalar_one_or_none()

    if found_set is None:
        raise HTTPException(status_code=404, detail="Set not found.")
    
    db.delete(found_set)
    db.commit()

    return found_set

@api.post('/workouts/{workout_id}/exercises', response_model=WorkoutExerciseResponse)
def add_exercise_to_workout(workout_id: str, exercise: WorkoutExerciseCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    workout = db.execute(select(Workout).where(
        Workout.id == workout_id,
        Workout.user_id == current_user.id
    )).scalar_one_or_none()

    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    new_exercise = WorkoutExercise( 
        exercise_name = exercise.exercise_name,
        position = exercise.position,
        workout_id = workout.id
    )
    # You have to change exercise into an SQL object because the exercise object is a Pydantic model, not an SQLAlchemy model. 
    # The SQLAlchemy model is what we use to interact with the database. This means we cannot add Pydantic models with db.add() or use .append()
    
    for set_data in exercise.sets:
        new_set = ExerciseSet(
            set_number = set_data.set_number,
            reps = set_data.reps,
            weight = set_data.weight,
            rpe = set_data.rpe
        )
        new_exercise.sets.append(new_set)

    db.add(new_exercise)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate position or set number.")
    
    return new_exercise

@api.post('/workout-exercises/{exercise_id}/sets', response_model=ExerciseSetResponse)
def add_set_to_exercise(exercise_id: str, set_data: ExerciseSetCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    exercise = db.execute(select(WorkoutExercise).join(Workout).where(
        WorkoutExercise.id == exercise_id,
        Workout.user_id == current_user.id
    )).scalar_one_or_none()

    if exercise is None:
        raise HTTPException(status_code=404, detail="Exercise not found.")
    
    new_set = ExerciseSet(
        set_number = set_data.set_number,
        reps = set_data.reps,
        weight = set_data.weight,
        rpe = set_data.rpe,
        workout_exercise_id = exercise.id
    )

    db.add(new_set)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate set number")
    
    return new_set

@api.post('/body-metrics', response_model=BodyMetricResponse)
def add_body_metric(body_metric: BodyMetricCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    new_metric = BodyMetric(
        user_id = current_user.id,
        height = body_metric.height,
        weight = body_metric.weight,
        waist = body_metric.waist,
        chest = body_metric.chest,
        shoulders = body_metric.shoulders,
        hips = body_metric.hips,
        left_arm = body_metric.left_arm,
        right_arm = body_metric.right_arm,
        left_thigh = body_metric.left_thigh,
        right_thigh = body_metric.right_thigh,
        left_calf = body_metric.left_calf,
        right_calf = body_metric.right_calf,
        neck = body_metric.neck,
    )

    if body_metric.date is not None: # If a value was entered, use that date. otherwise, use the default date defined in the model.
        new_metric.date = body_metric.date

    db.add(new_metric)
    db.commit()
    db.refresh(new_metric)

    return new_metric

@api.get('/body-metrics', response_model=list[BodyMetricResponse])
def view_body_metrics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    body_metrics = db.execute(select(BodyMetric).where(BodyMetric.user_id == current_user.id).order_by(BodyMetric.date.desc())).scalars().all()
    
    return body_metrics

@api.get('/body-metrics/{body_metric_id}', response_model=BodyMetricResponse)
def view_single_body_metric(body_metric_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    body_metric = db.execute(select(BodyMetric).where(
        BodyMetric.user_id == current_user.id,
        BodyMetric.id == body_metric_id
    )).scalar_one_or_none()

    if body_metric is None:
        raise HTTPException(status_code=404, detail="Measurement not found")
    
    return body_metric

@api.patch('/body-metrics/{body_metric_id}', response_model=BodyMetricResponse)
def edit_body_metric(body_metric_id: str, updated_body_metric: BodyMetricUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    body_metric = db.execute(select(BodyMetric).where(
        BodyMetric.user_id == current_user.id,
        BodyMetric.id == body_metric_id
    )).scalar_one_or_none()

    if body_metric is None:
        raise HTTPException(status_code=404, detail="Measurement not found")
    
    if updated_body_metric.date is not None:
        body_metric.date = updated_body_metric.date
    if updated_body_metric.weight is not None:
        body_metric.weight = updated_body_metric.weight
    if updated_body_metric.height is not None:
        body_metric.height = updated_body_metric.height
    if updated_body_metric.waist is not None:
        body_metric.waist = updated_body_metric.waist
    if updated_body_metric.chest is not None:
        body_metric.chest = updated_body_metric.chest
    if updated_body_metric.shoulders is not None:
        body_metric.shoulders = updated_body_metric.shoulders
    if updated_body_metric.left_thigh is not None:
        body_metric.left_thigh = updated_body_metric.left_thigh
    if updated_body_metric.right_thigh is not None:
        body_metric.right_thigh = updated_body_metric.right_thigh
    if updated_body_metric.left_arm is not None:
        body_metric.left_arm = updated_body_metric.left_arm
    if updated_body_metric.right_arm is not None:
        body_metric.right_arm = updated_body_metric.right_arm
    if updated_body_metric.left_calf is not None:
        body_metric.left_calf = updated_body_metric.left_calf
    if updated_body_metric.right_calf is not None:
        body_metric.right_calf = updated_body_metric.right_calf
    if updated_body_metric.hips is not None:
        body_metric.hips = updated_body_metric.hips
    if updated_body_metric.neck is not None:
        body_metric.neck = updated_body_metric.neck

    db.commit()
    return body_metric

@api.delete('/body-metrics/{body_metric_id}', response_model=BodyMetricResponse)
def delete_body_metric(body_metric_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    body_metric = db.execute(select(BodyMetric).where(
        BodyMetric.user_id == current_user.id,
        BodyMetric.id == body_metric_id
    )).scalar_one_or_none()

    if body_metric is None:
        raise HTTPException(status_code=404, detail="Measurement not found")
    
    db.delete(body_metric)
    db.commit()
    return body_metric

@api.get('/profile', response_model=UserProfileResponse)
def view_account_settings(current_user: User = Depends(get_current_user)):
    return current_user

@api.patch('/profile/email', response_model=UserProfileResponse)
def update_account_email(updated_email: UserEmailUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):

    if updated_email.email == current_user.email:
        raise HTTPException(status_code=400, detail="New email must be different than old one.")

    duplicate_email = db.execute(select(User).where(
        User.email == updated_email.email
    )).scalar_one_or_none()

    if duplicate_email is not None:
        raise HTTPException(status_code=409, detail="Email address taken.")
    
    current_user.email = updated_email.email
    db.commit()
    return current_user

@api.patch('/profile/password', response_model=UserProfileResponse)
def update_account_password(passwords: UserPasswordUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    
    verified_password = verify_password(passwords.current_password, current_user.hashed_password)

    if not verified_password:
        raise HTTPException(status_code=400, detail="Incorrect password")
    
    new_password_matches_current = verify_password(passwords.new_password, current_user.hashed_password)

    if new_password_matches_current == True:
        raise HTTPException(status_code=400, detail="New password must be different than old one.")
    
    current_user.hashed_password = hash_password(passwords.new_password)
    db.commit()
    return current_user

@api.patch('/profile/unit-system', response_model=UserProfileResponse)
def update_unit_system(updated_unit_system: UserUnitSystemUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    current_user.unit_system = updated_unit_system.unit_system
    db.commit()
    return current_user