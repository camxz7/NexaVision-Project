@echo off
cd /d "%~dp0"
where py >nul 2>&1
if %ERRORLEVEL% EQU 0 (py -3 VERIFICAR.py) else (python VERIFICAR.py)
pause
