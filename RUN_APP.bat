@echo off
echo Starting Placement Portal...
echo.

REM Navigate to project directory
cd /d "c:\Users\virat\OneDrive\Desktop\Placement_Portal_DBMS-main\Placement-Portal"

REM Activate virtual environment
call .venv\Scripts\Activate.bat

REM Run the Flask application
echo Starting Flask server on http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python app.py

pause
