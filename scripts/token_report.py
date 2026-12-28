"""Tổng hợp token Claude Code của dự án ra report và CSV.

Chạy:  python scripts/token_report.py
Ra:    reports/token-report.md       (report để đọc)
       reports/token-by-session.csv  (mỗi dòng: một phiên x một model)
       reports/token-by-task.csv     (mỗi dòng: một task)

Gắn phiên với task bằng cách đặt mã trong tên phiên: /rename T-01 Thêm endpoint DELETE
Phiên không có mã được tính thành một task riêng.

Cột source:
  cost-state  số tổng kết của Claude Code khi đóng phiên, gồm cả request phụ, có chi phí
  transcript  cộng từ từng tin nhắn (phiên chưa đóng), có thể thiếu request phụ, không có chi phí
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
TASK_ID = re.compile(r"\bT-\d+\b", re.IGNORECASE)

TOKEN_FIELDS = ["input_tokens", "cache_write_tokens", "cache_read_tokens", "output_tokens"]
TRANSCRIPT_KEYS = ["input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"]
COST_STATE_KEYS = ["inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens"]

SESSION_FIELDS = ["task_id", "title", "session_id", "started_at", "ended_at", "model",
                  *TOKEN_FIELDS, "cost_usd", "source"]
TASK_FIELDS = ["task_id", "title", "sessions", "started_at", "ended_at",
               *TOKEN_FIELDS, "cost_usd", "cost_complete"]


def default_logs_dir():
    config_dir = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    return config_dir / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(PROJECT_DIR))


def read_entries(path):
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            try:
                entry = json.loads(line)
            except ValueError:
                continue  # dòng cuối có thể đang ghi dở
            if isinstance(entry, dict):
                yield entry


def local_time(timestamp):
    parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    return parsed.astimezone().strftime("%Y-%m-%d %H:%M:%S")


def read_session(path):
    session_id = path.stem
    titles, timestamps, messages = {}, [], {}
    cost_state = None
    subagent_logs = sorted((path.parent / session_id / "subagents").glob("**/*.jsonl"))

    for log in [path, *subagent_logs]:
        for entry in read_entries(log):
            kind = entry.get("type")
            if entry.get("timestamp") and kind in ("user", "assistant"):
                timestamps.append(entry["timestamp"])
            if kind == "ai-title":
                titles["ai"] = entry.get("aiTitle")
            elif kind == "custom-title":
                titles["custom"] = entry.get("customTitle")
            elif kind == "cost-state":
                cost_state = entry
            elif kind == "assistant":
                message = entry.get("message") or {}
                if message.get("usage"):
                    # Một tin nhắn bị ghi thành nhiều dòng cùng id: chỉ tính một lần.
                    messages[message.get("id")] = (message.get("model"), message["usage"])
                    if log == path:
                        cost_state = None  # có tin nhắn mới hơn, số tổng kết đã cũ

    if not messages:
        return []

    transcript = defaultdict(lambda: [0, 0, 0, 0])
    for model, usage in messages.values():
        for i, key in enumerate(TRANSCRIPT_KEYS):
            transcript[model][i] += usage.get(key) or 0

    title = titles.get("custom") or titles.get("ai") or ""
    match = TASK_ID.search(title)
    common = {
        "task_id": match.group(0).upper() if match else "",
        "title": title,
        "session_id": session_id,
        "started_at": local_time(min(timestamps)) if timestamps else "",
        "ended_at": local_time(max(timestamps)) if timestamps else "",
    }

    model_usage = (cost_state or {}).get("modelUsage") or {}
    summary = {model: [usage.get(key) or 0 for key in COST_STATE_KEYS]
               for model, usage in model_usage.items()}
    # Chỉ tin số tổng kết khi nó bao trọn những gì transcript đã ghi.
    covers_transcript = summary and all(
        model in summary and all(s >= t for s, t in zip(summary[model], counts))
        for model, counts in transcript.items() if any(counts))

    if covers_transcript:
        unknown_cost = cost_state.get("hasUnknownModelCost")
        return [{**common, "model": model, **dict(zip(TOKEN_FIELDS, counts)),
                 "cost_usd": "" if unknown_cost else f"{model_usage[model].get('costUSD') or 0:.6f}",
                 "source": "cost-state"}
                for model, counts in sorted(summary.items())]
    return [{**common, "model": model, **dict(zip(TOKEN_FIELDS, counts)),
             "cost_usd": "", "source": "transcript"}
            for model, counts in sorted(transcript.items()) if any(counts)]


def read_csv(path):
    if not path.exists():
        return []
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def replace_file(path, content):
    """Ghi ra file tạm rồi thay thế, vì nhiều phiên có thể đóng cùng lúc."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    temp.write_bytes(content)
    try:
        for attempt in range(10):
            try:
                os.replace(temp, path)
                return
            except PermissionError:
                if attempt == 9:
                    raise PermissionError(13, "File đang bị khóa", str(path)) from None
                time.sleep(0.1)
    finally:
        temp.unlink(missing_ok=True)


