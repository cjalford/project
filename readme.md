# IST356 Project: Training Log Pipeline

A data pipeline for my unning and cycling training log. It reads a TrainingPeaks workout export, cleans it, converts from to miles, minutes, and pace, summarizes the workouts by week, saves the results as CSV files, and shows them in an interactive Streamlit dashboard where the user can filter by activity type and date range.

# How to Install and Run the Pipeline

- Install:
```bash
pip3 install -r requirements.txt
```

This installs pandas, seaborn, matplotlib, Streamlit, and pytest. If you see an "externally-managed-environment" error, run `pip3 install --user -r requirements.txt` instead.

- Run the Pipeline:
```bash
python3 code/pipeline.py cache/workouts.csv cache/processed
```
The first argument is the input CSV. The second is the output folder, which is created if it doesn't exist. The pipeline writes `workouts_clean.csv` and `weekly_summary_runs.csv` to that folder.

- Run the Dashboard:
```bash
streamlit run code/dashboard.py
```

Streamlit opens the dashboard in your browser at `http://localhost:8501`. Upload a workout CSV in the sidebar, or leave it empty to use `cache/workouts.csv` if that file exists. Stop the dashboard with Control+C.

- Run the Tests:
```bash
pytest
```

# Data Sources
- TrainingPeaks CSV Workout export. My own workout history, exported from TrainingPeaks. The pipeline uses these columns: `WorkoutType`, `WorkoutDay`, `DistanceInMeters`, `TimeTotalInHours`, and `HeartRateAverage`. The raw file is not modified and is not committed to this repository.

- Test sample (`tests/data/sample_workouts.csv`). Three rows that were copies from the export: two runs and one bike ride. Used only by the tests.

# AI Statement
I used Claude for this project for:
- creating a to do list to make sure I included all the needed sections of the project.
- explaining errors that came up like having slightly incorrect data names in my code compared to the CSV file.
- helping draft the pytest tests which then I checked myself s they were slightly off in calculations and other small details.
- fixing errors with streamlit such as the CSV file not loading correctly and making sure there wasn't any data that should be added to the weekly table.
- Embedded claude code in vscode with the suggested code when writing the main chunks of code.

I wrote the comments myself so that the automatic AI in vscode could help write sections of code and knew what was needed.
I gave the details that the pipeline needed for visualizations and would check with AI if there was any missing data that should be added. 