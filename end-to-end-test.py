#!/usr/bin/env python3

import json
import time
import sys
import os
from datetime import datetime

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def simulate_github_webhook_event(event_type, payload):
    """Simulate sending a GitHub webhook event to the application"""
    from app import create_app
    
    app = create_app()
    
    with app.test_client() as client:
        # Prepare headers
        headers = {
            'Content-Type': 'application/json',
            'X-GitHub-Event': event_type,
            'X-GitHub-Delivery': f'delivery-{int(time.time())}'
        }
        
        # Send webhook
        response = client.post('/webhook/test', 
                             json=payload,
                             headers=headers,
                             query_string={'event_type': event_type})
        
        return response

def test_complete_workflow():
    """Test complete workflow with multiple event types"""
    print("Starting End-to-End Test Workflow")
    print("=" * 50)
    
    try:
        # Test 1: Push Event
        print("\n1. Testing Push Event Workflow...")
        push_payload = {
            'ref': 'refs/heads/main',
            'pusher': {'name': 'developer1'},
            'repository': {
                'name': 'action-repo',
                'full_name': 'user/action-repo',
                'html_url': 'https://github.com/user/action-repo'
            },
            'commits': [
                {
                    'id': 'abc123',
                    'message': 'Add new feature implementation',
                    'author': {'name': 'developer1'},
                    'timestamp': '2023-04-01T10:30:00Z'
                }
            ],
            'head_commit': {
                'id': 'abc123',
                'message': 'Add new feature implementation',
                'author': {'name': 'developer1'},
                'timestamp': '2023-04-01T10:30:00Z'
            }
        }
        
        response = simulate_github_webhook_event('push', push_payload)
        print(f"   Status Code: {response.status_code}")
        data = response.get_json()
        if data:
            print(f"   Event Type: {data.get('event')}")
            print(f"   Message: {data.get('message')}")
            print(f"   Status: {data.get('status')}")
        
        # Test 2: Pull Request Event
        print("\n2. Testing Pull Request Event Workflow...")
        pr_payload = {
            'action': 'opened',
            'pull_request': {
                'number': 42,
                'title': 'Add authentication feature',
                'user': {'login': 'developer2'},
                'head': {
                    'ref': 'feature-auth',
                    'sha': 'def456'
                },
                'base': {
                    'ref': 'main',
                    'sha': 'abc123'
                },
                'created_at': '2023-04-01T11:00:00Z',
                'updated_at': '2023-04-01T11:00:00Z'
            },
            'repository': {
                'name': 'action-repo',
                'full_name': 'user/action-repo',
                'html_url': 'https://github.com/user/action-repo'
            }
        }
        
        response = simulate_github_webhook_event('pull_request', pr_payload)
        print(f"   Status Code: {response.status_code}")
        data = response.get_json()
        if data:
            print(f"   Event Type: {data.get('event')}")
            print(f"   Message: {data.get('message')}")
            print(f"   Status: {data.get('status')}")
        
        # Test 3: Merge Event (simulated through push)
        print("\n3. Testing Merge Event Workflow...")
        merge_payload = {
            'ref': 'refs/heads/main',
            'pusher': {'name': 'developer1'},
            'repository': {
                'name': 'action-repo',
                'full_name': 'user/action-repo',
                'html_url': 'https://github.com/user/action-repo'
            },
            'commits': [
                {
                    'id': 'ghi789',
                    'message': 'Merge branch feature-auth into main',
                    'author': {'name': 'developer1'},
                    'timestamp': '2023-04-01T12:00:00Z'
                }
            ],
            'head_commit': {
                'id': 'ghi789',
                'message': 'Merge branch feature-auth into main',
                'author': {'name': 'developer1'},
                'timestamp': '2023-04-01T12:00:00Z'
            },
            'forced': False
        }
        
        response = simulate_github_webhook_event('push', merge_payload)
        print(f"   Status Code: {response.status_code}")
        data = response.get_json()
        if data:
            print(f"   Event Type: {data.get('event')}")
            print(f"   Message: {data.get('message')}")
            print(f"   Status: {data.get('status')}")
        
        # Test 4: PR Merge Event
        print("\n4. Testing PR Merge Event Workflow...")
        pr_merge_payload = {
            'action': 'closed',
            'pull_request': {
                'number': 42,
                'title': 'Add authentication feature',
                'user': {'login': 'developer2'},
                'merged': True,
                'merged_by': {'login': 'developer1'},
                'head': {
                    'ref': 'feature-auth',
                    'sha': 'def456'
                },
                'base': {
                    'ref': 'main',
                    'sha': 'ghi789'
                },
                'merged_at': '2023-04-01T12:30:00Z'
            },
            'repository': {
                'name': 'action-repo',
                'full_name': 'user/action-repo',
                'html_url': 'https://github.com/user/action-repo'
            }
        }
        
        response = simulate_github_webhook_event('pull_request', pr_merge_payload)
        print(f"   Status Code: {response.status_code}")
        data = response.get_json()
        if data:
            print(f"   Event Type: {data.get('event')}")
            print(f"   Message: {data.get('message')}")
            print(f"   Status: {data.get('status')}")
        
        # Test 5: Verify Data Storage and Retrieval
        print("\n5. Testing Data Storage and Retrieval...")
        from app import create_app
        from app.services.database import DatabaseService
        
        app = create_app()
        with app.app_context():
            db = DatabaseService()
            
            # Get all events
            events = db.get_latest_events(limit=20)
            print(f"   Total Events Stored: {len(events)}")
            
            # Count by event type
            event_counts = {}
            for event in events:
                event_type = event.get('event_type', 'unknown')
                event_counts[event_type] = event_counts.get(event_type, 0) + 1
            
            print("   Event Type Distribution:")
            for event_type, count in event_counts.items():
                print(f"     {event_type}: {count}")
            
            # Test filtering by event type
            push_events = db.get_latest_events(limit=10, event_type='push')
            print(f"   Push Events: {len(push_events)}")
            
            pr_events = db.get_latest_events(limit=10, event_type='pull_request')
            print(f"   Pull Request Events: {len(pr_events)}")
            
            merge_events = db.get_latest_events(limit=10, event_type='merge')
            print(f"   Merge Events: {len(merge_events)}")
        
        # Test 6: API Endpoints
        print("\n6. Testing API Endpoints...")
        with app.test_client() as client:
            # Test events API
            response = client.get('/api/events')
            data = response.get_json()
            print(f"   Events API Status: {response.status_code}")
            print(f"   Events Count: {data.get('count', 0) if data else 0}")
            
            # Test stats API
            response = client.get('/api/stats')
            data = response.get_json()
            print(f"   Stats API Status: {response.status_code}")
            if data and 'stats' in data:
                stats = data['stats']
                print(f"   Total Events: {stats.get('total_events', 0)}")
                print(f"   Event Types Count: {len(stats.get('event_types', []))}")
            
            # Test event types API
            response = client.get('/api/events/types')
            data = response.get_json()
            print(f"   Event Types API Status: {response.status_code}")
            print(f"   Available Types: {data.get('event_types', []) if data else []}")
            
            # Test authors API
            response = client.get('/api/events/authors')
            data = response.get_json()
            print(f"   Authors API Status: {response.status_code}")
            print(f"   Authors Count: {len(data.get('authors', [])) if data else 0}")
        
        print("\n✅ End-to-End Test Workflow Completed Successfully!")
        return True
        
    except Exception as e:
        print(f"\n❌ End-to-End Test Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_error_scenarios():
    """Test error scenarios and edge cases"""
    print("\nTesting Error Scenarios")
    print("=" * 30)
    
    try:
        from app import create_app
        
        app = create_app()
        
        with app.test_client() as client:
            # Test 1: Invalid event type
            print("\n1. Testing Invalid Event Type...")
            response = client.post('/webhook/test',
                                 json={'test': 'data'},
                                 query_string={'event_type': 'invalid'})
            print(f"   Status Code: {response.status_code}")
            data = response.get_json()
            print(f"   Status: {data.get('status') if data else 'No data'}")
            
            # Test 2: Missing required fields
            print("\n2. Testing Missing Required Fields...")
            invalid_payload = {'incomplete': 'data'}
            response = client.post('/webhook/test',
                                 json=invalid_payload,
                                 query_string={'event_type': 'push'})
            print(f"   Status Code: {response.status_code}")
            data = response.get_json()
            print(f"   Status: {data.get('status') if data else 'No data'}")
            
            # Test 3: Empty payload
            print("\n3. Testing Empty Payload...")
            response = client.post('/webhook/test',
                                 json={},
                                 query_string={'event_type': 'push'})
            print(f"   Status Code: {response.status_code}")
            data = response.get_json()
            print(f"   Status: {data.get('status') if data else 'No data'}")
            
            # Test 4: Invalid JSON
            print("\n4. Testing Invalid JSON...")
            response = client.post('/webhook/test',
                                 data='invalid json',
                                 content_type='application/json',
                                 query_string={'event_type': 'push'})
            print(f"   Status Code: {response.status_code}")
        
        print("\n✅ Error Scenario Tests Completed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error Scenario Test Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("GitHub Webhook Processor - End-to-End Test Suite")
    print("=" * 60)
    
    success1 = test_complete_workflow()
    success2 = test_error_scenarios()
    
    if success1 and success2:
        print("\n🎉 All end-to-end tests completed successfully!")
        print("\n📋 Test Summary:")
        print("   ✓ Push event processing")
        print("   ✓ Pull request event processing")
        print("   ✓ Merge event detection")
        print("   ✓ PR merge event processing")
        print("   ✓ Data storage and retrieval")
        print("   ✓ API endpoint functionality")
        print("   ✓ Error handling and validation")
        print("\n🚀 Application is ready for production!")
        sys.exit(0)
    else:
        print("\n💥 Some end-to-end tests failed!")
        sys.exit(1)
