@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "PY_CMD=python"
if exist "C:\Program Files\Python312\python.exe" (
    set "PY_CMD=C:\Program Files\Python312\python.exe"
)
"%PY_CMD%" main.py
if errorlevel 1 pause
