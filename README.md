# Webhook Repository

Flask application that processes GitHub webhooks from action-repo and stores them in MongoDB for the frontend dashboard.

## Features
- Receives GitHub webhook events (Push, Pull Request, Merge)
- Processes and formats event data
- Stores events in MongoDB
- Provides REST API for frontend consumption
- Webhook signature verification for security

## Project Structure
```
webhook-repo/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models/             # Data models (if needed)
│   ├── routes/             # API routes
│   │   ├── webhook.py      # Webhook receiver
│   │   └── api.py          # Events API
│   ├── services/           # Business logic
│   │   ├── database.py     # MongoDB service
│   │   └── webhook_processor.py  # Event processing
│   └── utils/              # Utility functions
├── config.py              # Flask configuration
├── run.py                 # Application entry point
├── requirements.txt       # Python dependencies
└── .env.example          # Environment variables template
```

## Setup

### Prerequisites
- Python 3.8+
- MongoDB 4.4+
- Virtual environment

### Installation

1. Clone the repository
2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run the application:
```bash
python run.py
```

## Environment Variables

- `MONGODB_URI`: MongoDB connection string
- `FLASK_ENV`: Environment (development/production)
- `SECRET_KEY`: Flask secret key
- `GITHUB_WEBHOOK_SECRET`: GitHub webhook secret
- `PORT`: Application port (default: 5000)

## API Endpoints

### Webhook Endpoints
- `POST /webhook/github` - Receive GitHub webhooks
- `GET /health` - Health check

### API Endpoints
- `GET /api/events` - Get latest events
- `GET /api/events/<event_id>` - Get specific event

## Event Processing

The application processes three types of GitHub events:

1. **Push Events**: `{author} pushed to {to_branch} on {timestamp}`
2. **Pull Request Events**: `{author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}`
3. **Merge Events**: `{author} merged branch {from_branch} to {to_branch} on {timestamp}`

## Webhook Configuration

Configure GitHub webhook in action-repo:
- **Payload URL**: `https://your-domain.com/webhook/github`
- **Content Type**: `application/json`
- **Secret**: Use the same value as `GITHUB_WEBHOOK_SECRET`
- **Events**: Pushes, Pull requests

## Database Schema

Events are stored in MongoDB with the following structure:
```javascript
{
  event_type: "push|pull_request|merge",
  author: "string",
  from_branch: "string",  // For PR/merge events
  to_branch: "string",
  timestamp: "ISO datetime",
  created_at: "ISO datetime",
  raw_payload: "object"  // Complete GitHub webhook payload
}
```

## Testing

### Health Check
```bash
curl http://localhost:5000/health
```

### Test Webhook
```bash
curl -X POST http://localhost:5000/webhook/github \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: push" \
  -d '{"ref": "refs/heads/main", "pusher": {"name": "test"}}'
```

### Get Events
```bash
curl http://localhost:5000/api/events
```

## Deployment

### Development
```bash
python run.py
```

### Production
```bash
gunicorn --bind 0.0.0.0:5000 run:app
```

## Security

- Webhook signature verification
- CORS configuration
- Input validation
- Error handling

## License

MIT License
