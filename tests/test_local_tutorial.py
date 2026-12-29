import subprocess
import sys
import unittest
from pathlib import Path


class LocalTutorialTests(unittest.TestCase):
    def run_local(self, *args):
        # Exclude site-packages so an installed AWS SDK cannot mask eager imports.
        return subprocess.run(
            [sys.executable, "-S", "tutorial.py", "--source", "local", *args],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def test_default_scenarios_without_aws_sdk(self):
        output = self.run_local()
        baseline, overloaded = output.split("Scenario: Overloaded stress test")
        self.assertIn("Scenario: Stable baseline", baseline)
        for scenario in (baseline, overloaded):
            for metric in ("rho", "average_wait_minutes", "p95_wait_minutes",
                           "average_queue_length", "worker_utilization", "overflow_risk"):
                self.assertIn(f"\n{metric}=", scenario)
        self.assertIn("overflow_jobs=0\n", baseline)
        self.assertIn("overflow_jobs=9\n", overloaded)

    def test_empty_window_skips_simulation(self):
        output = self.run_local("--batch-date", "2026-05-13", "--window", "23:59")
        self.assertIn("No queued jobs matched", output)
        self.assertNotIn("Simulation results", output)
