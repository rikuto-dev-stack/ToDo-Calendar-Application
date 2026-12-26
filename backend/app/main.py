"""API の入り口。URL ごとの処理を定義する。"""

import datetime as dt
import os
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import Base, engine, get_session
from .models import Task
from .schemas import TaskCreate, TaskRead, TaskUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    # 起動時にテーブルがなければ作る（既存テーブルの列の変更はしない）
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Weekly Planner API", lifespan=lifespan)

# ブラウザから API を呼んでよい画面の URL（カンマ区切りで複数指定できる）
origins = os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip().rstrip("/") for origin in origins],
    allow_methods=["*"],
    allow_headers=["*"],
)

SessionDep = Annotated[Session, Depends(get_session)]


def find_task(task_id: int, session: Session) -> Task:
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="予定が見つかりません")
    return task


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/tasks", response_model=list[TaskRead])
def list_tasks(start: dt.date, end: dt.date, session: SessionDep):
    """start から end まで（両端を含む）の予定を、日付・時刻順に返す。"""
    return session.scalars(
        select(Task)
        .where(Task.date.between(start, end))
        .order_by(Task.date, Task.start_time.nulls_first(), Task.id)
    ).all()


@app.post("/api/tasks", response_model=TaskRead, status_code=201)
def create_task(body: TaskCreate, session: SessionDep):
    task = Task(**body.model_dump())
    session.add(task)
    session.commit()
    return task


@app.patch("/api/tasks/{task_id}", response_model=TaskRead)
def update_task(task_id: int, body: TaskUpdate, session: SessionDep):
    task = find_task(task_id, session)
    task.done = body.done
    session.commit()
    return task


@app.delete("/api/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, session: SessionDep) -> None:
    session.delete(find_task(task_id, session))
    session.commit()
