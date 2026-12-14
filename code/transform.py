"""Transform: filter workouts and summarize them by week.

Usage:

    from clean import clean_workouts
    from transform import filter_by_type, weekly_summary
    runs = filter_by_type(clean_workouts(raw), "Run")
    weekly = weekly_summary(runs)
"""

import pandas as pd

WEEKLY_COLUMNS = [
    "week_start",
    "total_miles",
    "workouts",
    "total_minutes",
    "avg_pace_min_per_mile",
    "avg_heart_rate",
]

def filter_by_type(df, workout_type=None):
    """Return the rows whose WorkoutType equals workout_type.

    If workout_type is None, return a copy of every row (used for the
    dashboard's "all activities" option).
    """
    if workout_type is None:
        return df.copy()
    return df[df["WorkoutType"] == workout_type].copy()

def weekly_summary(df):
    """Summarize workouts by week, oldest week first.

    Returns one row per week with:
        week_start, total_miles, workouts, total_minutes, avg_pace_min_per_mile,
        avg_heart_rate

    Pace is total minutes divided by total miles, so a long run affects the
    weekly average more than a short one. A plain mean of per-workout paces
    would not do that.

    Heart rate is weighted by workout minutes for the same reason: an hour at
    150 bpm counts more than ten minutes at 130. Workouts with no heart rate
    are left out of that average, and a week with none is NaN.

    An empty input returns an empty DataFrame with the same columns.
    """
    if df.empty:
        return pd.DataFrame(columns=WEEKLY_COLUMNS)

    weekly = (
        df.groupby("week_start")
        .agg(
            total_miles=("miles", "sum"),
            workouts=("miles", "count"),
            total_minutes=("minutes", "sum"),
        )
        .reset_index()
        .sort_values("week_start")
    )

    # Pace is undefined for a week with zero miles, so it is NaN there.
    weekly["avg_pace_min_per_mile"] = weekly["total_minutes"] / weekly["total_miles"].where(
        weekly["total_miles"] > 0
    )

    # Time-weighted heart rate, using only workouts that recorded one.
    has_hr = df["HeartRateAverage"].notna()
    hr = (
        df[has_hr]
        .assign(hr_minutes=lambda d: d["HeartRateAverage"] * d["minutes"])
        .groupby("week_start")[["hr_minutes", "minutes"]]
        .sum()
    )
    hr_by_week = hr["hr_minutes"] / hr["minutes"].where(hr["minutes"] > 0)
    weekly["avg_heart_rate"] = weekly["week_start"].map(hr_by_week).astype(float)

    rounded = ["total_miles", "total_minutes", "avg_pace_min_per_mile"]
    weekly[rounded] = weekly[rounded].round(2)
    weekly["avg_heart_rate"] = weekly["avg_heart_rate"].round(0)
    return weekly.reset_index(drop=True)