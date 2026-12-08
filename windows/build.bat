@echo off
rem Oracion de la Hora - build a single OracionHora.exe with PyInstaller.
rem Run once first:  pip install -r requirements-windows.txt
rem Output: dist\OracionHora.exe (one file, no console, fonts + images bundled).
setlocal
cd /d "%~dp0"
where pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller no encontrado. Corre primero:
    echo     pip install -r requirements-windows.txt
    if not defined CI pause
    exit /b 1
)
pyinstaller --noconfirm --clean --onefile --windowed --name OracionHora --icon cruz.ico --add-data "..\fonts;fonts" --add-data "..\images;images" ..\oracion-hora.py
if errorlevel 1 (
    echo.
    echo La compilacion fallo. Revisa los mensajes de arriba.
    if not defined CI pause
    exit /b 1
)
echo.
echo Listo: dist\OracionHora.exe
if not defined CI pause
