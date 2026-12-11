@echo off
cd /d "%~dp0"
python run_tests.py
if errorlevel 1 echo Testing did not complete successfully. Read the error above.
pause
