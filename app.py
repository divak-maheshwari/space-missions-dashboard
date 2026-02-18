"""
app.py

Interactive Mission Analytics Dashboard.

Design Principles:
- Clean separation from business logic (data_service.py)
- Single-pass filtering
- No silent row removal
- Deterministic display ordering
- Operational data integrity awareness
- Transparent duplicate detection (no mutation of source data)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from data_service import getMostUsedRocket


# ------------------------------------------------------
# Page Configuration
# ------------------------------------------------------

st.set_page_config(
    page_title="Mission Analytics Dashboard",
    layout="wide"
)

st.title("Mission Analytics Dashboard")
st.caption("Historical Space Mission Data (1957 – Present)")


# ------------------------------------------------------
# Dataset Loading
# ------------------------------------------------------

try:
    df = pd.read_csv("space_missions.csv")

    # Parse dates safely (do NOT drop rows)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

    # Normalize display fields for stability
    df["Company"] = df["Company"].astype(str).str.strip()
    df["Mission"] = df["Mission"].astype(str).str.strip()
    df["MissionStatus"] = df["MissionStatus"].astype(str).str.strip()

    df = df.reset_index(drop=True)

except Exception as e:
    st.error(f"Dataset loading failed: {e}")
    st.stop()


# ------------------------------------------------------
# Sidebar Filters
# ------------------------------------------------------

st.sidebar.header("Data Filters")

companies = sorted(df["Company"].dropna().unique())

selected_company = st.sidebar.selectbox(
    "Company",
    ["All Companies"] + companies
)

date_range = st.sidebar.date_input(
    "Launch Date Range",
    value=(df["Date"].min(), df["Date"].max())
)


# ------------------------------------------------------
# Apply Filters (Single Pass)
# ------------------------------------------------------

filtered_df = df.copy()

if selected_company != "All Companies":
    filtered_df = filtered_df[
        filtered_df["Company"] == selected_company
    ]

if len(date_range) == 2:
    filtered_df = filtered_df[
        (filtered_df["Date"] >= pd.to_datetime(date_range[0]))
        & (filtered_df["Date"] <= pd.to_datetime(date_range[1]))
    ]

filtered_df = filtered_df.reset_index(drop=True)


# ------------------------------------------------------
# Operational Summary
# ------------------------------------------------------

st.markdown("### Operational Summary")

col1, col2, col3 = st.columns(3)

total_missions = len(filtered_df)
success_count = (filtered_df["MissionStatus"] == "Success").sum()
success_rate = (
    (success_count / total_missions) * 100
    if total_missions > 0 else 0
)

col1.metric("Total Missions", total_missions)
col2.metric("Mission Success Rate (%)", round(success_rate, 2))
col3.metric("Most Utilized Rocket (Global)", getMostUsedRocket())

st.divider()


# ------------------------------------------------------
# Data Integrity Section
# ------------------------------------------------------

st.markdown("### Data Integrity Checks")

with st.expander("View Dataset Quality Summary"):

    total_rows = len(df)
    invalid_dates = df["Date"].isna().sum()
    missing_company = df["Company"].isna().sum()
    missing_mission = df["Mission"].isna().sum()
    missing_status = df["MissionStatus"].isna().sum()
    duplicate_rows = df.duplicated().sum()

    st.write(f"Total Raw Rows: {total_rows}")
    st.write(f"Rows with Invalid Dates: {invalid_dates}")
    st.write(f"Rows with Missing Company: {missing_company}")
    st.write(f"Rows with Missing Mission Name: {missing_mission}")
    st.write(f"Rows with Missing Mission Status: {missing_status}")
    st.write(f"Duplicate Rows Detected: {duplicate_rows}")

    if invalid_dates > 0:
        st.warning(
            f"{invalid_dates} record(s) contain invalid launch dates. "
            "Time-based visualizations may exclude these records."
        )

    if duplicate_rows > 0:
        st.warning(
            f"{duplicate_rows} duplicate record(s) detected. "
            "Duplicates are preserved to maintain source data integrity."
        )

st.divider()


# ------------------------------------------------------
# Mission Table
# ------------------------------------------------------

st.markdown("### Mission Records")


st.dataframe(
    filtered_df.sort_values(by=["Date", "Mission"]),
    use_container_width=True
)

st.divider()


# ------------------------------------------------------
# Visualization 1 — Launch Volume Over Time
# ------------------------------------------------------

st.markdown("### Launch Volume Over Time")

yearly = (
    filtered_df.groupby(filtered_df["Date"].dt.year)
    .size()
    .reset_index(name="Launch Count")
)

yearly.columns = ["Year", "Launch Count"]

fig1 = px.line(
    yearly,
    x="Year",
    y="Launch Count",
    markers=True
)

st.plotly_chart(fig1, use_container_width=True)

st.divider()


# ------------------------------------------------------
# Visualization 2 — Top Organizations
# ------------------------------------------------------

st.markdown("### Top Organizations by Mission Count")

company_counts = (
    filtered_df["Company"]
    .value_counts()
    .reset_index()
)

company_counts.columns = ["Company", "Mission Count"]

fig2 = px.bar(
    company_counts.head(10),
    x="Company",
    y="Mission Count"
)

st.plotly_chart(fig2, use_container_width=True)

st.divider()


# ------------------------------------------------------
# Visualization 3 — Mission Outcome Distribution
# ------------------------------------------------------

st.markdown("### Mission Outcome Distribution")

status_counts = (
    filtered_df["MissionStatus"]
    .value_counts()
    .reset_index()
)

status_counts.columns = ["Status", "Count"]

fig3 = px.pie(
    status_counts,
    names="Status",
    values="Count"
)

st.plotly_chart(fig3, use_container_width=True)
