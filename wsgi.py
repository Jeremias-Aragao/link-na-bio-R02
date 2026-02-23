import os
from app import create_app

# Render/production entrypoint for Gunicorn
config_name = os.getenv("FLASK_ENV", "default")
app = create_app(config_name)
