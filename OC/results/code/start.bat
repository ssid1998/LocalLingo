@echo off
REM ============================================================
REM LocalLingo - Start Script (Windows)
REM ============================================================
REM Starts the LocalLingo voice pipeline demo
REM ============================================================

cd /d "%~dp0"

REM Stop any existing processes first
call stop.bat

echo.
echo ========================================
echo    LocalLingo - Voice Pipeline Demo
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Virtual environment not found!
    echo Please run setup first:
    echo    python -m venv venv
    echo    venv\Scripts\activate
    echo    pip install -r requirements.txt
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if Ollama is running
tasklist /FI "IMAGENAME eq ollama.exe" 2>nul | find /I "ollama.exe" >nul
if errorlevel 1 (
    echo Starting Ollama service...
    start /B ollama serve
    timeout /t 2 >nul
)

REM Run the voice pipeline demo
echo Starting voice pipeline demo...
echo Press Ctrl+C to stop
echo.
python src\voice_pipeline_demo.py
