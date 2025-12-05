
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.user import User
from app.models.task_model import Task
from app.schemas.pydantic_model import TaskCreate, TaskResponse
from app.utils.auth_utils import get_current_user

router = APIRouter(prefix="/tasks")


# CREATE TASK (only for current user)
@router.post("/", response_model=TaskResponse)
def create_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_task = Task(
        title=task.title,
        description=task.description,
        user_id=current_user.id 
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


# GET MY TASKS ONLY
@router.get("/", response_model=List[TaskResponse])
def get_my_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tasks = db.query(Task).filter(Task.user_id == current_user.id).all()
    return tasks


# UPDATE MY TASK
@router.put("/{task_id}", response_model=TaskResponse)
def update_my_task(
    task_id: int,
    updated_task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found or not yours")

    task.title = updated_task.title
    task.description = updated_task.description
    db.commit()
    db.refresh(task)
    return task


# DELETE MY TASK
@router.delete("/{task_id}")
def delete_my_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = db.query(Task).filter(Task.id == task_id, Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found or not yours")

    db.delete(task)
    db.commit()
    return {"message": "Task deleted successfully"}