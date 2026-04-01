@echo off
REM ============================================================
REM LocalLingo - Stop Script (Windows)
REM ============================================================
REM Stops any running LocalLingo processes
REM ============================================================

echo Stopping LocalLingo...

REM Kill Python processes
taskkill /F /IM python.exe 2>nul
taskkill /F /IM pythonw.exe 2>nul

REM Kill any process on port 8000
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000') do taskkill /F /PID %%a 2>nul

echo LocalLingo stopped
