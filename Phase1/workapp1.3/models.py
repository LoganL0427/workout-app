from sqlalchemy import Column, String
from database import Base
import uuid
from datetime import date

class Workout(Base):
    __tablename__ = 'workouts'
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    workout_type = Column(String, nullable=False)
    notes = Column(String)
    date = Column(String, default=lambda: str(date.today()))