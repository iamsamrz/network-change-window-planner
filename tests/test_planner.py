import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from planner import main, plan_window


ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "examples" / "two-site.json"


class PlannerTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(SAMPLE.read_text())

    def test_sample_cli(self):
        result = subprocess.run([sys.executable, str(ROOT / "planner.py"), str(SAMPLE)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["rollback_deadline"], "2026-12-20T03:35:00+00:00")
        self.assertEqual(report["planned_finish"], "2026-12-20T03:45:00+00:00")
        self.assertEqual(report["rollback_slack_seconds"], -600)
        self.assertEqual(report["status"], "insufficient_rollback_time")
        self.assertEqual([(row["id"], row["start"][11:16], row["finish"][11:16])
                          for row in report["timeline"]], [
            ("prechecks", "03:00", "03:05"),
            ("site-a-uplink", "03:05", "03:25"),
            ("site-b-uplink", "03:05", "03:30"),
            ("joint-validation", "03:30", "03:45"),
        ])

    def test_exact_cutoff_and_offset_conversion(self):
        self.plan["window_end"] = "2026-12-20T04:10:00Z"
        self.plan["tasks"].reverse()
        report = plan_window(self.plan)
        self.assertEqual(report["status"], "fits")
        self.assertEqual(report["rollback_slack_seconds"], 0)
        self.plan["window_end"] = "2026-12-20T04:10:01+00:00"
        self.assertEqual(plan_window(self.plan)["rollback_slack_seconds"], 1)

