from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Literal

class WorkoutUpdate(BaseModel):
    workout_type: str | None = Field(None, description="Optional field to update type of workout (e.g. Push, Pull, Legs, Jog, Sprints)")
    notes: str | None = Field(None, description="Optional field for additional notes related to current workout")
    date: str | None = Field(None, description="Date the workout was completed in ISO format (YYYY-MM-DD)")

class UserCreate(BaseModel):
    username: str = Field(..., description="Unique username for a user")
    email: str = Field(..., description="Unique email for a user")
    password: str = Field(..., description="Password for the user")

class UserResponse(BaseModel):
    id: str = Field(..., description="Unique UUID assigned to the user")
    username: str = Field(..., description="Unique username created by the user")
    email: str = Field(..., description="Unique email created by the user")

    model_config = ConfigDict(from_attributes=True)

class UserProfileResponse(BaseModel):
    username: str = Field(..., description="Username of current user")
    email: str = Field(..., description="Email address of current user")
    unit_system: Literal['imperial', 'metric']
    model_config = ConfigDict(from_attributes=True)

class UserEmailUpdate(BaseModel):
    email: str = Field(..., description="Updated email address of current user")

class UserPasswordUpdate(BaseModel):
    current_password: str = Field(..., description="Current password of the user")
    new_password: str = Field(..., description="New password of the user")

class UserUnitSystemUpdate(BaseModel):
    unit_system: Literal['imperial', 'metric']

class UserLogin(BaseModel):
    username: str = Field(..., description="Unique username created by the user")
    password: str = Field(..., description="Plain-text password provided by the user for authentication")

class LoginResponse(BaseModel):
    access_token: str = Field(..., description="Signed JSON Web Token used to authenticate future requests")
    token_type: str = Field(..., description="Authentication scheme used to send the token in requests")

class ExerciseSetCreate(BaseModel):
    set_number: int = Field(..., ge=1, description="The set number for the exercise")
    reps: int = Field(..., ge=1, description="The number of repetitions for the exercise")
    weight: float | None = Field(None, ge=0, description="The weight used for the exercise")
    rpe: float | None = Field(None, ge=1, le=10, description="The Rate of Perceived Exertion for the exercise")

class ExerciseSetResponse(ExerciseSetCreate):
    id: str = Field(..., description="Unique UUID assigned to the exercise set")
    workout_exercise_id: str = Field(..., description="Unique UUID of the associated workout exercise")

    model_config = ConfigDict(from_attributes=True)

class ExerciseSetUpdate(BaseModel):
    set_number: int | None = Field(None, ge=1, description="The set number for the exercise")
    reps: int | None = Field(None, ge=1, description="The number of repetitions for the exercise")
    weight: float | None = Field(None, ge=0, description="The weight used for the exercise")
    rpe: float | None = Field(None, ge=1, le=10, description="The Rate of Perceived Exertion for the exercise")

class WorkoutExerciseCreate(BaseModel):
    exercise_name: str = Field(..., description="Name of the exercise")
    position: int = Field(..., ge=1, description="Position of the exercise in the workout")
    sets: list[ExerciseSetCreate] = Field(..., min_length=1, description="List of sets for the exercise")

class WorkoutExerciseResponse(WorkoutExerciseCreate):
    id: str = Field(..., description="Unique UUID assigned to the workout exercise")
    workout_id: str = Field(..., description="Unique UUID of the associated workout")
    sets: list[ExerciseSetResponse] = Field(..., description="List of sets for the exercise")

    model_config = ConfigDict(from_attributes=True)

class WorkoutExerciseUpdate(BaseModel):
    exercise_name: str | None = Field(None, description="Name of the exercise")
    position: int | None = Field(None, ge=1, description="Position of the exercise in the workout")

class WorkoutCreate(BaseModel):
    workout_type: str = Field(..., description="Type of workout (e.g. Push, Pull, Legs, Jog, Sprints)")
    notes: str | None = Field(None, description="Optional field for additional notes related to current workout")
    date: str | None = Field(None, description="Date the workout was completed in ISO format (YYYY-MM-DD)")
    exercises: list[WorkoutExerciseCreate] = Field(..., min_length=1, description="List of exercises for the workout")
    

