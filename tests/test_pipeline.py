"""Tests for code/pipeline.py and the files it writes."""

import pandas as pd
import os

from pipeline import main, run_pipeline

SAMPLE = "tests/data/sample_workouts.csv"


def test_run_pipeline_writes_both_files(tmp_path):
    clean, weekly, paths = run_pipeline(SAMPLE, tmp_path)
    assert len(clean) == 3
    assert len(weekly) == 2
    assert len(paths) == 2
    for path in paths:
        assert path.endswith(".csv")
        assert os.path.exists(path)


def test_saved_weekly_file_reads_back(tmp_path):
    _, _, (_, weekly_path) = run_pipeline(SAMPLE, tmp_path)
    saved = pd.read_csv(weekly_path)
    assert len(saved) == 2
    assert "total_miles" in saved.columns


def test_main_without_arguments_returns_usage_error(capsys):
    assert main(["pipeline.py"]) == 2
    assert "Usage" in capsys.readouterr().err


def test_main_success_returns_zero(tmp_path, capsys):
    assert main(["pipeline.py", SAMPLE, str(tmp_path)]) == 0
    assert "Wrote" in capsys.readouterr().out


def test_main_missing_input_returns_one(tmp_path, capsys):
    code = main(["pipeline.py", str(tmp_path / "missing.csv"), str(tmp_path)])
    assert code == 1
    assert "Pipeline failed" in capsys.readouterr().err
