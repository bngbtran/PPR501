from pydantic import BaseModel
from typing import Optional

class StudentBase(BaseModel):
    name: str
    age: int
    major: Optional[str] = None

class StudentCreate(StudentBase):
    pass

class StudentUpdate(StudentBase):
    name: Optional[str] = None
    age: Optional[int] = None
    
class Student(StudentBase):
    id: int

    class Config:
        from_attributes = True