class WorkoutResponse(WorkoutCreate):
    id: str = Field(..., description="Unique UUID assigned to the workout")
    date: str = Field(..., description="Date the workout was completed in ISO format (YYYY-MM-DD)")
    exercises: list[WorkoutExerciseResponse] = Field(..., description="List of exercises for the workout")

    model_config = ConfigDict(from_attributes=True)

class BodyMetricCreate(BaseModel):
    date: str | None = Field(None, description="Date the measurement was taken in ISO format (YYYY-MM-DD)")
    height: float | None = Field(None, gt=0, description="Height measured of this specific instance") #gt = greater than
    weight: float | None = Field(None, gt=0, description="Weight measured of this specific instance")
    waist: float | None = Field(None, gt=0, description="Waist size measured of this specific instance")
    chest: float | None = Field(None, gt=0, description="Chest size measured of this specific instance")
    shoulders: float | None = Field(None, gt=0, description="Shoulders size measured of this specific instance")
    hips: float | None = Field(None, gt=0, description="Hips size measured of this specific instance")
    left_arm: float | None = Field(None, gt=0, description="Left arm size measured of this specific instance")
    right_arm: float | None = Field(None, gt=0, description="Right arm size measured of this specific instance")
    left_thigh: float | None = Field(None, gt=0, description="Left thigh size measured of this specific instance")
    right_thigh: float | None = Field(None, gt=0, description="Right thigh size measured of this specific instance")
    left_calf: float | None = Field(None, gt=0, description="Left calf size measured of this specific instance")
    right_calf: float | None = Field(None, gt=0, description="Right calf size measured of this specific instance")
    neck: float | None = Field(None, gt=0, description="Neck size measured of this specific instance")

    @model_validator(mode='after') # Run this validator AFTER Pydantic converted and validated each field
    def at_least_one_metric(self): # Self is the finished BodyMetricCreate pydantic object
        if all(
            value is None for value in (
                self.height,
                self.weight,
                self.waist,
                self.chest,
                self.shoulders,
                self.hips,
                self.left_arm,
                self.right_arm,
                self.left_thigh,
                self.right_thigh,
                self.left_calf,
                self.right_calf,
                self.neck
            )
        ):
            raise ValueError("You cannot leave all fields empty.") # If both are empty, raise an error. This function's goal is to prevent a user from entering nothing since both fields are optional
        return self
    
class BodyMetricResponse(BodyMetricCreate):
    id: str = Field(..., description="Unique UUID assigned to the body metric entry")
    user_id: str = Field(..., description="Unique UUID assigned to the associated user")

    model_config = ConfigDict(from_attributes=True)

class BodyMetricUpdate(BaseModel):
    date: str | None = Field(None, description="Date the measurement was taken in ISO format (YYYY-MM-DD)")
    height: float | None = Field(None, gt=0, description="Height measured of this specific instance") #gt = greater than
    weight: float | None = Field(None, gt=0, description="Weight measured of this specific instance")
    waist: float | None = Field(None, gt=0, description="Waist size measured of this specific instance")
    chest: float | None = Field(None, gt=0, description="Chest size measured of this specific instance")
    shoulders: float | None = Field(None, gt=0, description="Shoulders size measured of this specific instance")
    hips: float | None = Field(None, gt=0, description="Hips size measured of this specific instance")
    left_arm: float | None = Field(None, gt=0, description="Left arm size measured of this specific instance")
    right_arm: float | None = Field(None, gt=0, description="Right arm size measured of this specific instance")
    left_thigh: float | None = Field(None, gt=0, description="Left thigh size measured of this specific instance")
    right_thigh: float | None = Field(None, gt=0, description="Right thigh size measured of this specific instance")
    left_calf: float | None = Field(None, gt=0, description="Left calf size measured of this specific instance")
    right_calf: float | None = Field(None, gt=0, description="Right calf size measured of this specific instance")
    neck: float | None = Field(None, gt=0, description="Neck size measured of this specific instance")