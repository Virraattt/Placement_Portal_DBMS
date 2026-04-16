"""
Flask Application Entry Point
"""
import os
import sys

# Add the project root to python path to resolve config.py 
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from placement import create_app

# Use FLASK_ENV or RENDER env to determine config
flask_env = os.getenv('FLASK_ENV', 'development')
render_env = os.getenv('RENDER', '')  # Render sets RENDER=true automatically

if render_env or flask_env == 'production':
    config_name = 'production'
else:
    config_name = 'development'

app = create_app(config_name)

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(debug=(config_name == 'development'), host='0.0.0.0', port=port)
