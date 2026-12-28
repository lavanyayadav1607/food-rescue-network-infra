@echo off
rem 2026-12-28 - Use the extracted folder and avoid PowerShell activation policy issues.
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" laptop.py --accounts
) else (
    where py >nul 2>&1
    if errorlevel 1 (
        python laptop.py --accounts
    ) else (
        py -3 laptop.py --accounts
    )
)
if errorlevel 1 echo Check START-HERE.pdf for setup and troubleshooting.
pause
