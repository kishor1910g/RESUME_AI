@echo off
cd /d "%~dp0"
echo RESUME_AI is starting. Keep this window open. Press Ctrl+C to stop.
start "" /b cmd /c "timeout /t 8 >nul & start http://127.0.0.1:5000"
venv\Scripts\python.exe -m waitress --threads=8 --listen=127.0.0.1:5000 --call app:create_app
pause
