@echo off
cd /d "%~dp0"
echo ===== ShopSmart setup =====
if not exist venv (
  python -m venv venv
)
call venv\Scripts\activate
python -m pip install --quiet django
python manage.py makemigrations store
python manage.py migrate
python manage.py seed
echo.
echo Open http://127.0.0.1:8000/ in Chrome or Edge
python manage.py runserver
pause
