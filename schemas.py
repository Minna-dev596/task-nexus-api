from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List

# ===== USER SCHEMAS =====
class UserBase(BaseModel):
    email: EmailStr
    username: str

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    created_at: datetime
    tasks: List["TaskResponse"] = []
    
    class Config:
        from_attributes = True

# ===== TASK SCHEMAS =====
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class TaskCreate(TaskBase):
    owner_id: int  # Required to enforce ownership

class TaskResponse(TaskBase):
    id: int
    created_at: datetime
    owner_id: int
    
    class Config:
        from_attributes = True

# ===== NESTED RESPONSES =====
class UserWithTasks(UserResponse):
    tasks: List[TaskResponse] = []

class TaskWithOwner(TaskResponse):
    owner: UserBase

# Handle forward references
UserResponse.model_rebuild()