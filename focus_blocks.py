"""Place prioritized tasks into available daily time windows."""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import datetime, time, timedelta
from pathlib import Path


def read_tasks(path: Path) -> list[dict[str, str | int]]:
    tasks = []
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or not {"task", "minutes", "priority"}.issubset(reader.fieldnames):
            raise ValueError("task CSV needs task, minutes, and priority columns")
        for row_number, row in enumerate(reader, 2):
            try:
                title = row["task"].strip()
                minutes = int(row["minutes"])
                priority = int(row["priority"])
                if not title or minutes <= 0:
                    raise ValueError
            except (AttributeError, TypeError, ValueError) as exc:
                raise ValueError(f"invalid task on CSV row {row_number}") from exc
            tasks.append({"task": title, "minutes": minutes, "priority": priority})
    return tasks


def read_windows(path: Path) -> list[tuple[time, time]]:
    windows = []
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or not {"start", "end"}.issubset(reader.fieldnames):
            raise ValueError("window CSV needs start and end columns")
        for row_number, row in enumerate(reader, 2):
            try:
                start = datetime.strptime(row["start"], "%H:%M").time()
                end = datetime.strptime(row["end"], "%H:%M").time()
                if start >= end:
                    raise ValueError
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid time window on CSV row {row_number}") from exc
            windows.append((start, end))
    windows.sort()
    for previous, current in zip(windows, windows[1:]):
        if previous[1] > current[0]:
            raise ValueError("time windows cannot overlap")
    return windows


def schedule(tasks: list[dict[str, str | int]], windows: list[tuple[time, time]], break_minutes: int):
    cursors = [datetime.combine(datetime.today(), start) for start, _ in windows]
    ends = [datetime.combine(datetime.today(), end) for _, end in windows]
    planned = []
    unscheduled = []
    for task in sorted(enumerate(tasks), key=lambda item: (-int(item[1]["priority"]), item[0])):
        _, item = task
        duration = timedelta(minutes=int(item["minutes"]))
        for index, cursor in enumerate(cursors):
            finish = cursor + duration
            if finish <= ends[index]:
                planned.append((cursor.time(), finish.time(), item["task"], item["minutes"], item["priority"]))
                cursors[index] = finish + timedelta(minutes=break_minutes)
                break
        else:
            unscheduled.append(item["task"])
    return sorted(planned), unscheduled


def main() -> int:
    parser = argparse.ArgumentParser(description="Schedule prioritized tasks into available time windows.")
    parser.add_argument("tasks", type=Path, help="CSV with task, minutes, priority columns")
    parser.add_argument("windows", type=Path, help="CSV with start and end columns in HH:MM format")
    parser.add_argument("--break-minutes", type=int, default=10, help="buffer after each scheduled task")
    parser.add_argument("--output", type=Path, help="write schedule CSV to this path")
    args = parser.parse_args()
    if args.break_minutes < 0:
        parser.error("break minutes cannot be negative")

    try:
        planned, unscheduled = schedule(read_tasks(args.tasks), read_windows(args.windows), args.break_minutes)
        output = args.output.open("w", newline="", encoding="utf-8") if args.output else sys.stdout
        try:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(("start", "end", "task", "minutes", "priority"))
            writer.writerows((start.strftime("%H:%M"), end.strftime("%H:%M"), title, minutes, priority)
                             for start, end, title, minutes, priority in planned)
        finally:
            if args.output:
                output.close()
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    if unscheduled:
        print("Unscheduled tasks: " + ", ".join(unscheduled), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
