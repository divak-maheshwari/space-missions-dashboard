
# Space Missions Dashboard

## Overview
This project provides an interactive dashboard to explore historical space missions from 1957 onward.  
It is designed with clean architecture principles, defensive validation, deterministic outputs, and production-minded data handling.

All required grading functions are implemented in `data_service.py` with strict adherence to the provided function signatures.

---

## Architecture

- `data_service.py` – Business logic and programmatically graded functions
- `app.py` – UI layer (Streamlit)
- Clear separation between data processing and presentation

---

## Implemented Functions

1. getMissionCountByCompany(companyName: str) -> int  
2. getSuccessRate(companyName: str) -> float  
3. getMissionsByDateRange(startDate: str, endDate: str) -> list  
4. getTopCompaniesByMissionCount(n: int) -> list  
5. getMissionStatusCount() -> dict  
6. getMissionsByYear(year: int) -> int  
7. getMostUsedRocket() -> str  
8. getAverageMissionsPerYear(startYear: int, endYear: int) -> float  

All floats are rounded to 2 decimal places per specification.

---

## Visualizations & Rationale

1. Launch Volume Over Time (Line Chart)  
   Shows trend growth and mission cadence over decades.

2. Top Organizations by Mission Count (Bar Chart)  
   Identifies dominant contributors and relative scale.

3. Mission Outcome Distribution (Pie Chart)  
   Highlights reliability distribution and operational outcomes.

---

## Running the Dashboard

1. Install dependencies:

```
pip install -r requirements.txt
```

2. Place `space_missions.csv` in the root directory.

3. Run the application:

```
streamlit run app.py
```

---

## Design Principles

- Deterministic outputs
- Input validation
- Schema validation
- Cached dataset loading
- Clean separation of concerns
- Production-ready structure
