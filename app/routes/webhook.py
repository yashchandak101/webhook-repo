from flask import Blueprint, request, jsonify
from app.services.database import DatabaseService
from app.services.webhook_processor import WebhookProcessor
import os

webhook_bp = Blueprint('webhook', __name__)

# Initialize services
db_service = DatabaseService()
webhook_processor = WebhookProcessor(db_service, os.getenv('GITHUB_WEBHOOK_SECRET'))

@webhook_bp.route('/github', methods=['POST'])
def github_webhook():
    """Receive GitHub webhook events"""
    
    # Get signature from headers
    signature = request.headers.get('X-Hub-Signature-256')
    
    # Verify signature
    if not webhook_processor.verify_signature(request.data, signature):
        return jsonify({'error': 'Invalid signature'}), 401
    
    # Get event type
    event_type = request.headers.get('X-GitHub-Event')
    if not event_type:
        return jsonify({'error': 'Missing event type'}), 400
    
    try:
        # Process webhook
        processed_event = webhook_processor.process_webhook(event_type, request.json)
        
        if processed_event:
            # Store in database
            db_service.insert_event(processed_event)
            return jsonify({'status': 'success', 'event': processed_event['event_type']}), 200
        else:
            return jsonify({'status': 'ignored', 'reason': 'Event type not processed'}), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500
