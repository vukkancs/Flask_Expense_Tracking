@echo off
cls

echo Starting Flask backend...
start /min cmd /k ".venv\Scripts\python.exe run.py"

echo Waiting a few seconds for servers to start...
timeout /t 3 >nul

echo Opening React app in Chrome...
start "C:\Program Files\Google\Chrome\Application\chrome.exe" http://localhost:5000
