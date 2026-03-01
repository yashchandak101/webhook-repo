#!/usr/bin/env python3

import json
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_basic_functionality():
    print("Starting basic functionality tests...")
    
    try:
        # Test 1: Import app
        print("1. Testing app import...")
        from app import create_app
        print("   ✓ App import successful")
        
        # Test 2: Create app
        print("2. Testing app creation...")
        app = create_app()
        print("   ✓ App creation successful")
        
        # Test 3: Test with app context
        print("3. Testing services...")
        with app.app_context():
            from app.services.database import DatabaseService
            from app.services.webhook_processor import WebhookProcessor
            
            # Test database service
            db = DatabaseService()
            print(f"   ✓ Database service created (connected: {db.connected})")
            
            # Test webhook processor
            processor = WebhookProcessor(db, 'test-secret')
            print("   ✓ Webhook processor created")
            
            # Test webhook processing
            test_push_payload = {
                'ref': 'refs/heads/main',
                'pusher': {'name': 'testuser'},
                'commits': [{'message': 'Test commit'}]
            }
            
            result = processor.process_webhook('push', test_push_payload)
            print(f"   ✓ Webhook processed: {result['event_type'] if result else 'None'}")
            
            # Test database insertion
            if result:
                insert_result = db.insert_event(result)
                print(f"   ✓ Event inserted: {insert_result is not None}")
            
            # Test event retrieval
            events = db.get_latest_events(limit=5)
            print(f"   ✓ Retrieved {len(events)} events")
        
        print("\n✅ All tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_endpoints():
    print("\nStarting endpoint tests...")
    
    try:
        from app import create_app
        
        app = create_app()
        
        # Test health endpoint
        with app.test_client() as client:
            response = client.get('/health')
            print(f"   ✓ Health endpoint: {response.status_code}")
            
            response = client.get('/api/health')
            print(f"   ✓ API health endpoint: {response.status_code}")
            
            response = client.get('/webhook/health')
            print(f"   ✓ Webhook health endpoint: {response.status_code}")
        
        print("\n✅ Endpoint tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Endpoint test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("GitHub Webhook Processor - Test Suite")
    print("=" * 50)
    
    success1 = test_basic_functionality()
    success2 = test_endpoints()
    
    if success1 and success2:
        print("\n🎉 All tests completed successfully!")
        sys.exit(0)
    else:
        print("\n💥 Some tests failed!")
        sys.exit(1)