def write_csv(path, fields, rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    # utf-8-sig để Excel hiển thị đúng tiếng Việt
    replace_file(path, buffer.getvalue().encode("utf-8-sig"))


def summarize_by_task(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["task_id"] or row["session_id"]].append(row)

    tasks = []
    for group in groups.values():
        costs = [row["cost_usd"] for row in group]
        tasks.append({
            "task_id": group[0]["task_id"],
            "title": group[0]["title"],
            "sessions": len({row["session_id"] for row in group}),
            "started_at": min(row["started_at"] for row in group),
            "ended_at": max(row["ended_at"] for row in group),
            **{field: sum(int(row[field]) for row in group) for field in TOKEN_FIELDS},
            "cost_usd": f"{sum(float(cost) for cost in costs if cost):.6f}" if any(costs) else "",
            "cost_complete": "yes" if all(costs) else "no",
        })
    return sorted(tasks, key=lambda task: task["started_at"])


def format_int(value):
    return f"{int(value):,}".replace(",", ".")


def usage_table(label, groups):
    """groups: danh sách (tên, các dòng phiên) -> bảng Markdown."""
    lines = [f"| {label} | Phiên | Input mới | Ghi cache | Đọc cache | Output | Chi phí (USD) |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for name, rows in groups:
        costs = [row["cost_usd"] for row in rows]
        cost = f"{sum(float(cost) for cost in costs if cost):.2f}" if any(costs) else "chưa có"
        if any(costs) and not all(costs):
            cost += "*"
        cells = [name.replace("|", "\\|"), str(len({row["session_id"] for row in rows})),
                 *(format_int(sum(int(row[field]) for row in rows)) for field in TOKEN_FIELDS), cost]
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def build_report(rows):
    def cost_of(group):
        return sum(float(row["cost_usd"] or 0) for row in group[1])

    def group_by(key):
        groups = defaultdict(list)
        for row in rows:
            groups[key(row)].append(row)
        return list(groups.items())

    by_task = [(group[0]["title"] or group[0]["session_id"], group)
               for _, group in group_by(lambda row: row["task_id"] or row["session_id"])]
    by_day = sorted(group_by(lambda row: row["started_at"][:10]), reverse=True)
    by_model = group_by(lambda row: row["model"])

    lines = ["# Báo cáo token Claude Code", "",
             f"Cập nhật lúc {datetime.now():%Y-%m-%d %H:%M:%S}", "",
             "## Tổng", "", *usage_table("", [("Tất cả", rows)]), "",
             "## Theo task", "", *usage_table("Task", sorted(by_task, key=cost_of, reverse=True)), "",
             "## Theo ngày bắt đầu phiên", "", *usage_table("Ngày", by_day), "",
             "## Theo model", "", *usage_table("Model", sorted(by_model, key=cost_of, reverse=True)), "",
             "Chi phí do Claude Code ước tính, không phải hóa đơn."]
    if not all(row["cost_usd"] for row in rows):
        lines.append('Dấu * hoặc "chưa có": còn phiên chưa có số tổng kết, thường là phiên đang mở. '
                     "Đóng phiên rồi chạy lại để có đủ.")
    return "\n".join(lines) + "\n"


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Tổng hợp token Claude Code ra report và CSV")
    parser.add_argument("--logs", type=Path, default=default_logs_dir(), help="thư mục log của dự án")
    parser.add_argument("--out", type=Path, default=PROJECT_DIR / "reports", help="thư mục ghi report và CSV")
    args = parser.parse_args()

    if not args.logs.is_dir():
        sys.exit(f"Không tìm thấy thư mục log: {args.logs}")

    session_csv = args.out / "token-by-session.csv"
    task_csv = args.out / "token-by-task.csv"
    report_md = args.out / "token-report.md"

    rows = [row for path in args.logs.glob("*.jsonl") for row in read_session(path)]
    # Claude Code tự xóa log cũ: giữ lại dòng của những phiên không còn log.
    current = {row["session_id"] for row in rows}
    archived = [row for row in read_csv(session_csv) if row["session_id"] not in current]
    rows = sorted(archived + rows, key=lambda row: (row["started_at"], row["session_id"], row["model"]))
    if not rows:
        sys.exit(f"Chưa có dữ liệu token trong {args.logs}")
    tasks = summarize_by_task(rows)

    try:
        write_csv(session_csv, SESSION_FIELDS, rows)
        write_csv(task_csv, TASK_FIELDS, tasks)
        replace_file(report_md, build_report(rows).encode("utf-8"))
    except PermissionError as error:
        sys.exit(f"Không ghi được {error.filename}. Hãy đóng file nếu đang mở trong Excel.")

    print(f"{len({row['session_id'] for row in rows})} phiên, {len(tasks)} task "
          f"({len({row['session_id'] for row in archived})} phiên giữ lại từ CSV cũ)")
    print(report_md)
    print(session_csv)
    print(task_csv)


if __name__ == "__main__":
    main()
