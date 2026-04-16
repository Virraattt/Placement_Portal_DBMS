import sys, os, pathlib
sys.path.append('.')
from app import app
client = app.test_client()

print("Requesting...")
resp = client.get('http://localhost:5000/admin/interview-rounds/')
print("Status:", resp.status_code)
