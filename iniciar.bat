@echo off
cd /d "%~dp0"

echo Activando entorno virtual...
call venv\Scripts\activate.bat

echo.
echo Iniciando servidor Django...
start "Django Server" python manage.py runserver

timeout /t 3 /nobreak >nul

echo Abriendo navegador...
start http://localhost:8000/

echo Servidor iniciado en http://localhost:8000/
