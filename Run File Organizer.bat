@echo off
cd /d "%~dp0"
python "%~dp0file_organizer.py"
if errorlevel 1 (
    echo.
    echo File Organizer could not start. Check the error above.
    pause
)
