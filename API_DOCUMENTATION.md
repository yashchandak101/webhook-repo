# GitHub Webhook Processor - API Documentation

## Overview

The GitHub Webhook Processor provides RESTful APIs for receiving GitHub webhooks and retrieving processed event data. The application processes push, pull request, and merge events from GitHub repositories.

## Base URL

```
Development: http://localhost:5000
Production: https://your-domain.com
```

## Authentication

Currently, the API does not require authentication. In production, consider implementing API keys or OAuth for security.

## Webhook Endpoints

### POST /webhook/github

Receive GitHub webhook events with signature verification.

**Headers:**
- `Content-Type: application/json`
- `X-GitHub-Event: push|pull_request`
- `X-GitHub-Delivery: <delivery-id>`
- `X-Hub-Signature-256: sha256=<signature>`

**Request Body:**
GitHub webhook payload (varies by event type)

**Response:**
```json
{
  "status": "success",
  "event": "push",
  "message": "testuser pushed to main on 2023-04-01T12:34:56.789012"
}
```

**Status Codes:**
- `200` - Event processed successfully
- `200` - Event ignored (unsupported type)
- `401` - Invalid signature
- `400` - Missing event type or invalid payload
- `500` - Internal server error

### POST /webhook/test

Test endpoint for webhook processing without signature verification.

**Query Parameters:**
- `event_type` (optional) - Event type (default: push)

**Request Body:**
```json
{
  "ref": "refs/heads/main",
  "pusher": {"name": "testuser"},
  "commits": [{"message": "Test commit"}]
}
```

**Response:**
```json
{
  "status": "success",
  "event": "push",
  "message": "testuser pushed to main on 2023-04-01T12:34:56.789012",
  "data": {
    "event_type": "push",
    "author": "testuser",
    "to_branch": "main",
    "timestamp": "2023-04-01T12:34:56.789012"
  }
}
```

## API Endpoints

### GET /health

Health check endpoint for the application.

**Response:**
```json
{
  "status": "healthy",
  "message": "Webhook processor is running"
}
```

### GET /api/events

Retrieve latest events with optional filtering.

**Query Parameters:**
- `limit` (optional) - Number of events to return (1-200, default: 50)
- `event_type` (optional) - Filter by event type (push|pull_request|merge)
- `author` (optional) - Filter by author name

**Response:**
```json
{
  "events": [
    {
      "_id": "642e8b9f4f3b2c1e8a7d6e5f",
      "event_type": "push",
      "author": "testuser",
      "to_branch": "main",
      "timestamp": "2023-04-01T12:34:56.789012",
      "created_at": "2023-04-01T12:34:56.789012",
      "raw_payload": { ... }
    }
  ],
  "count": 1,
  "filters": {
    "limit": 50,
    "event_type": null,
    "author": null
  }
}
```

### GET /api/events/<event_id>

Retrieve a specific event by ID.

**Path Parameters:**
- `event_id` - MongoDB ObjectId of the event

**Response:**
```json
{
  "event": {
    "_id": "642e8b9f4f3b2c1e8a7d6e5f",
    "event_type": "push",
    "author": "testuser",
    "to_branch": "main",
    "timestamp": "2023-04-01T12:34:56.789012",
    "created_at": "2023-04-01T12:34:56.789012",
    "raw_payload": { ... }
  }
}
```

**Status Codes:**
- `200` - Event found
- `404` - Event not found
- `500` - Internal server error

### GET /api/events/types

Get available event types.

**Response:**
```json
{
  "event_types": ["push", "pull_request", "merge"]
}
```

### GET /api/events/authors

Get list of authors who have triggered events.

**Response:**
```json
{
  "authors": [
    {
      "name": "testuser",
      "event_count": 5
    },
    {
      "name": "developer1",
      "event_count": 3
    }
  ]
}
```

### GET /api/stats

Get statistics about events.

**Response:**
```json
{
  "stats": {
    "total_events": 25,
    "latest_event": "2023-04-01T12:34:56.789012",
    "event_types": [
      {
        "type": "push",
        "count": 15
      },
      {
        "type": "pull_request",
        "count": 7
      },
      {
        "type": "merge",
        "count": 3
      }
    ]
  }
}
```

### GET /api/health

Health check for API service.

**Response:**
```json
{
  "status": "healthy",
  "database_connected": true,
  "endpoints": [
    "/events",
    "/events/<event_id>",
    "/events/types",
    "/events/authors",
    "/stats"
  ]
}
```

