@echo off
rem Oracion de la Hora - run with the system Python (no console window).
rem Double-click this file. Needs Python 3.12 + PyQt6 (see README-WINDOWS.md).
rem Extra arguments are passed through, e.g. run.bat --tray
cd /d "%~dp0.."
where pythonw.exe >nul 2>&1
if errorlevel 1 (
    echo No se encontro pythonw.exe. Instala Python 3.12 desde python.org
    echo con la casilla "Add python.exe to PATH" marcada, y despues:
    echo     pip install -r windows\requirements-windows.txt
    pause
    exit /b 1
)
start "Oracion de la Hora" /b pythonw.exe oracion-hora.py %*
