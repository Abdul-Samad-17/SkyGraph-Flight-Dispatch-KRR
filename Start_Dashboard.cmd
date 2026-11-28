@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Creating the Python 3.13 environment...
    py -3.13 -m venv .venv
    if errorlevel 1 (
        echo Install Python 3.13 from python.org with the Python launcher enabled, then retry.
        pause
        exit /b 1
    )
)
".venv\Scripts\python.exe" -c "import numpy, rdflib, owlrl" >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        pause
        exit /b 1
    )
)
".venv\Scripts\python.exe" src/dashboard.py --open
if errorlevel 1 pause
