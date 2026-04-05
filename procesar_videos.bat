@echo off
cd /d "%~dp0"

echo Activando entorno virtual...
call venv\Scripts\activate.bat

echo.
echo Procesando videos pendientes...
python manage.py process_videos --once

pause
