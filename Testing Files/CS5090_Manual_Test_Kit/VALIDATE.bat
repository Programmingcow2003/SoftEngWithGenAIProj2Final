@echo off
cd /d "%~dp0"
py -3.10 run_tests.py --validate
pause
