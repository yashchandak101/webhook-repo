#!/usr/bin/env python3

print("Testing imports...")

try:
    from flask import Flask
    print("✓ Flask imported successfully")
except Exception as e:
    print(f"✗ Flask import failed: {e}")

try:
    from flask_cors import CORS
    print("✓ Flask-CORS imported successfully")
except Exception as e:
    print(f"✗ Flask-CORS import failed: {e}")

try:
    from pymongo import MongoClient
    print("✓ PyMongo imported successfully")
except Exception as e:
    print(f"✗ PyMongo import failed: {e}")

try:
    from dotenv import load_dotenv
    print("✓ python-dotenv imported successfully")
except Exception as e:
    print(f"✗ python-dotenv import failed: {e}")

try:
    from app.services.database import DatabaseService
    print("✓ DatabaseService imported successfully")
except Exception as e:
    print(f"✗ DatabaseService import failed: {e}")

try:
    from app.services.webhook_processor import WebhookProcessor
    print("✓ WebhookProcessor imported successfully")
except Exception as e:
    print(f"✗ WebhookProcessor import failed: {e}")

try:
    from app.routes.webhook import webhook_bp
    print("✓ webhook_bp imported successfully")
except Exception as e:
    print(f"✗ webhook_bp import failed: {e}")

try:
    from app.routes.api import api_bp
    print("✓ api_bp imported successfully")
except Exception as e:
    print(f"✗ api_bp import failed: {e}")

try:
    from app import create_app
    print("✓ create_app imported successfully")
    
    # Try to create the app
    app = create_app()
    print("✓ Flask app created successfully")
    
except Exception as e:
    print(f"✗ create_app failed: {e}")

print("\nImport test completed!")
