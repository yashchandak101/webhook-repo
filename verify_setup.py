#!/usr/bin/env python3

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    results = []
    
    with open('verification_results.txt', 'w') as f:
        f.write("🔍 Flask Webhook Processor Verification\n")
        f.write("=" * 50 + "\n\n")
        
        # Test 1: Flask App Creation
        f.write("1. Testing Flask App Creation\n")
        try:
            from app import create_app
            app = create_app()
            f.write("✅ Flask app created successfully\n")
            results.append(True)
        except Exception as e:
            f.write(f"❌ Flask app creation failed: {e}\n")
            results.append(False)
        
        # Test 2: Database Service
        f.write("\n2. Testing Database Service\n")
        try:
            from app.services.database import DatabaseService
            db_service = DatabaseService()
            f.write(f"✅ DatabaseService initialized (connected: {db_service.connected})\n")
            results.append(True)
        except Exception as e:
            f.write(f"❌ DatabaseService failed: {e}\n")
            results.append(False)
        
        # Test 3: Webhook Processor
        f.write("\n3. Testing Webhook Processor\n")
        try:
            from app.services.webhook_processor import WebhookProcessor
            from app.services.database import DatabaseService
            
            db_service = DatabaseService()
            processor = WebhookProcessor(db_service, 'test-secret')
            
            # Test push event
            push_payload = {
                'ref': 'refs/heads/main',
                'pusher': {'name': 'test_user'},
                'commits': [{'message': 'Test commit'}]
            }
            
            result = processor.process_webhook('push', push_payload)
            if result and result['event_type'] == 'push':
                f.write("✅ Push event processing working\n")
                results.append(True)
            else:
                f.write("❌ Push event processing failed\n")
                results.append(False)
                
        except Exception as e:
            f.write(f"❌ Webhook processor failed: {e}\n")
            results.append(False)
        
        # Test 4: Flask Routes
        f.write("\n4. Testing Flask Routes\n")
        try:
            from app import create_app
            app = create_app()
            
            with app.test_client() as client:
                # Test health endpoint
                response = client.get('/health')
                if response.status_code == 200:
                    f.write("✅ Health endpoint working\n")
                    results.append(True)
                else:
                    f.write(f"❌ Health endpoint failed: {response.status_code}\n")
                    results.append(False)
                    
        except Exception as e:
            f.write(f"❌ Flask routes test failed: {e}\n")
            results.append(False)
        
        # Summary
        f.write("\n📊 Verification Summary\n")
        f.write("=" * 50 + "\n")
        passed = sum(results)
        total = len(results)
        f.write(f"Tests passed: {passed}/{total}\n")
        f.write(f"Success rate: {(passed/total)*100:.1f}%\n")
        
        if passed == total:
            f.write("\n🎉 All tests passed! Flask webhook processor is ready!\n")
            f.write("\n📋 Next steps:\n")
            f.write("1. Start MongoDB if you want persistence\n")
            f.write("2. Run: python test_run.py\n")
            f.write("3. Test with curl commands\n")
            f.write("4. Configure GitHub webhook\n")
        else:
            f.write("\n⚠️ Some tests failed. Please review the errors above.\n")
    
    return sum(results) == len(results)

if __name__ == '__main__':
    success = main()
    print("Verification completed! Check verification_results.txt for details.")
