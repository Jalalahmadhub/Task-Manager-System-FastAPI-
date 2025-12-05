from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database.db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    reset_code = Column(String, nullable=True)

    # Relationship to UserRole
    roles = relationship("UserRole", back_populates="user", cascade="all, delete-orphan")

    # Link to tasks
    tasks = relationship("Task", back_populates="user")