### GET /webhook/health

Health check for webhook service.

**Response:**
```json
{
  "status": "healthy",
  "database_connected": true,
  "webhook_processor_ready": true
}
```

## Event Types

### Push Events

Triggered when commits are pushed to a repository.

**Format:** `{author} pushed to {to_branch} on {timestamp}`

**Data Structure:**
```json
{
  "event_type": "push",
  "author": "string",
  "to_branch": "string",
  "timestamp": "ISO datetime",
  "created_at": "ISO datetime",
  "raw_payload": "object"
}
```

### Pull Request Events

Triggered when pull requests are opened, updated, or merged.

**Format:** `{author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}`

**Data Structure:**
```json
{
  "event_type": "pull_request",
  "author": "string",
  "from_branch": "string",
  "to_branch": "string",
  "timestamp": "ISO datetime",
  "created_at": "ISO datetime",
  "raw_payload": "object"
}
```

### Merge Events

Triggered when branches are merged (detected from commit messages or PR merges).

**Format:** `{author} merged branch {from_branch} to {to_branch} on {timestamp}`

**Data Structure:**
```json
{
  "event_type": "merge",
  "author": "string",
  "from_branch": "string",
  "to_branch": "string",
  "timestamp": "ISO datetime",
  "created_at": "ISO datetime",
  "raw_payload": "object"
}
```

## Error Responses

All endpoints return consistent error responses:

```json
{
  "error": "Error description",
  "status": "error_code"
}
```

Common error codes:
- `400` - Bad Request (invalid parameters)
- `401` - Unauthorized (invalid signature)
- `404` - Not Found (event not found)
- `500` - Internal Server Error

## Rate Limiting

In production, the following rate limits apply:
- API endpoints: 10 requests per second
- Webhook endpoint: 5 requests per second

## Testing

### Health Check
```bash
curl http://localhost:5000/health
```

### Test Webhook (No Signature)
```bash
curl -X POST http://localhost:5000/webhook/test?event_type=push \
  -H "Content-Type: application/json" \
  -d '{
    "ref": "refs/heads/main",
    "pusher": {"name": "testuser"},
    "commits": [{"message": "Test commit"}]
  }'
```

### Get Events
```bash
curl http://localhost:5000/api/events
curl http://localhost:5000/api/events?limit=10
curl http://localhost:5000/api/events?event_type=push
```

### Get Statistics
```bash
curl http://localhost:5000/api/stats
```

## SDK Examples

### Python
```python
import requests

# Get events
response = requests.get('http://localhost:5000/api/events')
events = response.json()['events']

# Get statistics
response = requests.get('http://localhost:5000/api/stats')
stats = response.json()['stats']

# Test webhook
payload = {
    'ref': 'refs/heads/main',
    'pusher': {'name': 'testuser'},
    'commits': [{'message': 'Test commit'}]
}
response = requests.post('http://localhost:5000/webhook/test?event_type=push', json=payload)
```

### JavaScript
```javascript
// Get events
fetch('http://localhost:5000/api/events')
  .then(response => response.json())
  .then(data => console.log(data.events));

// Test webhook
fetch('http://localhost:5000/webhook/test?event_type=push', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    ref: 'refs/heads/main',
    pusher: { name: 'testuser' },
    commits: [{ message: 'Test commit' }]
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

## WebSocket Support

Currently, WebSocket support is not implemented. For real-time updates, consider polling the `/api/events` endpoint or implementing WebSocket functionality.

## Pagination

The `/api/events` endpoint supports pagination via the `limit` parameter. For cursor-based pagination, future versions may include `cursor` and `has_more` fields.

## Filtering

Events can be filtered by:
- Event type (`event_type` parameter)
- Author (`author` parameter)
- Time range (future implementation)

## Data Validation

All incoming data is validated and sanitized:
- Author names are limited to 100 characters
- Branch names are validated for format
- Timestamps are parsed and normalized
- Sensitive data is filtered from payloads

## Security

- Webhook signature verification using HMAC-SHA256
- Input validation and sanitization
- Rate limiting in production
- CORS configuration
- HTTPS required in production

## Monitoring

Monitor the following metrics:
- Request rate and response times
- Error rates by endpoint
- Database connection status
- Webhook processing success rate

## Support

For issues and questions:
1. Check the application logs
2. Verify webhook configuration
3. Test with the `/webhook/test` endpoint
4. Check GitHub webhook delivery logs
