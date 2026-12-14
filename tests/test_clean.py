"""Tests for code/clean.py.

Synthetic rows use values that are easy to check by hand. The sample-file
test uses the three rows in tests/data/sample_workouts.csv.
"""

import pandas as pd
import pytest

from acquire import load_workouts
from clean import clean_workouts

SAMPLE = "tests/data/sample_workouts.csv"


def make_raw(**overrides):
    """One run: 1 mile in 6 minutes, on Monday 2026-08-03."""
    row = {
        "Title": "Running",
        "WorkoutType": "Run",
        "WorkoutDay": "2026-08-03",
        "DistanceInMeters": 1609.34,
        "TimeTotalInHours": 0.1,
        "HeartRateAverage": 150,
        "CoachComments": None,
    }
    row.update(overrides)
    return pd.DataFrame([row])


def test_miles_and_minutes():
    clean = clean_workouts(make_raw())
    assert clean["miles"].iloc[0] == pytest.approx(1.0)
    assert clean["minutes"].iloc[0] == pytest.approx(6.0)


def test_pace_min_per_mile():
    clean = clean_workouts(make_raw())
    assert clean["pace_min_per_mile"].iloc[0] == pytest.approx(6.0)


def test_zero_distance_has_no_pace():
    clean = clean_workouts(make_raw(DistanceInMeters=0))
    assert pd.isna(clean["pace_min_per_mile"].iloc[0])


def test_blank_rows_are_dropped():
    raw = pd.concat([make_raw(), pd.DataFrame([{}])], ignore_index=True)
    clean = clean_workouts(raw)
    assert len(clean) == 1


def test_text_is_stripped():
    clean = clean_workouts(make_raw(WorkoutType="  Run  "))
    assert clean["WorkoutType"].iloc[0] == "Run"


@pytest.mark.parametrize(
    "day, expected_monday",
    [
        ("2026-08-03", "2026-08-03"),  # Monday is its own week start
        ("2026-08-09", "2026-08-03"),  # Sunday belongs to the week that began Monday
        ("2026-08-02", "2026-07-27"),  # Sunday belongs to the week that began Monday
    ],
)
def test_week_start_is_the_monday(day, expected_monday):
    clean = clean_workouts(make_raw(WorkoutDay=day))
    assert clean["week_start"].iloc[0] == pd.Timestamp(expected_monday)


def test_bad_date_raises_value_error():
    with pytest.raises(ValueError):
        clean_workouts(make_raw(WorkoutDay="not a date"))


def test_input_is_not_modified():
    raw = make_raw()
    before = raw.copy()
    clean_workouts(raw)
    pd.testing.assert_frame_equal(raw, before)


def test_sample_file_values():
    clean = clean_workouts(load_workouts(SAMPLE))
    run = clean[clean["WorkoutType"] == "Run"].iloc[0]
    # 25137.95 m is 15.62 miles; 1.7259 h is about 103.55 minutes; pace is about 6.63
    assert run["miles"] == pytest.approx(15.62)
    assert run["pace_min_per_mile"] == pytest.approx(6.63, abs=0.01)
    assert list(clean["week_start"].dt.strftime("%Y-%m-%d")) == [
        "2026-07-27",
        "2026-08-10",
        "2026-08-17",
    ]