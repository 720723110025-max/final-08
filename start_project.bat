@echo off
setlocal
cd /d "%~dp0"
if not exist "backend\.venv\Scripts\python.exe" (
  echo Creating Python virtual environment...
  python -m venv backend\.venv
)
call backend\.venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
start "DeepFake Backend" cmd /k "cd /d "%~dp0" && backend\.venv\Scripts\python.exe -m flask --app backend.app run --host=0.0.0.0 --port=5000"
cd frontend
if not exist "node_modules" npm install
start "DeepFake Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev -- --host 0.0.0.0"
echo Backend: http://localhost:5000
echo Frontend: http://localhost:5173
pause
