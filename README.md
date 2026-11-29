# Focus Blocks

Focus Blocks is a small offline scheduler that places prioritized tasks into available time windows and writes a CSV agenda.

## Usage

Python 3.10 or newer is required. No third-party packages are used.

```bash
python focus_blocks.py examples/tasks.csv examples/windows.csv --output agenda.csv
python focus_blocks.py examples/tasks.csv examples/windows.csv --break-minutes 15
python -m unittest -v
```

Tasks CSV needs `task`, `minutes`, and `priority` columns. Windows CSV needs `start` and `end` columns using 24-hour `HH:MM` time. Larger priority numbers are scheduled first. Tasks stay intact and are placed in the earliest remaining window that can fit them. Each task is followed by a 10-minute buffer by default. Change it with `--break-minutes`.

The output contains start time, end time, task, duration, and priority. Tasks that do not fit any window are listed on standard error, and the program exits with status `1`. CSV is written to standard output unless `--output` is provided.

The scheduler handles one day at a time. Windows must not overlap and cannot cross midnight. It does not move or change calendar events automatically.

## License

MIT
