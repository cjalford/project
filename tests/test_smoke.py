"""Smoke test: does the pipeline run start to finish from the command line?

It runs code/pipeline.py the same way you would from a terminal.
(The dashboard's smoke test is in test_dashboard.py.)
"""

import subprocess
import sys


def test_pipeline_runs(tmp_path):
    result = subprocess.run(
        [sys.executable, "code/pipeline.py", "tests/data/sample_workouts.csv", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    assert "Wrote" in result.stdout
