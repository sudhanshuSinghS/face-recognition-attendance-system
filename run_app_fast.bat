@echo off
setlocal

set "ROOT=%~dp0"
set "PY=%ROOT%.venv\Scripts\python.exe"

if not exist "%PY%" (
    echo Virtual environment not found. Run 'run_app.bat' first to set up.
    pause
    exit /b 1
)

echo Starting Face Recognition Attendance app ...
"%PY%" "%ROOT%main.py"

if %errorlevel% neq 0 (
    echo.
    echo Error running app. Exit code: %errorlevel%
    pause
    exit /b 1
)

endlocal
