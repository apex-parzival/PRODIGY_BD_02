from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base # type: ignore
from database import Base
import uuid
from typing import Optional
from pydantic import BaseModel, EmailStr, Field

# SQLAlchemy Models
class UserDB(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    age = Column(Integer)

# Pydantic Models for Request/Response
class UserBase(BaseModel):
    name: str
    email: EmailStr
    age: int = Field(ge=10, le=99, description="Age must be between 10 and 99")

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: str

    class Config:
        from_attributes = True
