"""Tests for code/transform.py."""

import pandas as pd
import pytest

from acquire import load_workouts
from clean import clean_workouts
from transform import WEEKLY_COLUMNS, filter_by_type, weekly_summary

SAMPLE = "tests/data/sample_workouts.csv"


@pytest.fixture
def clean_sample():
    return clean_workouts(load_workouts(SAMPLE))


def test_filter_run_keeps_only_runs(clean_sample):
    runs = filter_by_type(clean_sample, "Run")
    assert len(runs) == 2
    assert set(runs["WorkoutType"]) == {"Run"}


def test_filter_none_keeps_everything(clean_sample):
    assert len(filter_by_type(clean_sample, None)) == 3


def test_filter_unknown_type_returns_empty(clean_sample):
    assert filter_by_type(clean_sample, "Swim").empty


def test_weekly_has_one_row_per_week_of_runs(clean_sample):
    weekly = weekly_summary(filter_by_type(clean_sample, "Run"))
    assert list(weekly["week_start"].dt.strftime("%Y-%m-%d")) == ["2026-07-27", "2026-08-17"]


def test_weekly_totals_match_hand_values(clean_sample):
    weekly = weekly_summary(filter_by_type(clean_sample, "Run"))
    assert list(weekly["total_miles"]) == pytest.approx([15.62, 0.61])
    assert list(weekly["workouts"]) == [1, 1]


def test_weekly_miles_add_up_to_run_miles(clean_sample):
    runs = filter_by_type(clean_sample, "Run")
    weekly = weekly_summary(runs)
    assert weekly["total_miles"].sum() == pytest.approx(runs["miles"].sum())


def test_weekly_pace_is_total_minutes_over_total_miles():
    # 1 mile in 6 minutes and 3 miles in 30 minutes: 36 minutes over 4 miles is 9.0.
    # A plain average of the two paces (6 and 10) would be 8.0, so this checks the weighting.
    df = pd.DataFrame(
        {
            "week_start": [pd.Timestamp("2026-08-03")] * 2,
            "miles": [1.0, 3.0],
            "minutes": [6.0, 30.0],
            "HeartRateAverage": [140, 150],
        }
    )
    weekly = weekly_summary(df)
    assert weekly["avg_pace_min_per_mile"].iloc[0] == pytest.approx(9.0)


def test_weekly_heart_rate_matches_hand_values(clean_sample):
    weekly = weekly_summary(filter_by_type(clean_sample, "Run"))
    assert list(weekly["avg_heart_rate"]) == [148, 132]


def test_weekly_heart_rate_is_weighted_by_minutes():
    # 10 minutes at 130 and 50 minutes at 160: (1300 + 8000) / 60 = 155.
    # A plain average of the two would be 145, so this checks the weighting.
    df = pd.DataFrame(
        {
            "week_start": [pd.Timestamp("2026-08-03")] * 2,
            "miles": [1.0, 6.0],
            "minutes": [10.0, 50.0],
            "HeartRateAverage": [130, 160],
        }
    )
    assert weekly_summary(df)["avg_heart_rate"].iloc[0] == pytest.approx(155)


def test_weekly_heart_rate_skips_missing_values():
    df = pd.DataFrame(
        {
            "week_start": [pd.Timestamp("2026-08-03")] * 2 + [pd.Timestamp("2026-08-10")],
            "miles": [1.0, 3.0, 2.0],
            "minutes": [10.0, 30.0, 20.0],
            "HeartRateAverage": [140, None, None],
        }
    )
    weekly = weekly_summary(df)
    assert weekly["avg_heart_rate"].iloc[0] == pytest.approx(140)
    assert pd.isna(weekly["avg_heart_rate"].iloc[1])


def test_weekly_is_sorted_oldest_first(clean_sample):
    weekly = weekly_summary(clean_sample.iloc[::-1])
    assert weekly["week_start"].is_monotonic_increasing


def test_empty_input_returns_empty_with_columns(clean_sample):
    weekly = weekly_summary(clean_sample.iloc[0:0])
    assert weekly.empty
    assert list(weekly.columns) == WEEKLY_COLUMNS