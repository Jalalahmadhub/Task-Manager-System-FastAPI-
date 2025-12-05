from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database.db import get_db
from app.models.user import User
from app.models.task_model import Task
from app.models.role import Role
from app.models.user_role import UserRole

from app.schemas.user_schema import UserCreate, UserResponse, RoleResponse
from app.schemas.pydantic_model import TaskCreate, TaskResponse,TaskCreateByAdmin
from app.utils.auth_utils import get_current_user, hash_password


router = APIRouter(prefix="/admin", tags=["Admin"])


def has_permission(perm: str):
    def check(current_user: User = Depends(get_current_user)):
        permissions = {p.name for role in current_user.roles for p in role.role.permissions}
        if perm not in permissions:
            raise HTTPException(status_code=403, detail="Permission denied")
        return current_user
    return check



# USERS
#create
@router.post("/users", response_model=UserResponse)
def create_user(user_data: UserCreate, db: Session = Depends(get_db), _: User = Depends(has_permission("create_user"))):
    if db.query(User).filter((User.email == user_data.email) | (User.username == user_data.username)).first():
        raise HTTPException(400, "User already exists")

    new_user = User(username=user_data.username, email=user_data.email, password=hash_password(user_data.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Assign default role
    role = db.query(Role).filter(Role.name == "user").first()
    if role:
        db.add(UserRole(user_id=new_user.id, role_id=role.id))
        db.commit()
        db.refresh(new_user)

    roles = [RoleResponse(id=r.role.id, name=r.role.name) for r in new_user.roles]

    return UserResponse(
        id=new_user.id,
        username=new_user.username,
        email=new_user.email,
        roles=roles
    )

#all user
@router.get("/users", response_model=List[UserResponse])
def get_all_users(db: Session = Depends(get_db), _: User = Depends(has_permission("view_users"))):
    users = db.query(User).all()
    return [
        UserResponse(
            id=u.id,
            username=u.username,
            email=u.email,
            roles=[RoleResponse(id=r.role.id, name=r.role.name) for r in u.roles]
        )
        for u in users
    ]


@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), _: User = Depends(has_permission("delete_user"))):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")

    db.query(Task).filter(Task.user_id == user_id).delete()
    db.query(UserRole).filter(UserRole.user_id == user_id).delete()
    db.delete(user)
    db.commit()

    return {"message": "User deleted"}


# TASKS
#all tasks
@router.get("/tasks", response_model=List[TaskResponse])
def get_all_tasks(db: Session = Depends(get_db), _: User = Depends(has_permission("view_all_tasks"))):
    return db.query(Task).all()

#create
@router.post("/tasks", response_model=TaskResponse)
def create_task_by_admin(
    task: TaskCreateByAdmin,
    db: Session = Depends(get_db),
       admin: User = Depends(has_permission("create_task"))  
):
    new_task = Task(
        title=task.title,
        description=task.description,
        user_id=task.user_id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


#update
@router.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    task: TaskCreate,
    db: Session = Depends(get_db),
    _: User = Depends(has_permission("update_task"))
):
    t = db.query(Task).filter(Task.id == task_id).first()
    if not t:
        raise HTTPException(404, "Task not found")

    t.title = task.title
    t.description = task.description

    db.commit()
    db.refresh(t)
    return t

#del
@router.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db), _: User = Depends(has_permission("delete_task"))):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(404, "Not found")

    db.delete(task)
    db.commit()
    return {"message": "Task deleted"}
