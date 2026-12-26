import { useCallback, useEffect, useState } from "react";
import { createTask, deleteTask, fetchTasks, setTaskDone, type Task } from "./api";
import DayColumn from "./DayColumn";
import { addDays, startOfWeek, toDateString } from "./week";

export default function App() {
  const [monday, setMonday] = useState(() => startOfWeek(new Date()));
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const days = Array.from({ length: 7 }, (_, i) => addDays(monday, i));
  const start = toDateString(days[0]);
  const end = toDateString(days[6]);
  const today = toDateString(new Date());

  // 表示する週が変わるたびに、その週の予定を読み込む
  useEffect(() => {
    let active = true; // 読み込み中に別の週へ移動したら、古い結果は捨てる
    setLoading(true);
    setTasks([]);
    setError("");
    fetchTasks(start, end)
      .then((result) => active && setTasks(result))
      .catch(() => active && setError("予定を読み込めませんでした。"))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [start, end]);

  // 追加・完了・削除のあと、最新の予定を読み直す。成功したら true を返す
  const run = useCallback(
    async (action: () => Promise<void>) => {
      setError("");
      try {
        await action();
        setTasks(await fetchTasks(start, end));
        return true;
      } catch {
        setError("保存できませんでした。もう一度試してください。");
        return false;
      }
    },
    [start, end],
  );

  return (
    <main>
      <header>
        <h1>
          {monday.getFullYear()}年{monday.getMonth() + 1}月
        </h1>
        <nav>
          <button onClick={() => setMonday(addDays(monday, -7))}>前の週</button>
          <button onClick={() => setMonday(startOfWeek(new Date()))}>今週</button>
          <button onClick={() => setMonday(addDays(monday, 7))}>次の週</button>
        </nav>
        {loading && <span role="status">読み込み中…</span>}
      </header>
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      <div className="week">
        {days.map((day) => {
          const date = toDateString(day);
          return (
            <DayColumn
              key={date}
              day={day}
              isToday={date === today}
              tasks={tasks.filter((task) => task.date === date)}
              onAdd={(title, start_time) =>
                run(() => createTask({ title, date, start_time }))
              }
              onToggle={(task) => run(() => setTaskDone(task.id, !task.done))}
              onDelete={(task) => run(() => deleteTask(task.id))}
            />
          );
        })}
      </div>
    </main>
  );
}
