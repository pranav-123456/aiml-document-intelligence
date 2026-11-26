@echo off
REM Run all ResearchMate AI tests

echo ========================================
echo ResearchMate AI - Test Suite
echo ========================================
echo.

REM Check if virtual environment exists
if not exist backend\.venv (
    echo ✗ Virtual environment not found!
    echo Please run SETUP_AND_RUN.bat first
    pause
    exit /b 1
)

cd backend

echo Running all backend tests...
echo.

REM Run all tests with verbose output
.venv\Scripts\python.exe -m pytest -v --tb=short

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo ✓ All tests passed!
    echo ========================================
) else (
    echo.
    echo ========================================
    echo ✗ Some tests failed
    echo ========================================
)
echo.

pause
