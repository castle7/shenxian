@echo off
cd /d F:\PythonProject108
echo Creating __init__.py...
type nul > api\__init__.py
type nul > scripts\__init__.py

echo Killing old python processes...
taskkill /f /im python.exe 2>nul

echo Starting uvicorn...
.venv\Scripts\python.exe -m uvicorn api.main:app --port 8000
pause