from flask import Blueprint, request, jsonify, current_app
from app.services.database import DatabaseService
from app.services.webhook_processor import WebhookProcessor
import os
import logging
import json

logger = logging.getLogger(__name__)

webhook_bp = Blueprint('webhook', __name__)

# Initialize services
db_service = DatabaseService()
webhook_processor = WebhookProcessor(db_service, os.getenv('GITHUB_WEBHOOK_SECRET'))

@webhook_bp.route('/github', methods=['POST'])
def github_webhook():
    """Receive GitHub webhook events"""
    
    try:
        # Log incoming webhook
        logger.info(f"Received webhook from {request.remote_addr}")
        
        # Get signature from headers
        signature = request.headers.get('X-Hub-Signature-256')
        
        # Verify signature
        if not webhook_processor.verify_signature(request.data, signature):
            logger.warning("Invalid webhook signature received")
            return jsonify({'error': 'Invalid signature'}), 401
        
        # Get event type
        event_type = request.headers.get('X-GitHub-Event')
        if not event_type:
            logger.warning("Missing event type in webhook")
            return jsonify({'error': 'Missing event type'}), 400
        
        # Get delivery ID for tracking
        delivery_id = request.headers.get('X-GitHub-Delivery')
        logger.info(f"Processing webhook {delivery_id} of type {event_type}")
        
        # Parse JSON payload
        try:
            payload = request.json
        except Exception as e:
            logger.error(f"Error parsing JSON payload: {e}")
            return jsonify({'error': 'Invalid JSON payload'}), 400
        
        # Process webhook
        processed_event = webhook_processor.process_webhook(event_type, payload)
        
        if processed_event:
            # Store in database
            result = db_service.insert_event(processed_event)
            if result:
                logger.info(f"Successfully stored {processed_event['event_type']} event")
                return jsonify({
                    'status': 'success', 
                    'event': processed_event['event_type'],
                    'message': webhook_processor.format_event_message(processed_event)
                }), 200
            else:
                logger.error("Failed to store event in database")
                return jsonify({'error': 'Failed to store event'}), 500
        else:
            logger.info(f"Ignored {event_type} event")
            return jsonify({'status': 'ignored', 'reason': 'Event type not processed'}), 200
            
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@webhook_bp.route('/test', methods=['POST'])
def test_webhook():
    """Test endpoint for webhook processing without signature verification"""
    
    try:
        # Get event type from query parameter or default to push
        event_type = request.args.get('event_type', 'push')
        
        # Parse JSON payload
        try:
            payload = request.json
        except Exception as e:
            logger.error(f"Error parsing JSON payload: {e}")
            return jsonify({'error': 'Invalid JSON payload'}), 400
        
        # Process webhook without signature verification
        processed_event = webhook_processor.process_webhook(event_type, payload)
        
        if processed_event:
            # Store in database
            result = db_service.insert_event(processed_event)
            if result:
                logger.info(f"Successfully stored test {processed_event['event_type']} event")
                return jsonify({
                    'status': 'success', 
                    'event': processed_event['event_type'],
                    'message': webhook_processor.format_event_message(processed_event),
                    'data': processed_event
                }), 200
            else:
                logger.error("Failed to store test event in database")
                return jsonify({'error': 'Failed to store event'}), 500
        else:
            logger.info(f"Ignored test {event_type} event")
            return jsonify({'status': 'ignored', 'reason': 'Event type not processed'}), 200
            
    except Exception as e:
        logger.error(f"Error processing test webhook: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@webhook_bp.route('/health', methods=['GET'])
def webhook_health():
    """Health check for webhook service"""
    try:
        status = {
            'status': 'healthy',
            'database_connected': db_service.connected,
            'webhook_processor_ready': webhook_processor.webhook_secret is not None
        }
        return jsonify(status), 200
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500
