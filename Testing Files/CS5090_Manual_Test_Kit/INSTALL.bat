@echo off
cd /d "%~dp0"
py -3.10 -m pip install -r requirements.txt
if errorlevel 1 (
  echo Installation failed. Check that Python 3.10 is installed.
  pause
  exit /b 1
)
echo Installation complete. Next double-click VALIDATE.bat.
pause
