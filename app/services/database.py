from pymongo import MongoClient
from datetime import datetime
import os
import logging

logger = logging.getLogger(__name__)

# Global mock storage for persistence across app instances
_mock_events_storage = []

class DatabaseService:
    def __init__(self, mongodb_uri=None):
        self.mongodb_uri = mongodb_uri or os.getenv('MONGODB_URI', 'mongodb://localhost:27017/github_webhooks')
        self.client = None
        self.db = None
        self.events = None
        self.connected = False
        self._mock_events = _mock_events_storage  # Use global storage
        self._connect()
    
    def _connect(self):
        try:
            self.client = MongoClient(self.mongodb_uri, serverSelectionTimeoutMS=5000)
            # Test the connection
            self.client.server_info()
            self.db = self.client.github_webhooks
            self.events = self.db.events
            # Create indexes for better performance
            self.events.create_index([('timestamp', -1)])
            self.events.create_index([('event_type', 1)])
            self.events.create_index([('author', 1)])
            self.connected = True
            logger.info("Successfully connected to MongoDB")
        except Exception as e:
            logger.error(f"Could not connect to MongoDB: {e}")
            logger.warning("Running in mock mode - events will not be persisted")
            self.client = None
            self.db = None
            self.events = None
            self.connected = False
    
    def insert_event(self, event_data):
        if not self.connected:
            logger.warning(f"Mock insert: {event_data.get('event_type', 'unknown')} event")
            # Store in mock memory
            event_copy = event_data.copy()
            event_copy['_id'] = f"mock_id_{hash(str(event_data)) % 1000000}"
            event_copy['created_at'] = datetime.utcnow().isoformat()
            self._mock_events.append(event_copy)
            # Return a mock result object for testing
            class MockResult:
                def __init__(self, event_id):
                    self.inserted_id = event_id
                def __bool__(self):
                    return True
            return MockResult(event_copy['_id'])
        try:
            event_data['created_at'] = datetime.utcnow()
            result = self.events.insert_one(event_data)
            logger.info(f"Inserted {event_data.get('event_type')} event with ID: {result.inserted_id}")
            return result
        except Exception as e:
            logger.error(f"Error inserting event: {e}")
            return None
    
    def get_latest_events(self, limit=50, event_type=None):
        if not self.connected:
            logger.warning("Mock get: returning events from memory")
            events = self._mock_events.copy()
            # Filter by event type if specified
            if event_type:
                events = [e for e in events if e.get('event_type') == event_type]
            # Sort by created_at (newest first) and limit
            events.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            return events[:limit]
        try:
            query = {}
            if event_type:
                query['event_type'] = event_type
            
            events = list(self.events.find(query).sort('created_at', -1).limit(limit))
            # Convert ObjectId to string for JSON serialization
            for event in events:
                event['_id'] = str(event['_id'])
                if 'created_at' in event:
                    event['created_at'] = event['created_at'].isoformat()
                if 'timestamp' in event and isinstance(event['timestamp'], datetime):
                    event['timestamp'] = event['timestamp'].isoformat()
            return events
        except Exception as e:
            logger.error(f"Error retrieving events: {e}")
            return []
    
    def get_event_by_id(self, event_id):
        if not self.connected:
            logger.warning("Mock get: returning None for event ID")
            return None
        try:
            from bson.objectid import ObjectId
            event = self.events.find_one({'_id': ObjectId(event_id)})
            if event:
                event['_id'] = str(event['_id'])
                if 'created_at' in event:
                    event['created_at'] = event['created_at'].isoformat()
                if 'timestamp' in event and isinstance(event['timestamp'], datetime):
                    event['timestamp'] = event['timestamp'].isoformat()
            return event
        except Exception as e:
            logger.error(f"Error retrieving event by ID: {e}")
            return None
    
    def get_events_by_author(self, author, limit=50):
        if not self.connected:
            logger.warning("Mock get: returning empty events list for author")
            return []
        try:
            events = list(self.events.find({'author': author}).sort('created_at', -1).limit(limit))
            # Convert ObjectId to string for JSON serialization
            for event in events:
                event['_id'] = str(event['_id'])
                if 'created_at' in event:
                    event['created_at'] = event['created_at'].isoformat()
                if 'timestamp' in event and isinstance(event['timestamp'], datetime):
                    event['timestamp'] = event['timestamp'].isoformat()
            return events
        except Exception as e:
            logger.error(f"Error retrieving events by author: {e}")
            return []
    
    def close(self):
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")
