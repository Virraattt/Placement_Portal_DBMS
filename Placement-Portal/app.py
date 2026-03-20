"""
Flask Application Entry Point
"""
import os
import sys

# Add the project root to python path to resolve config.py 
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from placement import create_app

app = create_app('development')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
