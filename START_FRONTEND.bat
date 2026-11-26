@echo off
REM Start ResearchMate AI Frontend Development Server

echo ========================================
echo Starting ResearchMate AI Frontend
echo ========================================
echo.

REM Check if node_modules exists
if not exist frontend\node_modules (
    echo ✗ Frontend dependencies not found!
    echo Please run SETUP_AND_RUN.bat first
    pause
    exit /b 1
)

REM Start frontend
cd frontend
echo Starting Vite dev server on http://localhost:5173
echo Frontend logs will appear below...
echo Press Ctrl+C to stop the server
echo.
call npm run dev
