// バックエンドの API を呼び出す関数をまとめたファイル

export type Task = {
  id: number;
  title: string;
  date: string; // "2026-01-05"
  start_time: string | null; // "09:30:00"
  done: boolean;
};

export type NewTask = Pick<Task, "title" | "date" | "start_time">;

const API_URL = (
  import.meta.env.VITE_API_URL ?? "http://localhost:8000"
).replace(/\/$/, "");

async function request(path: string, init?: RequestInit): Promise<Response> {
  const res = await fetch(`${API_URL}/api${path}`, {
    ...init,
    headers: init?.body ? { "Content-Type": "application/json" } : undefined,
  });
  if (!res.ok) throw new Error(`API エラー: ${res.status}`);
  return res;
}

export async function fetchTasks(start: string, end: string): Promise<Task[]> {
  return (await request(`/tasks?start=${start}&end=${end}`)).json();
}

export async function createTask(task: NewTask): Promise<void> {
  await request("/tasks", { method: "POST", body: JSON.stringify(task) });
}

export async function setTaskDone(id: number, done: boolean): Promise<void> {
  await request(`/tasks/${id}`, {
    method: "PATCH",
    body: JSON.stringify({ done }),
  });
}

export async function deleteTask(id: number): Promise<void> {
  await request(`/tasks/${id}`, { method: "DELETE" });
}
