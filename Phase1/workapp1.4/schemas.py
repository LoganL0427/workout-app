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

class UserCreate(BaseModel):
    username: str = Field(..., description="Unique username for a user")
    email: str = Field(..., description="Unique email for a user")
    password: str = Field(..., description="Password for the user")

class UserResponse(BaseModel):
    id: str = Field(..., description="Unique UUID assigned to the user")
    username: str = Field(..., description="Unique username created by the user")
    email: str = Field(..., description="Unique email created by the user")

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str = Field(..., description="Unique username created by the user")
    password: str = Field(..., description="Plain-text password provided by the user for authentication")

class LoginResponse(BaseModel):
    access_token: str = Field(..., description="Signed JSON Web Token used to authenticate future requests")
    token_type: str = Field(..., description="Authentication scheme used to send the token in requests")