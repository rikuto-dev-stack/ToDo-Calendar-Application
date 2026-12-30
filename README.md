# ToDo-Calendar-Application

1週間のカレンダーに予定を書き込むアプリです。

- `frontend/`: 画面（React + TypeScript + Vite）
- `backend/`: API（Python + FastAPI）
- DB: PostgreSQL

開発の進捗は [PROGRESS.md](PROGRESS.md) にまとめています。

## 手元で動かす

Docker を起動してから、このフォルダで次を実行します。

```bash
docker compose up
```

- 画面: http://localhost:5173
- API を試せる画面: http://localhost:8000/docs

止めるときは `Ctrl+C` です。予定のデータは止めても残ります。

## テスト

`docker compose up` で起動したまま、別のターミナルで実行します。

```bash
docker compose exec backend pytest
```

## 環境変数

| 名前 | 使う場所 | 内容 |
|---|---|---|
| `DATABASE_URL` | backend | PostgreSQL の接続 URL（秘密の値） |
| `CORS_ORIGINS` | backend | API を呼んでよい画面の URL |
| `VITE_API_URL` | frontend | API の URL（ビルド時に埋め込まれる） |
