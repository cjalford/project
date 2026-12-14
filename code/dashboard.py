"""Dashboard: interactive view of the workout pipeline.

Run from the repository root:

    streamlit run code/dashboard.py

If no file is uploaded, the app reads cache/workouts.csv when it exists.
"""

import io
import os

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import seaborn as sns

from acquire import load_workouts
from clean import clean_workouts
from transform import filter_by_type, weekly_summary

DEFAULT_CSV = os.path.join("cache", "workouts.csv")
TYPE_OPTIONS = ["Run", "Bike", "All"]


def format_pace(min_per_mile):
    """Format a pace such as 6.53 as '6:32 /mi'. Returns '--' when missing."""
    if min_per_mile is None or pd.isna(min_per_mile):
        return "--"
    total_seconds = int(round(min_per_mile * 60))
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes}:{seconds:02d} /mi"


st.set_page_config(page_title="Training Dashboard", layout="wide")
st.title("Training Dashboard")

# --- Input: uploaded file, saved in session state, or the default CSV ---
uploaded = st.sidebar.file_uploader("Upload a TrainingPeaks CSV export", type="csv")
if uploaded is not None:
    st.session_state["uploaded_csv"] = uploaded.getvalue()
    st.session_state["uploaded_name"] = uploaded.name

if "uploaded_csv" in st.session_state:
    source = io.BytesIO(st.session_state["uploaded_csv"])
    label = st.session_state.get("uploaded_name", "Uploaded CSV")
elif os.path.exists(DEFAULT_CSV):
    source = DEFAULT_CSV
    label = DEFAULT_CSV
else:
    st.info ("Upload a workout CSV in the sidebar to get started.")
    st.stop()

try:
    clean = clean_workouts(load_workouts(source))
except (FileNotFoundError, ValueError) as error:
    st.error(f"Could not read {label}: {error}")
    st.stop()

if clean.empty:
    st.info(f"{label} has no workouts.")
    st.stop()

# --- Sidebar filters ---
choice = st.sidebar.selectbox("Activity type", TYPE_OPTIONS, index=0)

first_day = clean["WorkoutDay"].min().date()
last_day = clean["WorkoutDay"].max().date()
picked = st.sidebar.date_input("Date range", [first_day, last_day], min_value=first_day, max_value=last_day)
# date_input returns a one-item tuple while the user is still picking the end date.
if isinstance(picked, tuple) and len(picked) == 2:
    start, end = picked
else:
    start, end = first_day, last_day

# --- Filter and summarize (same functions the pipeline uses) ---
filtered = filter_by_type(clean, None if choice == "All" else choice)
filtered = filtered[(filtered["WorkoutDay"].dt.date >= start) & (filtered["WorkoutDay"].dt.date <= end)]
weekly = weekly_summary(filtered)

# --- Summary cards ---
total_miles = filtered["miles"].sum()
total_minutes = filtered["minutes"].sum()
avg_pace = total_minutes / total_miles if total_miles > 0 else None

col1, col2, col3 = st.columns(3)
col1.metric("Miles", f"{total_miles:,.1f}")
col2.metric("Workout", len(filtered))
col3.metric("Avg Pace", format_pace(avg_pace))
if choice == "Bike":
    st.caption("Pace is shown in minutes per mile for every activity type.")

# --- Weekly mileage chart ---
st.subheader("Weekly Mileage")
if weekly.empty:
    st.info("No workouts in this date range.")
else:
    fig, ax = plt.subplots(figsize=(9, 4))
    sns.barplot(data=weekly, x="week_start", y="total_miles", ax=ax)
    ax.set_xlabel("Week Starting")
    ax.set_ylabel("Miles")
    fig.autofmt_xdate()
    st.pyplot(fig)
    plt.close(fig)

    # --- Weekly table ---
    st.subheader("Weekly Summary")
    table = weekly.copy()
    table["week_start"] = table["week_start"].dt.strftime("%Y-%m-%d")
    table["avg_pace"] = table["avg_pace_min_per_mile"].apply(format_pace)
    table["avg_heart_rate"] = table["avg_heart_rate"].apply(lambda bpm: "--" if pd.isna(bpm) else f"{bpm:.0f} bpm")
    st.dataframe(
        table[["week_start", "total_miles", "workouts", "avg_pace", "avg_heart_rate"]],
        hide_index=True,
        use_container_width=True,
    )