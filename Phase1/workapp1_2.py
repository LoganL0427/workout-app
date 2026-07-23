#SQLite
import sqlite3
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

def connect_db():
    conn = sqlite3.connect('workouts.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    return conn, c

def create_table(c):
    c.execute("""CREATE TABLE IF NOT EXISTS workouts (
              id text primary key,
              workout_type text,
              notes text,
              date text
              )""")

@api.on_event("startup")
def startup():
    conn, c = connect_db()
    create_table(c)
    conn.close()

@api.get('/workouts/{workout_id}', response_model=Workout)
def view_single_workout(workout_id: str):
    conn, c = connect_db()

    c.execute("SELECT * FROM workouts WHERE id=:id", {'id': workout_id})
    workout = c.fetchone()
    
    if workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    conn.close()
    
    return dict(workout)

@api.post('/workouts', response_model=Workout)
def create_workout(workout: WorkoutCreate):

    conn, c = connect_db()

    new_workout = {
        'id': str(uuid.uuid4()),
        'workout_type': workout.workout_type, 
        'date': str(date.today()), 
        'notes': workout.notes
        }

    c.execute("""INSERT INTO workouts (id, workout_type, date, notes) VALUES (:id, :workout_type, :date, :notes)""", 
              {
                  'id': new_workout['id'],
                  'workout_type': new_workout['workout_type'],
                  'notes': new_workout['notes'],
                  'date': new_workout['date']
              })
    
    conn.commit()
    conn.close()

    return new_workout

@api.get('/workouts', response_model=list[Workout])
def view_workouts():
    conn, c = connect_db()

    c.execute("SELECT * FROM workouts")
    workouts = c.fetchall()

    if not workouts:
        raise HTTPException(status_code=404, detail="No workouts logged.")

    sorted_workouts = sorted(workouts, key=lambda w: w['date'], reverse=True)

    conn.close()
    return [dict(w) for w in sorted_workouts]


@api.delete('/workouts/{workout_id}', response_model=Workout)
def delete_workout(workout_id: str):

    conn, c = connect_db()

    c.execute("SELECT * FROM workouts WHERE id=:workout_id", {'workout_id': workout_id})
    existing_workout = c.fetchone()

    if existing_workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")

    c.execute("DELETE FROM workouts WHERE id=:workout_id", {'workout_id': workout_id})
    
    conn.commit()
    conn.close()
    
    return dict(existing_workout)

@api.put('/workouts/{workout_id}', response_model=Workout)
def edit_workout(workout_id: str, updated_workout: WorkoutUpdate):

    conn, c = connect_db()
        
    c.execute("SELECT * FROM workouts WHERE id=:workout_id", {'workout_id': workout_id})
    existing_workout = c.fetchone()

    if existing_workout is None:
        raise HTTPException(status_code=404, detail="Workout not found")
    
    if updated_workout.workout_type is not None:
        c.execute("UPDATE workouts SET workout_type=:workout_type WHERE id=:id", 
                  {
                      'workout_type': updated_workout.workout_type,
                      'id': workout_id
                  })
    if updated_workout.notes is not None:
        c.execute("UPDATE workouts SET notes=:notes WHERE id=:id", 
                  {
                      'notes': updated_workout.notes,
                      'id': workout_id
                  })

    conn.commit()
    c.execute(

    "SELECT * FROM workouts WHERE id=:id",

    {"id": workout_id}

    )

    updated = c.fetchone()

    conn.close()

    return dict(updated)