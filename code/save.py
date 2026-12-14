"""Save: write pipeline output to CSV files for downstream use.

CSV is used because people, spreadsheets, and other tools can open it directly.
"""

import os

CLEAN_FILE = "workouts_clean.csv"
WEEKLY_FILE = "workouts_weekly_summary.csv"

def save_outputs(clean_df, weekly_df, output_dir):
    """Write the cleaned workouts and the weekly run summary to output_dir.

    Creates output_dir if it does not exist. Returns the two paths written.
    Raises OSError if the folder cannot be created or written to.
    """
    os.makedirs(output_dir, exist_ok=True)

    clean_path = os.path.join(output_dir, CLEAN_FILE)
    weekly_path = os.path.join(output_dir, WEEKLY_FILE)

    clean_df.to_csv(clean_path, index=False)
    weekly_df.to_csv(weekly_path, index=False)

    return clean_path, weekly_path