"""API が受け取る・返すデータの形。ここに合わない入力は自動で 422 エラーになる。"""

import datetime as dt
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]


class TaskCreate(BaseModel):
    title: Title
    date: dt.date
    start_time: dt.time | None = None


class TaskUpdate(BaseModel):
    done: bool


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    date: dt.date
    start_time: dt.time | None
    done: bool
