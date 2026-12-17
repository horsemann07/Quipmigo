@echo off
setlocal
cd /d "%~dp0.."
where py >nul 2>nul || (echo Install Python 3.12 from python.org first. & exit /b 1)
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv || exit /b 1
".venv\Scripts\python.exe" -m pip install -r requirements-build.txt || exit /b 1
".venv\Scripts\python.exe" -m pip check || exit /b 1
".venv\Scripts\python.exe" main.py --check
exit /b %errorlevel%
