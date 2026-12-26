import { useState, type FormEvent } from "react";
import type { Task } from "./api";

type Props = {
  day: Date;
  isToday: boolean;
  tasks: Task[];
  onAdd: (title: string, startTime: string | null) => Promise<boolean>;
  onToggle: (task: Task) => void;
  onDelete: (task: Task) => void;
};

const WEEKDAYS = ["日", "月", "火", "水", "木", "金", "土"];

/** カレンダーの 1 日分の列 */
export default function DayColumn(props: Props) {
  const { day, isToday, tasks, onAdd, onToggle, onDelete } = props;
  const [title, setTitle] = useState("");
  const [time, setTime] = useState("");
  const [saving, setSaving] = useState(false);
  const label = `${day.getMonth() + 1}/${day.getDate()}（${WEEKDAYS[day.getDay()]}）`;

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!title.trim() || saving) return;
    setSaving(true);
    if (await onAdd(title, time || null)) {
      setTitle("");
      setTime("");
    }
    setSaving(false);
  }

  return (
    <section className={isToday ? "day today" : "day"} aria-label={label}>
      <h2>{label}</h2>
      <ul>
        {tasks.map((task) => (
          <li key={task.id} className={task.done ? "done" : ""}>
            <label>
              <input
                type="checkbox"
                checked={task.done}
                onChange={() => onToggle(task)}
              />
              <span>
                {task.start_time && <time>{task.start_time.slice(0, 5)}</time>}
                {task.title}
              </span>
            </label>
            <button aria-label={`${task.title}を削除`} onClick={() => onDelete(task)}>
              ×
            </button>
          </li>
        ))}
      </ul>
      <form onSubmit={handleSubmit}>
        <input
          aria-label={`${label}の予定`}
          placeholder="予定を入力"
          maxLength={100}
          value={title}
          onChange={(event) => setTitle(event.target.value)}
        />
        <input
          type="time"
          aria-label={`${label}の時刻（任意）`}
          value={time}
          onChange={(event) => setTime(event.target.value)}
        />
        <button disabled={!title.trim() || saving}>追加</button>
      </form>
    </section>
  );
}
