from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String

from app.database import Base
from app.utils.time import utc_now


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True, index=True)
    password = Column(String)


class SavedTimetable(Base):
    __tablename__ = "saved_timetables"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    timetable_data = Column(JSON)
    saved_at = Column(DateTime, default=utc_now)
