#FastAPI

import json
import os
from datetime import date
import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

api = FastAPI()

class WorkoutCreate(BaseModel):
    workout_type: str = Field(..., description="Type of workout (e.g. Push, Pull, Legs, Jog, Sprints)")
    notes: str | None = Field(None, description="Optional field for additional notes related to current workout")

class Workout(WorkoutCreate):
    id: str = Field(..., description="Unique UUID assigned to the workout")
    date: str = Field(..., description="Date the workout was completed in ISO format (YYYY-MM-DD)")

class WorkoutUpdate(BaseModel):
    workout_type: str | None = Field(None, description="Optional field to update type of workout (e.g. Push, Pull, Legs, Jog, Sprints)")
    notes: str | None = Field(None, description="Optional field for additional notes related to current workout")

def find_workout(workouts: list, workout_id: str):

    for workout in workouts:
        if workout["id"] == workout_id:
            return workout
        
    return None

def load_workouts():
    if not os.path.exists('workouts.json'):
        with open('workouts.json', 'w') as f:
            json.dump([], f)
    
    with open('workouts.json', 'r') as f:
        workouts = json.load(f)

    return workouts

def save_workouts(workouts):
    with open('workouts.json', 'w') as f:
        json.dump(workouts, f, indent=4)

@api.get('/workouts/{workout_id}', response_model=Workout)
def view_single_workout(workout_id: str):
    workouts = load_workouts()

    workout = find_workout(workouts, workout_id)
    
    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    return workout

@api.post('/workouts', response_model=Workout)
def create_workout(workout: WorkoutCreate):
    workouts = load_workouts()
    new_workout = {
        'id': str(uuid.uuid4()),
        'workout_type': workout.workout_type, 
        'date': str(date.today()), 
        'notes': workout.notes
        }

    workouts.append(new_workout)
    save_workouts(workouts)
    return new_workout

@api.get('/workouts', response_model=list[Workout])
def view_workouts():
    workouts=load_workouts()

    if not workouts:
        raise HTTPException(status_code=404, detail="No workouts logged.")

    sorted_workouts = sorted(workouts, key=lambda w: w['date'], reverse=True)

    return sorted_workouts


@api.delete('/workouts/{workout_id}', response_model=Workout)
def delete_workout(workout_id: str):
    workouts = load_workouts()

    if not workouts:
        raise HTTPException(status_code=404, detail="No workouts logged")

    existing_workout = find_workout(workouts, workout_id)

    if existing_workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    workouts.remove(existing_workout)
    save_workouts(workouts)
    return existing_workout

@api.put('/workouts/{workout_id}', response_model=Workout)
def edit_workout(workout_id: str, updated_workout: WorkoutUpdate):

    workouts = load_workouts()

    if not workouts:
        raise HTTPException(status_code=404, detail="No workouts logged")
        
    existing_workout = find_workout(workouts, workout_id)

    if existing_workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    if updated_workout.workout_type is not None:
        existing_workout['workout_type'] = updated_workout.workout_type
    if updated_workout.notes is not None:
        existing_workout['notes'] = updated_workout.notes

    save_workouts(workouts)
    return existing_workout