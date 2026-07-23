#SQLAlchemy
from fastapi import FastAPI, HTTPException, Depends
from database import engine, Base, get_db
from models import Workout
from schemas import WorkoutCreate, WorkoutResponse, WorkoutUpdate
from sqlalchemy import select
from sqlalchemy.orm import Session

api = FastAPI()

Base.metadata.create_all(bind=engine)

@api.get('/workouts/{workout_id}', response_model=WorkoutResponse)
def view_single_workout(workout_id: str, db: Session = Depends(get_db)):
    workout = db.execute(select(Workout).where(Workout.id == workout_id)).scalar_one_or_none()

    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found.")
    
    return workout

@api.post('/workouts', response_model=WorkoutResponse)
def create_workout(workout: WorkoutCreate, db: Session = Depends(get_db)):
    new_workout = Workout(
        workout_type=workout.workout_type,
        notes=workout.notes
    )

    db.add(new_workout)
    db.commit()
    db.refresh(new_workout)
    
    return new_workout

@api.get('/workouts', response_model=list[WorkoutResponse])
def view_workouts(db: Session = Depends(get_db)):
    # Session is the type hint.
    # Depends(get_db) tells FastAPI to create and inject a database session.
    
    workouts = db.execute(select(Workout)).scalars().all()

    if not workouts:
        raise HTTPException(status_code=404, detail="No workouts logged.")

    sorted_workouts = sorted(workouts, key=lambda w: w.date, reverse=True)

    return sorted_workouts


@api.delete('/workouts/{workout_id}', response_model=WorkoutResponse)
def delete_workout(workout_id: str, db: Session = Depends(get_db)):
    workout = db.execute(select(Workout).where(Workout.id == workout_id)).scalar_one_or_none()

    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found.")
    
    db.delete(workout)
    db.commit()

    return workout

@api.put('/workouts/{workout_id}', response_model=WorkoutResponse)
def edit_workout(workout_id: str, updated_workout: WorkoutUpdate, db: Session = Depends(get_db)):

    workout = db.execute(select(Workout).where(Workout.id == workout_id)).scalar_one_or_none()
    
    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")

    if updated_workout.workout_type is not None:
        workout.workout_type = updated_workout.workout_type
    if updated_workout.notes is not None:
        workout.notes = updated_workout.notes

    db.commit()
    return workout