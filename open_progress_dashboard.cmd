@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0codigo_fonte\monitoring\open_progress_dashboard.ps1"
if errorlevel 1 pause
