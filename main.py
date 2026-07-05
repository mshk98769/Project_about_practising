from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uvicorn

app = FastAPI(title="Simple To-Do List")


# Модель данных для задачи
class Task(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    completed: bool = False
    created_at: datetime = datetime.now()


# Модель для создания новой задачи
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None


# Модель для обновления задачи
class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


# Хранилище задач в списке
tasks: List[Task] = []
task_counter = 1


@app.get("/")
async def root():
    return {
        "message": "Добро пожаловать в To-Do List API!",
        "endpoints": {
            "GET /tasks": "Получить все задачи",
            "GET /tasks/{id}": "Получить задачу по ID",
            "POST /tasks": "Создать новую задачу",
            "PUT /tasks/{id}": "Обновить задачу",
            "DELETE /tasks/{id}": "Удалить задачу"
        }
    }


@app.get("/tasks", response_model=List[Task])
async def get_tasks(completed: Optional[bool] = None):
    """Получить все задачи с возможностью фильтрации по статусу"""
    if completed is not None:
        return [task for task in tasks if task.completed == completed]
    return tasks


@app.get("/tasks/{task_id}", response_model=Task)
async def get_task(task_id: int):
    """Получить задачу по ID"""
    for task in tasks:
        if task.id == task_id:
            return task
    raise HTTPException(status_code=404, detail="Задача не найдена")


@app.post("/tasks", response_model=Task, status_code=201)
async def create_task(task_data: TaskCreate):
    """Создать новую задачу"""
    global task_counter

    new_task = Task(
        id=task_counter,
        title=task_data.title,
        description=task_data.description,
        created_at=datetime.now()
    )

    tasks.append(new_task)
    task_counter += 1

    return new_task


@app.put("/tasks/{task_id}", response_model=Task)
async def update_task(task_id: int, task_update: TaskUpdate):
    """Обновить существующую задачу"""
    for i, task in enumerate(tasks):
        if task.id == task_id:
            # Создаем обновленную задачу
            updated_task = Task(
                id=task.id,
                title=task_update.title if task_update.title is not None else task.title,
                description=task_update.description if task_update.description is not None else task.description,
                completed=task_update.completed if task_update.completed is not None else task.completed,
                created_at=task.created_at
            )
            tasks[i] = updated_task
            return updated_task

    raise HTTPException(status_code=404, detail="Задача не найдена")


@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int):
    """Удалить задачу"""
    for i, task in enumerate(tasks):
        if task.id == task_id:
            deleted_task = tasks.pop(i)
            return {
                "message": "Задача успешно удалена",
                "task": deleted_task
            }

    raise HTTPException(status_code=404, detail="Задача не найдена")


# Запуск приложения
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)