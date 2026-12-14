"""Smoke tests for code/dashboard.py using Streamlit's AppTest."""

import os

from streamlit.testing.v1 import AppTest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASHBOARD = os.path.join(REPO_ROOT, "code", "dashboard.py")


def test_dashboard_runs_without_data():
    # The autouse fixture in conftest.py runs tests from the repo root.
    # cache/workouts.csv does not exist there, so the app should show the upload prompt.
    at = AppTest.from_file(DASHBOARD, default_timeout=30)
    at.run()
    assert not at.exception
    assert any("Upload a workout CSV" in info.value for info in at.info)