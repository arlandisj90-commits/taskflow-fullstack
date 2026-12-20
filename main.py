import os
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
USE_POSTGRES = DATABASE_URL.startswith(("postgres://", "postgresql://"))
DATABASE = Path(__file__).with_name("tasks.db")


def get_connection():
    if USE_POSTGRES:
        return psycopg.connect(DATABASE_URL, row_factory=dict_row)

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


@asynccontextmanager
async def lifespan(app: FastAPI):
    with get_connection() as connection:
        if USE_POSTGRES:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id BIGSERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    completed BOOLEAN NOT NULL DEFAULT FALSE
                )
            """)
        else:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0
                )
            """)
    yield


app = FastAPI(
    title="Flexi Portfolio Task API",
    description="A REST API for managing tasks.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin for origin in [
            "http://localhost:5173",
            os.getenv("FRONTEND_ORIGIN", "").strip(),
        ]
        if origin
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class TaskUpdate(BaseModel):
    completed: bool


def serialize_task(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "completed": bool(row["completed"]),
    }


@app.get("/")
def home():
    return {"message": "Task API is running"}


@app.get("/tasks")
def get_tasks():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()
    return [serialize_task(row) for row in rows]


@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    title = task.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Title cannot be blank")

    with get_connection() as connection:
        if USE_POSTGRES:
            row = connection.execute(
                "INSERT INTO tasks (title) VALUES (%s) RETURNING *",
                (title,),
            ).fetchone()
        else:
            cursor = connection.execute(
                "INSERT INTO tasks (title) VALUES (?)",
                (title,),
            )
            row = connection.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()

    return serialize_task(row)


@app.patch("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):
    with get_connection() as connection:
        if USE_POSTGRES:
            cursor = connection.execute(
                "UPDATE tasks SET completed = %s WHERE id = %s",
                (task.completed, task_id),
            )
        else:
            cursor = connection.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?",
                (int(task.completed), task_id),
            )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")

        if USE_POSTGRES:
            row = connection.execute(
                "SELECT * FROM tasks WHERE id = %s",
                (task_id,),
            ).fetchone()
        else:
            row = connection.execute(
                "SELECT * FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()

    return serialize_task(row)


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with get_connection() as connection:
        if USE_POSTGRES:
            cursor = connection.execute(
                "DELETE FROM tasks WHERE id = %s",
                (task_id,),
            )
        else:
            cursor = connection.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,),
            )

        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task deleted", "id": task_id}
