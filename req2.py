import sys, os, pathlib
sys.path.append('.')
from app import app
with app.app_context():
    client = app.test_client()
    try:
        resp = client.get('http://localhost:5000/admin/dashboard')
        print("Status", resp.status_code)
    except Exception as e:
        print("Exception:", e)
