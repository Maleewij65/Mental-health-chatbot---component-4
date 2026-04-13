@echo off
echo ========================================
echo Starting Mental Health Chatbot Backend
echo ========================================
echo.

cd /d %~dp0

echo Checking Python...
python --version
echo.

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Starting server on http://0.0.0.0:8000
echo API Documentation: http://localhost:8000/docs
echo.
echo For Android Emulator: http://10.0.2.2:8000
echo.
echo Press Ctrl+C to stop the server
echo.

python main.py

pause









