"""Clean: turn the raw TrainingPeaks export into typed, usable columns.

Usage:

    from acquire import load_workouts
    from clean import clean_workouts
    workouts = clean_workouts(load_workouts("cache/workouts.csv"))
"""

import pandas as pd

METERS_PER_MILE = 1609.34


def clean_workouts(df):
    """Return a cleaned copy of a raw workout DataFrame.

    Steps:
    1. Drop rows and columns that are entirely blank.
    2. Parse WorkoutDay as dates and add week_start (the Monday of that week).
    3. Strip whitespace from the text columns.
    4. Add miles, minutes, and pace_min_per_mile.
    5. Round the display columns to two decimals.

    The input DataFrame is not changed.

    Raises:
        ValueError: if WorkoutDay contains a value that is not a date.
    """
    clean = df.dropna(how="all").dropna(axis=1, how="all").copy()

    clean["WorkoutDay"] = pd.to_datetime(clean["WorkoutDay"], errors="raise")
    clean["week_start"] = clean["WorkoutDay"] - pd.to_timedelta(clean["WorkoutDay"].dt.weekday, unit="D")

    for column in ["Title", "WorkoutType"]:
        if column in clean.columns:
            clean[column] = clean[column].str.strip()

    clean["miles"] = clean["DistanceInMeters"] / METERS_PER_MILE
    clean["minutes"] = clean["TimeTotalInHours"] * 60

    # Pace is undefined for zero distance: dividing by NaN instead of 0 gives NaN.
    clean["pace_min_per_mile"] = clean["minutes"] / clean["miles"].where(clean["miles"] > 0)

    clean["miles"] = clean["miles"].round(2)
    clean["pace_min_per_mile"] = clean["pace_min_per_mile"].round(2)
    return clean