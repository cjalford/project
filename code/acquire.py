"""Acquire: load a TrainingPeaks workout export from a CSV file.

Usage from another module:

    from acquire import load_workouts
    workouts = load_workouts("cache/workouts.csv")
"""

import pandas as pd

# Columns the rest of the pipeline depends on. If any are missing, the file
# is not the export we expect, so fail early with a clear message.
REQUIRED_COLUMNS = [
    "WorkoutType",
    "WorkoutDay",
    "DistanceInMeters",
    "TimeTotalInHours",
    "HeartRateAverage",
]

def load_workouts(path):
    """Read a workout CSV and check that it has the required columns.

    Accepts a file path or any file-like object (such as an uploaded file
    from Streamlit), because pandas.read_csv accepts both.

    Raises:
        FileNotFoundError: if path does not exist (raised by pandas).
        ValueError: if one or more REQUIRED_COLUMNS are missing.
    """
    df = pd.read_csv(path)
    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise ValueError(
            f"Missing required columns in workout CSV: {', '.join(missing)}"
        )
    return df