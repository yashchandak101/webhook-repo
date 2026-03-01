#!/usr/bin/env python3

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app

if __name__ == '__main__':
    app = create_app()
    
    print("🚀 Starting Flask webhook processor...")
    print(f"   Debug mode: {app.config.get('DEBUG', False)}")
    print(f"   Port: {app.config.get('PORT', 5000)}")
    print("   Available endpoints:")
    print("     GET  /health")
    print("     POST /webhook/github")
    print("     GET  /api/events")
    print()
    print("   Test commands:")
    print("     curl http://localhost:5000/health")
    print("     curl -X POST http://localhost:5000/webhook/github -H 'Content-Type: application/json' -H 'X-GitHub-Event: push' -d '{\"ref\":\"refs/heads/main\",\"pusher\":{\"name\":\"test\"}}'")
    print("     curl http://localhost:5000/api/events")
    print()
    
    try:
        app.run(host='0.0.0.0', port=app.config.get('PORT', 5000), debug=app.config.get('DEBUG', False))
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
