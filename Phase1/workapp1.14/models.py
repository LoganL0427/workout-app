from sqlalchemy import Column, String, ForeignKey, Float, Integer, UniqueConstraint
from sqlalchemy.orm import relationship
from database import Base
import uuid
from datetime import date

class Workout(Base):
    __tablename__ = 'workouts'
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    workout_type = Column(String, nullable=False)
    notes = Column(String)
    date = Column(String, default=lambda: str(date.today()))
    user_id = Column(String, ForeignKey('users.id'), nullable=False) # Why do we need nullable and cascade? Because we want to ensure that every workout is associated with a user, 
                                                                     # and if a user is deleted, their workouts should also be deleted.

    user = relationship(
        'User',
        back_populates='workouts'
    )

    exercises = relationship(
        'WorkoutExercise',
        back_populates='workout', # This points to the attribute in the WorkoutExercise class that refers back to the Workout class rather than the table name. 
                                  # This is important because it allows SQLAlchemy to understand the relationship between the two classes and how they are connected.
        cascade='all, delete-orphan' # You put this in the parent class because, if a workout is deleted, you want all of its associated exercises to be deleted as well.
                                     # However, if an exercise is deleted, you don't want the workout to be deleted, so you don't put this in the child class.
    )

class WorkoutExercise(Base):
    __tablename__ = 'workout_exercises'

    __table_args__ = (
        UniqueConstraint(
            'workout_id',
            'position',
            name='unique_workout_exercise_position' # This constraint ensures that each exercise within a workout has a unique position, 
                                                    # preventing duplicate positions for exercises in the same workout.
        ),
    )

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    workout_id = Column(String, ForeignKey('workouts.id'), nullable=False)
    exercise_name = Column(String, nullable=False)
    position = Column(Integer, nullable=False)

    workout = relationship(
        'Workout',
        back_populates='exercises',
    )

    sets = relationship(
        'ExerciseSet',
        back_populates='workout_exercise',
        cascade='all, delete-orphan'
    )

class ExerciseSet(Base):
    __tablename__ = 'exercise_sets'

    __table_args__ = (
        UniqueConstraint(
            'workout_exercise_id',
            'set_number',
            name='unique_exercise_set_number' # This constraint ensures that each set within a workout exercise has a unique set number, 
                                              # preventing duplicate set numbers for sets in the same workout exercise. Can't have two "first sets" for the same exercise.
        ), # Need the comma after the tuple to indicate that this is a tuple, not just a single value in parentheses.
    )

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    workout_exercise_id = Column(String, ForeignKey('workout_exercises.id'), nullable=False)
    set_number = Column(Integer, nullable=False)
    reps = Column(Integer, nullable=False)
    weight = Column(Float, nullable=True)
    rpe = Column(Float, nullable=True)

    workout_exercise = relationship(
        'WorkoutExercise',
        back_populates='sets',
    )

class User(Base):
    __tablename__ = 'users'
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4())) 
    email = Column(String, unique=True, nullable=False) 
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    unit_system = Column(String, nullable=False, default="imperial")

    workouts = relationship(
        'Workout',
        back_populates='user',
        cascade='all, delete-orphan' 
    )

    body_metrics = relationship(
        'BodyMetric',
        back_populates='user',
        cascade='all, delete-orphan'
    )

class BodyMetric(Base):
    __tablename__ = 'body_metrics'
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    date = Column(String, default=lambda: str(date.today()), nullable=False)
    user_id = Column(String, ForeignKey('users.id'), nullable=False)
    height = Column(Float)
    weight = Column(Float)
    waist = Column(Float)
    chest = Column(Float)
    shoulders = Column(Float)
    hips = Column(Float)
    left_arm = Column(Float)
    right_arm = Column(Float)
    left_thigh = Column(Float)
    right_thigh = Column(Float)
    left_calf = Column(Float)
    right_calf = Column(Float)
    neck = Column(Float)

    user = relationship(
        'User',
        back_populates='body_metrics',
    )