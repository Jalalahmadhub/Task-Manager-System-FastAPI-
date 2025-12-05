
from pydantic import BaseModel
from typing import Optional


class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None  


# Used by regular users 
class TaskCreate(TaskBase):
    pass


# Used only by admins 
class TaskCreateByAdmin(TaskBase):
    user_id: int  # Required for admin to assign task to anyone


# Response schema 
class TaskResponse(TaskBase):
    id: int
    user_id: int
   

    class Config:
        from_attributes = True  