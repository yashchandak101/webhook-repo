from pymongo import MongoClient
from datetime import datetime
import os

class DatabaseService:
    def __init__(self):
        try:
            self.client = MongoClient(os.getenv('MONGODB_URI'), serverSelectionTimeoutMS=5000)
            # Test the connection
            self.client.server_info()
            self.db = self.client.github_webhooks
            self.events = self.db.events
            # Create indexes for better performance
            self.events.create_index([('timestamp', -1)])
            self.events.create_index([('event_type', 1)])
            self.connected = True
        except Exception as e:
            print(f"Warning: Could not connect to MongoDB: {e}")
            print("Running in mock mode - events will not be persisted")
            self.client = None
            self.db = None
            self.events = None
            self.connected = False
    
    def insert_event(self, event_data):
        if not self.connected:
            print(f"Mock insert: {event_data.get('event_type', 'unknown')} event")
            return None
        event_data['created_at'] = datetime.utcnow()
        return self.events.insert_one(event_data)
    
    def get_latest_events(self, limit=50):
        if not self.connected:
            print("Mock get: returning empty events list")
            return []
        events = list(self.events.find().sort('created_at', -1).limit(limit))
        # Convert ObjectId to string for JSON serialization
        for event in events:
            event['_id'] = str(event['_id'])
            if 'created_at' in event:
                event['created_at'] = event['created_at'].isoformat()
        return events
    
    def close(self):
        if self.client:
            self.client.close()
