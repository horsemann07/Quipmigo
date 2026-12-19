@echo off
setlocal
cd /d "%~dp0.."
set "ISCC="
for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do if not defined ISCC set "ISCC=%%I"
if not defined ISCC if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not defined ISCC (
  echo Install Inno Setup 6.3 or newer from https://jrsoftware.org/isdl.php
  exit /b 1
)
call scripts\build.cmd || exit /b 1
if not exist "output\portable\Quipmigo\Quipmigo.exe" exit /b 1
set "APP_VERSION="
for /f "delims=" %%V in ('.venv\Scripts\python.exe -c "from desktop.core import VERSION; print(VERSION)"') do set "APP_VERSION=%%V"
if not defined APP_VERSION exit /b 1
"%ISCC%" "-dMyAppVersion=%APP_VERSION%" "%CD%\packaging\Quipmigo.iss" || exit /b 1
if not exist "output\installer\Quipmigo-v%APP_VERSION%-Windows-x64-Setup.exe" exit /b 1
echo Built output\installer\Quipmigo-v%APP_VERSION%-Windows-x64-Setup.exe
exit /b 0
