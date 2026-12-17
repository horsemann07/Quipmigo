@echo off
setlocal
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (echo Run scripts\setup.cmd first. & exit /b 1)
".venv\Scripts\python.exe" main.py --check || exit /b 1
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --onedir --windowed --name DexMate --icon "%CD%\assets\branding\dexmate.ico" --add-data "%CD%\assets\branding;assets/branding" --add-data "%CD%\assets\desktop_overlay.html;assets" --add-data "%CD%\assets\runtime-integrity.json;assets" --add-data "%CD%\assets\ui;assets/ui" --distpath output/portable --workpath output/build --specpath packaging "%CD%\main.py" || exit /b 1
echo Built output\portable\DexMate\DexMate.exe
exit /b 0
