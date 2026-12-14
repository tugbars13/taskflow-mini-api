"""FastAPI application and HTTP routes."""

import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request, Response, status
from fastapi.responses import JSONResponse

from app import __version__, services
from app.database import get_db, init_db
from app.models import Priority
from app.schemas import TaskCreate, TaskListResponse, TaskRead, TaskUpdate


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="TaskFlow Mini API",
    version=__version__,
    description="A small task management REST API.",
    lifespan=lifespan,
)

DbConnection = Annotated[sqlite3.Connection, Depends(get_db)]


@app.exception_handler(services.TaskNotFoundError)
async def task_not_found_handler(_: Request, exc: services.TaskNotFoundError) -> JSONResponse:
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED, tags=["tasks"])
def create_task(payload: TaskCreate, conn: DbConnection) -> TaskRead:
    task = services.create_task(conn, payload)
    return TaskRead.model_validate(task)


@app.get("/tasks", response_model=TaskListResponse, tags=["tasks"])
def list_tasks(
    conn: DbConnection,
    completed: bool | None = None,
    priority: Priority | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> TaskListResponse:
    tasks, total = services.list_tasks(
        conn, completed=completed, priority=priority, page=page, size=size
    )
    return TaskListResponse(
        items=[TaskRead.model_validate(t) for t in tasks],
        total=total,
        page=page,
        size=size,
    )


@app.get("/tasks/{task_id}", response_model=TaskRead, tags=["tasks"])
def get_task(task_id: int, conn: DbConnection) -> TaskRead:
    return TaskRead.model_validate(services.get_task(conn, task_id))


@app.patch("/tasks/{task_id}", response_model=TaskRead, tags=["tasks"])
def update_task(task_id: int, payload: TaskUpdate, conn: DbConnection) -> TaskRead:
    return TaskRead.model_validate(services.update_task(conn, task_id, payload))


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["tasks"])
def delete_task(task_id: int, conn: DbConnection) -> Response:
    services.delete_task(conn, task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
