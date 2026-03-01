#!/usr/bin/env python3
"""
Production configuration and startup script for GitHub Webhook Processor
"""

import os
import logging
from logging.handlers import RotatingFileHandler
from gunicorn.app.base import BaseApplication
from app import create_app

class StandaloneApplication(BaseApplication):
    """Custom Gunicorn application for production deployment"""
    
    def __init__(self, app, options=None):
        self.options = options or {}
        self.application = app
        super().__init__()
    
    def load_config(self):
        config = {
            key: value for key, value in self.options.items()
            if key in self.cfg.settings and value is not None
        }
        for key, value in config.items():
            self.cfg.set(key.lower(), value)
    
    def load(self):
        return self.application

def setup_production_logging(app):
    """Configure production logging"""
    if not app.debug:
        # Create logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        # Configure file logging
        file_handler = RotatingFileHandler(
            'logs/webhook_processor.log',
            maxBytes=10240000,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        # Configure error logging
        error_handler = RotatingFileHandler(
            'logs/webhook_errors.log',
            maxBytes=10240000,
            backupCount=5
        )
        error_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        error_handler.setLevel(logging.ERROR)
        app.logger.addHandler(error_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('Webhook processor startup - production mode')

def validate_production_config():
    """Validate production configuration"""
    required_vars = [
        'SECRET_KEY',
        'GITHUB_WEBHOOK_SECRET',
        'MONGODB_URI'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set these variables in your environment or .env file")
        return False
    
    # Check if secrets are secure
    secret_key = os.getenv('SECRET_KEY')
    webhook_secret = os.getenv('GITHUB_WEBHOOK_SECRET')
    
    if secret_key == 'dev-secret-key' or webhook_secret == 'webhook-secret':
        print("⚠️  Warning: Using default/development secrets")
        print("Please set secure secrets for production deployment")
    
    return True

def main():
    """Main production entry point"""
    print("🚀 Starting GitHub Webhook Processor - Production Mode")
    print("=" * 60)
    
    # Validate configuration
    if not validate_production_config():
        return 1
    
    # Create Flask app
    app = create_app()
    
    # Setup production logging
    setup_production_logging(app)
    
    # Gunicorn configuration
    options = {
        'bind': f"{os.getenv('HOST', '0.0.0.0')}:{os.getenv('PORT', '5000')}",
        'workers': int(os.getenv('WORKERS', '4')),
        'worker_class': 'sync',
        'worker_connections': int(os.getenv('WORKER_CONNECTIONS', '1000')),
        'max_requests': int(os.getenv('MAX_REQUESTS', '1000')),
        'max_requests_jitter': int(os.getenv('MAX_REQUESTS_JITTER', '100')),
        'timeout': int(os.getenv('TIMEOUT', '30')),
        'keepalive': int(os.getenv('KEEPALIVE', '2')),
        'preload_app': True,
        'accesslog': 'logs/access.log',
        'errorlog': 'logs/error.log',
        'loglevel': os.getenv('LOG_LEVEL', 'info'),
        'capture_output': True,
        'enable_stdio_inheritance': True
    }
    
    # Log startup information
    app.logger.info(f"Starting production server on {options['bind']}")
    app.logger.info(f"Workers: {options['workers']}")
    app.logger.info(f"Log level: {options['loglevel']}")
    
    # Create and run Gunicorn application
    StandaloneApplication(app, options).run()
    
    return 0

if __name__ == '__main__':
    exit(main())
