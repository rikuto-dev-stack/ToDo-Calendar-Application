"""テストの準備。開発用のデータを壊さないよう、専用の DB を使う。"""

import os

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict

TEST_URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql://planner:planner@localhost:5432/planner_test"
)
db_name = conninfo_to_dict(TEST_URL)["dbname"]
assert db_name.endswith("_test"), "テスト用 DB の名前は _test で終わらせてください"

with psycopg.connect(TEST_URL, dbname="postgres", autocommit=True) as conn:
    if not conn.execute(
        "SELECT 1 FROM pg_database WHERE datname = %s", [db_name]
    ).fetchone():
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name)))

# app を読み込む前に、接続先をテスト用 DB へ差し替える
os.environ["DATABASE_URL"] = TEST_URL
os.environ["CORS_ORIGINS"] = "http://localhost:5173"

from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    with TestClient(app) as test_client:
        yield test_client
