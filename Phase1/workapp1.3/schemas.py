from pydantic import BaseModel, Field

class WorkoutCreate(BaseModel):
    workout_type: str = Field(..., description="Type of workout (e.g. Push, Pull, Legs, Jog, Sprints)")
    notes: str | None = Field(None, description="Optional field for additional notes related to current workout")

class WorkoutResponse(WorkoutCreate):
    id: str = Field(..., description="Unique UUID assigned to the workout")
    date: str = Field(..., description="Date the workout was completed in ISO format (YYYY-MM-DD)")

    class Config:
        from_attributes = True

class WorkoutUpdate(BaseModel):
    workout_type: str | None = Field(None, description="Optional field to update type of workout (e.g. Push, Pull, Legs, Jog, Sprints)")
    notes: str | None = Field(None, description="Optional field for additional notes related to current workout")