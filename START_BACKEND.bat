@echo off
REM Start ResearchMate AI Backend Server

echo ========================================
echo Starting ResearchMate AI Backend
echo ========================================
echo.

REM Check if virtual environment exists
if not exist backend\.venv (
    echo ✗ Virtual environment not found!
    echo Please run SETUP_AND_RUN.bat first
    pause
    exit /b 1
)

REM Start backend
cd backend
echo Starting FastAPI server on http://localhost:8000
echo Backend logs will appear below...
echo Press Ctrl+C to stop the server
echo.
.venv\Scripts\python.exe main.py
