from flask import Blueprint, jsonify
from app.services.database import DatabaseService

api_bp = Blueprint('api', __name__)

@api_bp.route('/events', methods=['GET'])
def get_events():
    """Get latest events for frontend"""
    try:
        db_service = DatabaseService()
        events = db_service.get_latest_events(limit=100)
        return jsonify({'events': events}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
