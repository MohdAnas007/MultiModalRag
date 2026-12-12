
from sqlalchemy import Column, Integer, String,DateTime, null
from db.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)


class ScheduledTask(Base):
    __tablename__ = "scheduled_tasks"

    id = Column(Integer, primary_key=True, index=True)
    email=Column(String,nullable=False)
    task_name = Column(String, nullable=False)
    task_description=Column(String,nullable=True)
    run_at = Column(DateTime(timezone=True), nullable=False)
    status = Column(String, default="pending")