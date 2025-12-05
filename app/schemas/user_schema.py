from pydantic import BaseModel, EmailStr
from typing import Optional, List

# Role Response Schema
class RoleResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

# User Create Schema
class UserCreate(BaseModel):
    username: str
    email: EmailStr         
    password: str


# Login Schema
class LoginRequest(BaseModel):
    username: str
    password: str

# Response Schema for User
class UserResponse(BaseModel):
    id: int
    username: str
    roles: list[RoleResponse] = []

    class Config:
        from_attributes = True  

# Forget Password Schema
class ForgetPassword(BaseModel):
    email: EmailStr


# Reset Password Schema
class ResetPassword(BaseModel):
    email: EmailStr
    code: str
    NewPassword: str
    
#update user
class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None

    class Config:
        from_attributes = True