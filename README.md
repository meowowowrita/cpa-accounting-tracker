# CPA Accounting Tracker

Streamlit app for planning and tracking CPA 会计 preparation.

## Features

- Weighted progress based on estimated hours, difficulty, and high-frequency topics.
- Task checklist generated from the 2026 CPA 会计 exam outline structure.
- Filters by phase, task type, difficulty, keyword, and unfinished tasks.
- Timeline metrics for recent progress, progress per hour, and difficulty-adjusted study quality.
- Local JSON persistence through `progress_state.json`.
- Import and export progress JSON.

## Run

```powershell
pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Open:

```text
http://localhost:8501
```

On Windows, you can also run:

```powershell
.\run_streamlit.ps1
```

or double-click `启动Streamlit.bat`.

## Source Basis

The chapter structure follows the 2026 CPA professional-stage 会计 exam outline published by CICPA.

Official outline PDF:

<https://www.cicpa.org.cn/xxfb/tzgg/202603/W020260304555799366109.pdf>

High-frequency labels are study-strategy weights, not official score allocations.
