# app/routes/users_router.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.user import User
from app.models.task_model import Task
from app.models.user_role import UserRole
from app.schemas.user_schema import UserUpdate, UserResponse
from app.utils.auth_utils import get_current_user, hash_password


# Router for current user self-service
router = APIRouter(
    prefix="/users",
    tags=["My Account"]
)


#  GET MY PROFILE
@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        roles=[
            {"id": ur.role.id, "name": ur.role.name}
            for ur in current_user.roles
        ]
    )


#  UPDATE MY PROFILE
@router.put("/me", response_model=UserResponse)
def update_my_profile(
    update_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Username update
    if update_data.username is not None:
        if db.query(User).filter(
            User.username == update_data.username,
            User.id != current_user.id
        ).first():
            raise HTTPException(status_code=400, detail="Username already taken")
        current_user.username = update_data.username

    # Email update
    if update_data.email is not None:
        if db.query(User).filter(
            User.email == update_data.email,
            User.id != current_user.id
        ).first():
            raise HTTPException(status_code=400, detail="Email already registered")
        current_user.email = update_data.email

    # Password update
    if update_data.password is not None:
        current_user.password = hash_password(update_data.password)

    db.commit()
    db.refresh(current_user)

    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        email=current_user.email,
        roles=[
            {"id": ur.role.id, "name": ur.role.name}
            for ur in current_user.roles
        ]
    )
