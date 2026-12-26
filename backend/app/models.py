"""DB のテーブル定義。"""

import datetime as dt

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    date: Mapped[dt.date] = mapped_column(index=True)
    start_time: Mapped[dt.time | None]  # 空なら「時間指定なし」
    done: Mapped[bool] = mapped_column(default=False)
