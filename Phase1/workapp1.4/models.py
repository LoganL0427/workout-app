from sqlalchemy import Column, String, ForeignKey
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

class User(Base):
    __tablename__ = 'users'
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4())) 
    email = Column(String, unique=True, nullable=False) 
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    workouts = relationship(
        'Workout',
        back_populates='user',
        cascade='all, delete-orphan' 
    )