#!/usr/bin/env python3

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app

def test_webhook_and_api():
    print("Testing webhook and API after mock mode fix...")
    
    app = create_app()
    
    with app.test_client() as client:
        print("\n1. Testing webhook endpoint...")
        response = client.post('/webhook/test?event_type=push',
                              json={'ref': 'refs/heads/main', 'pusher': {'name': 'testuser'}})
        print(f"   Status: {response.status_code}")
        data = response.get_json()
        print(f"   Response: {data}")
        
        print("\n2. Testing events API...")
        response = client.get('/api/events')
        print(f"   Status: {response.status_code}")
        data = response.get_json()
        print(f"   Events count: {data.get('count', 0) if data else 0}")
        if data and data.get('events'):
            for event in data['events'][:2]:
                print(f"   - {event.get('event_type', 'unknown')} by {event.get('author', 'unknown')}")
        
        print("\n3. Testing PR webhook...")
        response = client.post('/webhook/test?event_type=pull_request',
                              json={
                                  'action': 'opened',
                                  'pull_request': {
                                      'user': {'login': 'developer1'},
                                      'head': {'ref': 'feature-branch'},
                                      'base': {'ref': 'main'}
                                  }
                              })
        print(f"   Status: {response.status_code}")
        data = response.get_json()
        print(f"   Response: {data}")
        
        print("\n4. Testing events API again...")
        response = client.get('/api/events')
        print(f"   Status: {response.status_code}")
        data = response.get_json()
        print(f"   Total events: {data.get('count', 0) if data else 0}")
        
        print("\n✅ All tests completed!")

if __name__ == '__main__':
    test_webhook_and_api()
