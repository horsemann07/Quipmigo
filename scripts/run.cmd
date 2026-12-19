@echo off
setlocal
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (echo Run scripts\setup.cmd first. & exit /b 1)
".venv\Scripts\python.exe" -X faulthandler -u main.py %*
set "DEX_RC=%errorlevel%"
echo Quipmigo exit code: %DEX_RC%
exit /b %DEX_RC%
