from flask import Blueprint, jsonify, request
from app.services.database import DatabaseService
from app.services.webhook_processor import WebhookProcessor
import logging

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__)

# Initialize services
db_service = DatabaseService()

@api_bp.route('/events', methods=['GET'])
def get_events():
    """Get latest events for frontend"""
    try:
        # Get query parameters
        limit = request.args.get('limit', 50, type=int)
        event_type = request.args.get('event_type')
        author = request.args.get('author')
        
        # Validate limit
        if limit < 1 or limit > 200:
            return jsonify({'error': 'Limit must be between 1 and 200'}), 400
        
        # Get events based on filters
        if author:
            events = db_service.get_events_by_author(author, limit=limit)
        else:
            events = db_service.get_latest_events(limit=limit, event_type=event_type)
        
        return jsonify({
            'events': events,
            'count': len(events),
            'filters': {
                'limit': limit,
                'event_type': event_type,
                'author': author
            }
        }), 200
    except Exception as e:
        logger.error(f"Error retrieving events: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@api_bp.route('/events/<event_id>', methods=['GET'])
def get_event(event_id):
    """Get specific event by ID"""
    try:
        event = db_service.get_event_by_id(event_id)
        if event:
            return jsonify({'event': event}), 200
        else:
            return jsonify({'error': 'Event not found'}), 404
    except Exception as e:
        logger.error(f"Error retrieving event {event_id}: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@api_bp.route('/events/types', methods=['GET'])
def get_event_types():
    """Get available event types"""
    try:
        # Get distinct event types from database
        if db_service.connected:
            pipeline = [{'$group': {'_id': '$event_type'}}]
            event_types = list(db_service.events.aggregate(pipeline))
            types = [doc['_id'] for doc in event_types if doc['_id']]
        else:
            # Return default types in mock mode
            types = ['push', 'pull_request', 'merge']
        
        return jsonify({'event_types': types}), 200
    except Exception as e:
        logger.error(f"Error retrieving event types: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@api_bp.route('/events/authors', methods=['GET'])
def get_authors():
    """Get list of authors who have triggered events"""
    try:
        # Get distinct authors from database
        if db_service.connected:
            pipeline = [
                {'$group': {'_id': '$author', 'count': {'$sum': 1}}},
                {'$sort': {'count': -1}},
                {'$limit': 50}
            ]
            authors = list(db_service.events.aggregate(pipeline))
            author_list = [{'name': doc['_id'], 'event_count': doc['count']} for doc in authors if doc['_id']]
        else:
            # Return empty list in mock mode
            author_list = []
        
        return jsonify({'authors': author_list}), 200
    except Exception as e:
        logger.error(f"Error retrieving authors: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get statistics about events"""
    try:
        if db_service.connected:
            # Get event counts by type
            type_pipeline = [
                {'$group': {'_id': '$event_type', 'count': {'$sum': 1}}},
                {'$sort': {'count': -1}}
            ]
            event_counts = list(db_service.events.aggregate(type_pipeline))
            
            # Get total event count
            total_count = db_service.events.count_documents({})
            
            # Get latest event timestamp
            latest_event = db_service.events.find_one({}, sort=[('created_at', -1)])
            latest_timestamp = latest_event['created_at'].isoformat() if latest_event and 'created_at' in latest_event else None
            
            stats = {
                'total_events': total_count,
                'latest_event': latest_timestamp,
                'event_types': [{'type': doc['_id'], 'count': doc['count']} for doc in event_counts if doc['_id']]
            }
        else:
            # Return mock stats
            stats = {
                'total_events': 0,
                'latest_event': None,
                'event_types': []
            }
        
        return jsonify({'stats': stats}), 200
    except Exception as e:
        logger.error(f"Error retrieving stats: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@api_bp.route('/health', methods=['GET'])
def api_health():
    """Health check for API service"""
    try:
        status = {
            'status': 'healthy',
            'database_connected': db_service.connected,
            'endpoints': [
                '/events',
                '/events/<event_id>',
                '/events/types',
                '/events/authors',
                '/stats'
            ]
        }
        return jsonify(status), 200
    except Exception as e:
        logger.error(f"API health check error: {e}")
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500
