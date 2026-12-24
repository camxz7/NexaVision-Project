@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
 python monitor.py
) else (
 py -3 monitor.py
)
if errorlevel 1 pause
