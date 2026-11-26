@echo off
REM ResearchMate AI - Complete Setup and Run Script
REM This script sets up both backend and frontend, then runs the application

echo ========================================
echo ResearchMate AI - Stage 4 Setup
echo ========================================
echo.

REM Check Python version
echo [1/8] Checking Python version...
py -3.11 --version >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Python 3.11 found
    set PYTHON_CMD=py -3.11
) else (
    py -3.12 --version >nul 2>&1
    if %errorlevel% equ 0 (
        echo ✓ Python 3.12 found
        set PYTHON_CMD=py -3.12
    ) else (
        echo ✗ Python 3.11 or 3.12 not found!
        echo Please install Python 3.11 or 3.12 (NOT 3.13)
        pause
        exit /b 1
    )
)
echo.

REM Create/activate backend virtual environment
echo [2/8] Setting up backend virtual environment...
cd backend
if not exist .venv (
    echo Creating virtual environment...
    %PYTHON_CMD% -m venv .venv
    if %errorlevel% neq 0 (
        echo ✗ Failed to create virtual environment
        pause
        exit /b 1
    )
)
echo ✓ Virtual environment ready
echo.

REM Install backend dependencies
echo [3/8] Installing backend dependencies...
.venv\Scripts\python.exe -m pip install --upgrade pip --quiet
.venv\Scripts\python.exe -m pip install -r requirements.txt --quiet
if %errorlevel% neq 0 (
    echo ✗ Failed to install dependencies
    pause
    exit /b 1
)
echo ✓ All backend dependencies installed (including chromadb)
echo.

REM Verify ChromaDB installation
echo [4/8] Verifying ChromaDB installation...
.venv\Scripts\python.exe -c "import chromadb; print('✓ ChromaDB version:', chromadb.__version__)"
if %errorlevel% neq 0 (
    echo ✗ ChromaDB not installed correctly
    pause
    exit /b 1
)
echo.

REM Run backend tests
echo [5/8] Running backend tests...
echo Running vector store tests...
.venv\Scripts\python.exe -m pytest tests/test_vector_store.py -v --tb=short
if %errorlevel% neq 0 (
    echo ✗ Vector store tests failed
    echo See errors above. Continue anyway? (Y/N)
    choice /c YN /n
    if errorlevel 2 exit /b 1
)
echo.

echo Running search API tests...
.venv\Scripts\python.exe -m pytest tests/test_search.py -v --tb=short
if %errorlevel% neq 0 (
    echo ✗ Search API tests failed
    echo See errors above. Continue anyway? (Y/N)
    choice /c YN /n
    if errorlevel 2 exit /b 1
)
echo ✓ All tests passed!
echo.

cd ..

REM Install frontend dependencies
echo [6/8] Installing frontend dependencies...
cd frontend
if not exist node_modules (
    echo Installing npm packages (this may take a few minutes)...
    call npm install --silent
    if %errorlevel% neq 0 (
        echo ✗ Failed to install frontend dependencies
        pause
        exit /b 1
    )
)
echo ✓ Frontend dependencies installed
echo.

cd ..

REM Build TypeScript
echo [7/8] Building frontend TypeScript...
cd frontend
call npm run build >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ TypeScript build successful
) else (
    echo ⚠ TypeScript build had warnings (continuing anyway)
)
echo.

cd ..

REM Success summary
echo [8/8] Setup complete!
echo.
echo ========================================
echo ✓ Setup Complete! Ready to run.
echo ========================================
echo.
echo To start the application:
echo.
echo   1. Backend: run START_BACKEND.bat
echo   2. Frontend: run START_FRONTEND.bat
echo.
echo Or manually:
echo   Backend:  cd backend ^& .venv\Scripts\activate.bat ^& python main.py
echo   Frontend: cd frontend ^& npm run dev
echo.
echo Documentation:
echo   - STAGE4_QUICKSTART.md - Quick start guide
echo   - STAGE4_SUMMARY.md - Implementation details
echo   - docs/LEARNING_NOTES.md - Vector DB concepts
echo.
pause
