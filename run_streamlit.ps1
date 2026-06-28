$ErrorActionPreference = "Stop"
$AppDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $AppDir
python -m streamlit run "$AppDir\streamlit_app.py" --server.port 8501 --server.headless true --browser.gatherUsageStats false
