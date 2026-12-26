import pytest


def add(client, title, date, start_time=None):
    res = client.post(
        "/api/tasks", json={"title": title, "date": date, "start_time": start_time}
    )
    assert res.status_code == 201
    return res.json()


def titles(client, start, end):
    res = client.get("/api/tasks", params={"start": start, "end": end})
    assert res.status_code == 200
    return [task["title"] for task in res.json()]


def test_create_returns_saved_task(client):
    task = add(client, "  会議  ", "2026-01-05", "09:30")
    assert task == {
        "id": task["id"],
        "title": "会議",
        "date": "2026-01-05",
        "start_time": "09:30:00",
        "done": False,
    }


def test_list_includes_both_ends_and_excludes_other_weeks(client):
    add(client, "前の週", "2026-01-04")
    add(client, "月曜", "2026-01-05")
    add(client, "日曜", "2026-01-11")
    add(client, "次の週", "2026-01-12")
    assert titles(client, "2026-01-05", "2026-01-11") == ["月曜", "日曜"]


def test_list_is_sorted_by_time_with_untimed_first(client):
    add(client, "午後", "2026-01-05", "15:00")
    add(client, "午前", "2026-01-05", "09:00")
    add(client, "時間なし", "2026-01-05")
    assert titles(client, "2026-01-05", "2026-01-05") == ["時間なし", "午前", "午後"]


def test_toggle_done(client):
    url = f"/api/tasks/{add(client, '掃除', '2026-01-05')['id']}"
    assert client.patch(url, json={"done": True}).json()["done"] is True
    assert client.patch(url, json={"done": False}).json()["done"] is False


def test_delete(client):
    url = f"/api/tasks/{add(client, '掃除', '2026-01-05')['id']}"
    assert client.delete(url).status_code == 204
    assert titles(client, "2026-01-05", "2026-01-05") == []
    assert client.delete(url).status_code == 404


@pytest.mark.parametrize(
    "body",
    [
        {"title": "   ", "date": "2026-01-05"},
        {"title": "あ" * 101, "date": "2026-01-05"},
        {"title": "会議", "date": "2026-02-30"},
        {"title": "会議", "date": "2026-01-05", "start_time": "25:00"},
    ],
)
def test_invalid_input_is_rejected(client, body):
    assert client.post("/api/tasks", json=body).status_code == 422


def test_cors_allows_only_configured_origin(client):
    ok = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
    ng = client.get("/api/health", headers={"Origin": "https://example.com"})
    assert ok.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-origin" not in ng.headers
