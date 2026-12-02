@echo off
setlocal

set "ROOT=%~dp0"
set "PY=%ROOT%.venv\Scripts\python.exe"

if not exist "%PY%" (
    echo Creating virtual environment in .venv ...
    where py >nul 2>nul
    if %errorlevel%==0 (
        py -m venv "%ROOT%.venv" || goto :error
    ) else (
        python -m venv "%ROOT%.venv" || goto :error
    )
)

echo Installing/Updating dependencies ...
"%PY%" -m pip install --upgrade pip || goto :error
"%PY%" -m pip install -r "%ROOT%requirements.txt" || goto :error

echo Starting Face Recognition Attendance app ...
"%PY%" "%ROOT%main.py"

if %errorlevel% neq 0 goto :error

echo.
echo App closed.
goto :end

:error
echo.
echo Failed to run application. Check messages above.
pause
exit /b 1

:end
endlocal
