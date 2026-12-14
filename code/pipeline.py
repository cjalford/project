"""Pipeline: acquire -> clean -> transform -> save.

Run from the repository root:

    python code/pipeline.py cache/workouts.csv cache/processed
"""

import sys

from acquire import load_workouts
from clean import clean_workouts
from transform import filter_by_type, weekly_summary
from save import save_outputs

def run_pipeline(input_path, output_dir):
    """Run every step and return (clean_df, weekly_df, paths_written)."""
    raw = load_workouts(input_path)
    clean = clean_workouts(raw)
    runs = filter_by_type(clean, "Run")
    weekly = weekly_summary(runs)
    paths = save_outputs(clean, weekly, output_dir)
    return clean, weekly, paths

def main(argv):
    """Command-line entry point. Returns a process exit code."""
    if len(argv) != 3:
        print("Usage: python code/pipeline.py INPUT_CSV OUTPUT_DIR", file=sys.stderr)
        return 2

    try:
        _, _, paths = run_pipeline(argv[1], argv[2])
    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"Pipeline failed: {error}", file=sys.stderr)
        return 1

    for path in paths:
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))