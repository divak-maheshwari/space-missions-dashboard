
import os
from functools import lru_cache
from datetime import datetime
from typing import List, Tuple, Dict
import pandas as pd

DATA_FILE = "space_missions.csv"

REQUIRED_COLUMNS = {
    "Company",
    "Location",
    "Date",
    "Time",
    "Rocket",
    "Mission",
    "RocketStatus",
    "Price",
    "MissionStatus",
}

EXPECTED_STATUSES = [
    "Success",
    "Failure",
    "Partial Failure",
    "Prelaunch Failure",
]

class DataLoadError(Exception):
    pass

@lru_cache(maxsize=1)
def _load_data() -> pd.DataFrame:
    if not os.path.exists(DATA_FILE):
        raise DataLoadError("space_missions.csv not found in project directory.")

    df = pd.read_csv(DATA_FILE)

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise DataLoadError(f"Missing required columns: {missing}")

    df["Company"] = df["Company"].astype(str).str.strip()
    df["Rocket"] = df["Rocket"].astype(str).str.strip()
    df["MissionStatus"] = df["MissionStatus"].astype(str).str.strip()
    df["Mission"] = df["Mission"].astype(str).str.strip()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"])

    return df

def getMissionCountByCompany(companyName: str) -> int:
    if not companyName or not isinstance(companyName, str):
        return 0
    df = _load_data()
    mask = df["Company"].str.lower() == companyName.strip().lower()
    return int(mask.sum())

def getSuccessRate(companyName: str) -> float:
    if not companyName or not isinstance(companyName, str):
        return 0.0
    df = _load_data()
    company_df = df[df["Company"].str.lower() == companyName.strip().lower()]
    total = len(company_df)
    if total == 0:
        return 0.0
    success_count = (company_df["MissionStatus"] == "Success").sum()
    rate = (success_count / total) * 100
    return round(float(rate), 2)

def getMissionsByDateRange(startDate: str, endDate: str) -> List[str]:
    try:
        start = datetime.strptime(startDate, "%Y-%m-%d")
        end = datetime.strptime(endDate, "%Y-%m-%d")
    except Exception:
        return []
    if start > end:
        return []
    df = _load_data()
    filtered = df[(df["Date"] >= start) & (df["Date"] <= end)]
    filtered = filtered.sort_values(by=["Date", "Mission"])
    return filtered["Mission"].dropna().tolist()

def getTopCompaniesByMissionCount(n: int) -> List[Tuple[str, int]]:
    if not isinstance(n, int) or n <= 0:
        return []
    df = _load_data()
    counts = (
        df.groupby("Company", as_index=False)
        .size()
        .rename(columns={"size": "MissionCount"})
    )
    counts = counts.sort_values(
        by=["MissionCount", "Company"],
        ascending=[False, True],
    )
    top_n = counts.head(n)
    return [(row["Company"], int(row["MissionCount"])) for _, row in top_n.iterrows()]

def getMissionStatusCount() -> Dict[str, int]:
    df = _load_data()
    counts = df["MissionStatus"].value_counts().to_dict()
    result = {}
    for status in EXPECTED_STATUSES:
        result[status] = int(counts.get(status, 0))
    return result

def getMissionsByYear(year: int) -> int:
    if not isinstance(year, int):
        return 0
    df = _load_data()
    return int((df["Date"].dt.year == year).sum())

def getMostUsedRocket() -> str:
    df = _load_data()
    if df.empty:
        return ""
    counts = (
        df.groupby("Rocket", as_index=False)
        .size()
        .rename(columns={"size": "Count"})
    )
    counts = counts.sort_values(
        by=["Count", "Rocket"],
        ascending=[False, True],
    )
    return counts.iloc[0]["Rocket"]

def getAverageMissionsPerYear(startYear: int, endYear: int) -> float:
    if not isinstance(startYear, int) or not isinstance(endYear, int):
        return 0.0
    if startYear > endYear:
        return 0.0
    df = _load_data()
    filtered = df[
        (df["Date"].dt.year >= startYear)
        & (df["Date"].dt.year <= endYear)
    ]
    total_years = endYear - startYear + 1
    total_missions = len(filtered)
    if total_years <= 0:
        return 0.0
    average = total_missions / total_years
    return round(float(average), 2)
