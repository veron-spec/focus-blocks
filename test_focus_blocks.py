import csv
import tempfile
import unittest
from datetime import time
from pathlib import Path

from focus_blocks import read_tasks, read_windows, schedule


class FocusBlocksTests(unittest.TestCase):
    def test_prioritizes_tasks_and_respects_window_lengths(self):
        tasks = [
            {"task": "Short", "minutes": 20, "priority": 1},
            {"task": "Important", "minutes": 40, "priority": 5},
        ]
        windows = [(time.fromisoformat("09:00"), time.fromisoformat("09:30")),
                   (time.fromisoformat("10:00"), time.fromisoformat("11:00"))]
        planned, unscheduled = schedule(tasks, windows, 0)
        self.assertEqual([item[2] for item in planned], ["Short", "Important"])
        self.assertEqual(unscheduled, [])
        self.assertEqual(planned[0][0].strftime("%H:%M"), "09:00")
        self.assertEqual(planned[1][0].strftime("%H:%M"), "10:00")

    def test_reports_tasks_that_do_not_fit(self):
        task = [{"task": "Long", "minutes": 60, "priority": 1}]
        window = [(time.fromisoformat("09:00"), time.fromisoformat("09:30"))]
        planned, unscheduled = schedule(task, window, 0)
        self.assertEqual(planned, [])
        self.assertEqual(unscheduled, ["Long"])

    def test_reads_csv_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            tasks_path = Path(temp) / "tasks.csv"
            windows_path = Path(temp) / "windows.csv"
            tasks_path.write_text("task,minutes,priority\nWrite,30,2\n", encoding="utf-8")
            windows_path.write_text("start,end\n09:00,12:00\n", encoding="utf-8")
            self.assertEqual(read_tasks(tasks_path)[0]["task"], "Write")
            self.assertEqual(len(read_windows(windows_path)), 1)
if __name__ == "__main__":
    unittest.main()
