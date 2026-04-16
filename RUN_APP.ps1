# Placement Portal Startup Script
Write-Host "Starting Placement Portal..." -ForegroundColor Green
Write-Host ""

# Navigate to project directory
Set-Location "c:\Users\virat\OneDrive\Desktop\Placement_Portal_DBMS-main\Placement-Portal"

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Run the Flask application
Write-Host "Starting Flask server on http://localhost:5000" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""
python app.py
