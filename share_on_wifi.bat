@echo off
cd /d "%~dp0"
set "RESUME_AI_SITE_CODE="
set /p "RESUME_AI_SITE_CODE=Choose a code for registering companies from other devices: "
echo.
echo Your address on this network:
ipconfig | findstr /c:"IPv4"
echo On another device open  http://THAT-ADDRESS:5000
echo If Windows Firewall asks, allow Private networks only. Ctrl+C stops.
venv\Scripts\python.exe -m waitress --threads=8 --listen=0.0.0.0:5000 --call app:create_app
pause
