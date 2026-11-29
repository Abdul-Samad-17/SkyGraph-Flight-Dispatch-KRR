@echo off
cd /d "%~dp0"
powershell.exe -NoProfile -File "%~dp0Start_Free_LLM.ps1"
if errorlevel 1 (
    echo See FREE_LLM_SETUP.md for direct terminal commands if script execution is restricted.
    pause
)
