@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (python monitor.py) else (py -3 monitor.py)
pause
