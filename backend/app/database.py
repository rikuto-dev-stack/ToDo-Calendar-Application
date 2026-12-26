"""PostgreSQL への接続をまとめたファイル。"""

import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session


def to_sqlalchemy_url(url: str) -> str:
    """Neon などが発行する postgres:// 形式の URL を、SQLAlchemy 用の形式に直す。"""
    for prefix in ("postgresql://", "postgres://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url.removeprefix(prefix)
    return url


# 接続先は環境変数で渡す。パスワードを含むのでコードには書かない。
# pool_pre_ping: DB が休止して切れた接続を、使う前に検知してつなぎ直す。
# prepare_threshold=None: Neon の接続プール（pooler）経由でも動くようにする。
engine = create_engine(
    to_sqlalchemy_url(os.environ["DATABASE_URL"]),
    pool_pre_ping=True,
    connect_args={"prepare_threshold": None},
)


class Base(DeclarativeBase):
    pass


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
