@echo off
rem Atidaro "Kuras LT" kompiuterio lange. H - puse ekrano arba visas, R - perkrauti vaizda.
cd /d "%~dp0programa"
if not exist "..\.venv\Scripts\pythonw.exe" goto truksta
if not exist "build\host\fuelsvc.exe" goto truksta
start "" "..\.venv\Scripts\pythonw.exe" tools\preview.py
exit /b 0
:truksta
echo Truksta failu: reikia PySide6 aplinkoje .venv ir komandos "python build.py host" (zr. programa\README.md).
pause
exit /b 1
