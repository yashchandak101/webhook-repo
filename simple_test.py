from app import create_app

app = create_app()
print("App created successfully!")

with app.app_context():
    from app.services.database import DatabaseService
    db = DatabaseService()
    print(f"Database connected: {db.connected}")
    
    events = db.get_latest_events(limit=5)
    print(f"Events retrieved: {len(events)}")

print("Basic test completed!")
