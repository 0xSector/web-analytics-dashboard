@echo off
echo Starting Web Analytics Dashboard...
echo.

REM Start backend
echo [1/2] Starting backend (FastAPI on port 8000)...
cd /d "%~dp0backend"
start "Backend" cmd /k "venv\Scripts\python.exe -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload"

REM Wait for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend
echo [2/2] Starting frontend (Vite on port 5173)...
cd /d "%~dp0frontend"
start "Frontend" cmd /k "npm run dev"

echo.
echo Dashboard starting up:
echo   Backend:  http://localhost:8000
echo   API docs: http://localhost:8000/docs
echo   Frontend: http://localhost:5173
echo.
echo Close the terminal windows to stop the servers.
