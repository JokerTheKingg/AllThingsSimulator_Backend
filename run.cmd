@echo off
chcp 65001 >nul
rem Локальний запуск бекенду. Порт 4000 — саме його очікує фронт у VITE_API_URL.
rem Бази даних немає: міграцій і сіду теж немає, лише валідація JSON-довідників.
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo Віртуальне середовище не знайдено. Спочатку створи його:
  echo   py -3.12 -m venv .venv
  echo   .venv\Scripts\python -m pip install -r requirements-dev.txt
  exit /b 1
)

".venv\Scripts\python.exe" manage.py validate_catalog
if errorlevel 1 exit /b 1

".venv\Scripts\python.exe" manage.py runserver 4000
