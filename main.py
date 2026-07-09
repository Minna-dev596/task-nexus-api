from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List

import models
import schemas
from database import engine, get_db

# Create tables (will overwrite if tasks.db is deleted)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Task Manager API", version="1.0.0")

# ===== USER ENDPOINTS =====

@app.post("/users", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    """Create a new user"""
    db_user = models.User(email=user.email, username=user.username)
    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or username already registered"
        )

@app.get("/users", response_model=List[schemas.UserResponse])
def get_all_users(db: Session = Depends(get_db)):
    """Get all users"""
    return db.query(models.User).all()

@app.get("/users/{user_id}", response_model=schemas.UserWithTasks)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """Get a specific user with their tasks"""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.get("/users/{user_id}/tasks", response_model=List[schemas.TaskResponse])
def get_user_tasks(user_id: int, db: Session = Depends(get_db)):
    """Get all tasks belonging to a specific user"""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user.tasks  # SQLAlchemy relationship handles the query

# ===== TASK ENDPOINTS =====

@app.post("/tasks", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    """Create a new task with an owner_id (enforces referential integrity)"""
    # Verify owner exists
    owner = db.query(models.User).filter(models.User.id == task.owner_id).first()
    if not owner:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {task.owner_id} does not exist"
        )
    
    db_task = models.Task(
        title=task.title,
        description=task.description,
        completed=task.completed,
        owner_id=task.owner_id
    )
    
    try:
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Integrity error - invalid owner_id"
        )

@app.get("/tasks", response_model=List[schemas.TaskResponse])
def get_all_tasks(db: Session = Depends(get_db)):
    """Get all tasks (flat list)"""
    return db.query(models.Task).all()

@app.get("/tasks/{task_id}", response_model=schemas.TaskWithOwner)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Get a specific task with its owner"""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.put("/tasks/{task_id}", response_model=schemas.TaskResponse)
def update_task(task_id: int, task_update: schemas.TaskBase, db: Session = Depends(get_db)):
    """Update a task"""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task.title = task_update.title
    task.description = task_update.description
    task.completed = task_update.completed
    
    db.commit()
    db.refresh(task)
    return task

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task"""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(task)
    db.commit()
    return None

# ===== HEALTH CHECK =====
@app.get("/health")
def health_check():
    return {"status": "healthy", "message": "Relational Task Manager running"}