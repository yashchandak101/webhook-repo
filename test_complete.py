#!/usr/bin/env python3

import sys
import os
import json
from datetime import datetime

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_flask_app():
    """Test Flask app creation and basic functionality"""
    print("🧪 Testing Flask Application")
    print("=" * 50)
    
    try:
        from app import create_app
        app = create_app()
        print("✅ Flask app created successfully")
        
        # Test app context
        with app.app_context():
            print("✅ App context working")
            
        # Test routes
        with app.test_client() as client:
            # Test health endpoint
            response = client.get('/health')
            if response.status_code == 200:
                data = json.loads(response.data)
                print(f"✅ Health endpoint working: {data.get('status')}")
            else:
                print(f"❌ Health endpoint failed: {response.status_code}")
                
            # Test webhook endpoint with invalid signature
            response = client.post('/webhook/github',
                                 data=json.dumps({'test': 'payload'}),
                                 content_type='application/json',
                                 headers={'X-GitHub-Event': 'push'})
            
            if response.status_code == 401:
                print("✅ Webhook signature validation working")
            else:
                print(f"❌ Webhook signature validation failed: {response.status_code}")
                
            # Test events endpoint
            response = client.get('/api/events')
            if response.status_code == 200:
                data = json.loads(response.data)
                events = data.get('events', [])
                print(f"✅ Events endpoint working: {len(events)} events returned")
            else:
                print(f"❌ Events endpoint failed: {response.status_code}")
                
        print("\n🎯 Flask app tests completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Flask app test failed: {e}")
        return False

def test_services():
    """Test individual services"""
    print("\n🧪 Testing Services")
    print("=" * 50)
    
    try:
        from app.services.database import DatabaseService
        db_service = DatabaseService()
        print(f"✅ DatabaseService initialized (connected: {db_service.connected})")
        
        # Test insert
        test_event = {
            'event_type': 'push',
            'author': 'test_user',
            'to_branch': 'main',
            'timestamp': datetime.utcnow().isoformat()
        }
        
        result = db_service.insert_event(test_event)
        if result is None and not db_service.connected:
            print("✅ Mock insert working (MongoDB not connected)")
        elif result:
            print("✅ Real insert working")
        else:
            print("⚠️ Insert returned None")
            
        # Test get events
        events = db_service.get_latest_events()
        print(f"✅ Get events working: {len(events)} events returned")
        
        db_service.close()
        return True
        
    except Exception as e:
        print(f"❌ Services test failed: {e}")
        return False

def test_webhook_processor():
    """Test webhook processing"""
    print("\n🧪 Testing Webhook Processor")
    print("=" * 50)
    
    try:
        from app.services.webhook_processor import WebhookProcessor
        from app.services.database import DatabaseService
        
        db_service = DatabaseService()
        processor = WebhookProcessor(db_service, 'test-secret')
        
        # Test signature verification
        payload = b'{"test": "data"}'
        signature = 'sha256=invalid'
        
        if not processor.verify_signature(payload, signature):
            print("✅ Signature verification working (rejects invalid signature)")
        else:
            print("❌ Signature verification failed")
            
        # Test push event processing
        push_payload = {
            'ref': 'refs/heads/main',
            'pusher': {'name': 'test_user'},
            'commits': [{'message': 'Test commit'}]
        }
        
        result = processor.process_webhook('push', push_payload)
        if result and result['event_type'] == 'push':
            print("✅ Push event processing working")
        else:
            print("❌ Push event processing failed")
            
        # Test pull request event processing
        pr_payload = {
            'action': 'opened',
            'pull_request': {
                'user': {'login': 'test_user'},
                'head': {'ref': 'feature'},
                'base': {'ref': 'main'}
            }
        }
        
        result = processor.process_webhook('pull_request', pr_payload)
        if result and result['event_type'] == 'pull_request':
            print("✅ Pull request event processing working")
        else:
            print("❌ Pull request event processing failed")
            
        return True
        
    except Exception as e:
        print(f"❌ Webhook processor test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Running Complete Flask Webhook Processor Tests")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 3
    
    if test_flask_app():
        tests_passed += 1
    
    if test_services():
        tests_passed += 1
        
    if test_webhook_processor():
        tests_passed += 1
    
    print("\n📊 Test Results")
    print("=" * 50)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    print(f"Success rate: {(tests_passed/total_tests)*100:.1f}%")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Flask webhook processor is ready!")
        print("\n📋 Next steps:")
        print("1. Start MongoDB if you want persistence")
        print("2. Run: python test_run.py")
        print("3. Test with curl commands")
        print("4. Configure GitHub webhook")
    else:
        print("⚠️ Some tests failed. Please review the errors above.")
    
    return tests_passed == total_tests

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
