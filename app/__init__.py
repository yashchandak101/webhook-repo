from flask import Flask
from flask_cors import CORS
from app.routes.webhook import webhook_bp
from app.routes.api import api_bp
import os

def create_app():
    app = Flask(__name__)
    CORS(app)
    
    # Load configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['DEBUG'] = os.getenv('FLASK_ENV', 'development') == 'development'
    app.config['PORT'] = int(os.getenv('PORT', 5000))
    app.config['MONGODB_URI'] = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/github_webhooks')
    app.config['GITHUB_WEBHOOK_SECRET'] = os.getenv('GITHUB_WEBHOOK_SECRET', 'webhook-secret')
    
    app.register_blueprint(webhook_bp, url_prefix='/webhook')
    app.register_blueprint(api_bp, url_prefix='/api')
    
    @app.route('/health')
    def health_check():
        return {'status': 'healthy', 'message': 'Webhook processor is running'}
    
    return app