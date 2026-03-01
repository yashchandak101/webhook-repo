#!/usr/bin/env python3

import json
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_api_endpoints():
    print("Testing API endpoints...")
    
    try:
        from app import create_app
        
        app = create_app()
        
        with app.test_client() as client:
            # Test 1: Health endpoint
            print("1. Testing /health endpoint...")
            response = client.get('/health')
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.get_json()}")
            
            # Test 2: API events endpoint
            print("\n2. Testing /api/events endpoint...")
            response = client.get('/api/events')
            print(f"   Status: {response.status_code}")
            data = response.get_json()
            print(f"   Events count: {data.get('count', 0) if data else 0}")
            
            # Test 3: API events with limit
            print("\n3. Testing /api/events?limit=5...")
            response = client.get('/api/events?limit=5')
            print(f"   Status: {response.status_code}")
            data = response.get_json()
            print(f"   Events count: {data.get('count', 0) if data else 0}")
            
            # Test 4: API event types
            print("\n4. Testing /api/events/types...")
            response = client.get('/api/events/types')
            print(f"   Status: {response.status_code}")
            data = response.get_json()
            print(f"   Event types: {data.get('event_types', []) if data else []}")
            
            # Test 5: API authors
            print("\n5. Testing /api/events/authors...")
            response = client.get('/api/events/authors')
            print(f"   Status: {response.status_code}")
            data = response.get_json()
            print(f"   Authors count: {len(data.get('authors', [])) if data else 0}")
            
            # Test 6: API stats
            print("\n6. Testing /api/stats...")
            response = client.get('/api/stats')
            print(f"   Status: {response.status_code}")
            data = response.get_json()
            if data and 'stats' in data:
                stats = data['stats']
                print(f"   Total events: {stats.get('total_events', 0)}")
                print(f"   Event types: {len(stats.get('event_types', []))}")
            
            # Test 7: API health
            print("\n7. Testing /api/health...")
            response = client.get('/api/health')
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.get_json()}")
            
            # Test 8: Webhook health
            print("\n8. Testing /webhook/health...")
            response = client.get('/webhook/health')
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.get_json()}")
            
            # Test 9: Test webhook endpoint (without signature)
            print("\n9. Testing /webhook/test endpoint...")
            test_payload = {
                'ref': 'refs/heads/main',
                'pusher': {'name': 'testuser'},
                'commits': [{'message': 'Test commit'}]
            }
            response = client.post('/webhook/test', 
                                 json=test_payload,
                                 query_string={'event_type': 'push'})
            print(f"   Status: {response.status_code}")
            data = response.get_json()
            if data:
                print(f"   Event processed: {data.get('event')}")
                print(f"   Message: {data.get('message')}")
        
        print("\n✅ All API endpoint tests completed!")
        return True
        
    except Exception as e:
        print(f"\n❌ API test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_webhook_processing():
    print("\nTesting webhook processing...")
    
    try:
        from app import create_app
        from app.services.database import DatabaseService
        from app.services.webhook_processor import WebhookProcessor
        
        app = create_app()
        
        with app.app_context():
            db = DatabaseService()
            processor = WebhookProcessor(db, 'test-secret')
            
            # Test push event
            print("1. Testing push event processing...")
            push_payload = {
                'ref': 'refs/heads/main',
                'pusher': {'name': 'testuser'},
                'commits': [{'message': 'Test push commit', 'author': {'name': 'testuser'}}]
            }
            
            result = processor.process_webhook('push', push_payload)
            if result:
                print(f"   ✓ Push event processed: {result['event_type']}")
                print(f"   ✓ Author: {result['author']}")
                print(f"   ✓ Branch: {result['to_branch']}")
                
                # Store in database
                insert_result = db.insert_event(result)
                print(f"   ✓ Stored in database: {insert_result is not None}")
            else:
                print("   ✗ Push event processing failed")
            
            # Test pull request event
            print("\n2. Testing pull request event processing...")
            pr_payload = {
                'action': 'opened',
                'pull_request': {
                    'user': {'login': 'testuser'},
                    'head': {'ref': 'feature-branch'},
                    'base': {'ref': 'main'},
                    'title': 'Test PR'
                }
            }
            
            result = processor.process_webhook('pull_request', pr_payload)
            if result:
                print(f"   ✓ PR event processed: {result['event_type']}")
                print(f"   ✓ Author: {result['author']}")
                print(f"   ✓ From: {result['from_branch']} -> To: {result['to_branch']}")
                
                # Store in database
                insert_result = db.insert_event(result)
                print(f"   ✓ Stored in database: {insert_result is not None}")
            else:
                print("   ✗ PR event processing failed")
            
            # Test merge event (simulated)
            print("\n3. Testing merge event processing...")
            merge_payload = {
                'ref': 'refs/heads/main',
                'pusher': {'name': 'testuser'},
                'commits': [{'message': 'Merge branch feature-branch into main'}]
            }
            
            result = processor.process_webhook('push', merge_payload)
            if result and result['event_type'] == 'merge':
                print(f"   ✓ Merge event detected: {result['event_type']}")
                print(f"   ✓ Author: {result['author']}")
                print(f"   ✓ From: {result['from_branch']} -> To: {result['to_branch']}")
                
                # Store in database
                insert_result = db.insert_event(result)
                print(f"   ✓ Stored in database: {insert_result is not None}")
            else:
                print("   ✗ Merge event processing failed")
            
            # Test event retrieval
            print("\n4. Testing event retrieval...")
            events = db.get_latest_events(limit=10)
            print(f"   ✓ Retrieved {len(events)} events")
            
            for i, event in enumerate(events[:3], 1):
                print(f"   {i}. {event.get('event_type', 'unknown')} by {event.get('author', 'unknown')}")
        
        print("\n✅ All webhook processing tests completed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Webhook processing test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("GitHub Webhook Processor - API Test Suite")
    print("=" * 50)
    
    success1 = test_api_endpoints()
    success2 = test_webhook_processing()
    
    if success1 and success2:
        print("\n🎉 All API tests completed successfully!")
        sys.exit(0)
    else:
        print("\n💥 Some API tests failed!")
        sys.exit(1)
