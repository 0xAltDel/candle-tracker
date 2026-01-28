import os
from flask import Flask
from config import config


def create_app(config_name=None):
    """Application factory."""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    from app.models import db
    db.init_app(app)

    # Ensure data directory exists
    data_dir = os.path.join(app.root_path, '..', 'data')
    os.makedirs(data_dir, exist_ok=True)

    # Register blueprints
    from app.routes.dashboard import dashboard_bp
    from app.routes.houses import houses_bp
    from app.routes.fragrances import fragrances_bp
    from app.routes.api import api_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(houses_bp, url_prefix='/houses')
    app.register_blueprint(fragrances_bp, url_prefix='/fragrances')
    app.register_blueprint(api_bp, url_prefix='/api')

    # Create tables
    with app.app_context():
        db.create_all()

    return app
