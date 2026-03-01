# GitHub Webhook Configuration Guide

## Overview

This guide explains how to configure GitHub webhooks to send events from the `action-repo` to the `webhook-repo` Flask application.

## Prerequisites

1. Flask application running on `webhook-repo`
2. Access to GitHub repository settings
3. Webhook URL accessible from GitHub

## Webhook Configuration

### 1. Repository Settings

Navigate to your GitHub repository (`action-repo`) settings:

1. Go to `https://github.com/your-username/action-repo`
2. Click on `Settings` tab
3. Click on `Webhooks` in the left sidebar
4. Click `Add webhook`

### 2. Webhook Details

Fill in the webhook configuration:

**Payload URL:**
```
http://localhost:5000/webhook/github
```
*(Replace localhost with your actual domain if deployed)*

**Content type:** `application/json`

**Secret:** Use the same value as in your `.env` file:
```
your-webhook-secret
```

### 3. Events to Trigger

Select which events should trigger the webhook:

**Individual events:**
- ✅ `Pushes`
- ✅ `Pull requests`
- ✅ `Pull request merges`

**Or select:**
- ✅ `Send me everything` (for testing)

### 4. Webhook Activation

1. Click `Add webhook`
2. GitHub will send a test ping event
3. Check the webhook delivery log to verify it was received

## Environment Configuration

Update your `.env` file in `webhook-repo`:

```bash
MONGODB_URI=mongodb://localhost:27017/github_webhooks
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
GITHUB_WEBHOOK_SECRET=your-webhook-secret
PORT=5000
```

## Testing the Webhook

### 1. Manual Test

Use curl to test the webhook endpoint:

```bash
curl -X POST http://localhost:5000/webhook/github \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: push" \
  -H "X-Hub-Signature-256: sha256=your-signature" \
  -d '{
    "ref": "refs/heads/main",
    "pusher": {"name": "testuser"},
    "commits": [{"message": "Test commit"}]
  }'
```

### 2. Test Endpoint

Use the test endpoint (no signature required):

```bash
curl -X POST http://localhost:5000/webhook/test?event_type=push \
  -H "Content-Type: application/json" \
  -d '{
    "ref": "refs/heads/main",
    "pusher": {"name": "testuser"},
    "commits": [{"message": "Test commit"}]
  }'
```

### 3. Real GitHub Events

Trigger real events in the `action-repo`:

1. **Push Event:**
   ```bash
   git add .
   git commit -m "Test webhook trigger"
   git push origin main
   ```

2. **Pull Request Event:**
   ```bash
   git checkout -b feature-branch
   # Make changes...
   git push origin feature-branch
   # Create PR on GitHub
   ```

3. **Merge Event:**
   ```bash
   # Merge pull request on GitHub
   # Or use git merge locally
   git merge feature-branch
   git push origin main
   ```

## Event Processing

The webhook processor handles three types of events:

### Push Events
- **Format:** `{author} pushed to {to_branch} on {timestamp}`
- **Source:** GitHub push webhook
- **Data:** Branch name, author, commit info

### Pull Request Events
- **Format:** `{author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}`
- **Source:** GitHub pull request webhook
- **Data:** Source branch, target branch, author

### Merge Events
- **Format:** `{author} merged branch {from_branch} to {to_branch} on {timestamp}`
- **Source:** Detected from push events with merge commits
- **Data:** Merged branch, target branch, author

## Verification

### 1. Health Checks

Check that all services are running:

```bash
curl http://localhost:5000/health
curl http://localhost:5000/api/health
curl http://localhost:5000/webhook/health
```

### 2. Event Retrieval

Check that events are being stored:

```bash
curl http://localhost:5000/api/events
curl http://localhost:5000/api/events?limit=10
curl http://localhost:5000/api/events/types
curl http://localhost:5000/api/stats
```

### 3. Webhook Logs

Check GitHub webhook delivery logs:
1. Go to repository Settings > Webhooks
2. Click on your webhook
3. View recent deliveries
4. Check response status and payload

## Troubleshooting

### Common Issues

1. **401 Invalid Signature**
   - Check webhook secret matches `.env` file
   - Ensure signature header is `X-Hub-Signature-256`

2. **400 Missing Event Type**
   - Ensure `X-GitHub-Event` header is present
   - Check event type is supported

3. **Connection Timeout**
   - Verify webhook URL is accessible
   - Check firewall settings
   - Ensure Flask app is running

4. **Database Connection Failed**
   - Check MongoDB is running
   - Verify connection string in `.env`
   - Application will run in mock mode without MongoDB

### Debug Mode

Enable debug logging:

```bash
export FLASK_ENV=development
python run.py
```

Check logs in `logs/webhook_processor.log`

## Security Considerations

1. **Webhook Secret:** Use a strong, unique secret
2. **HTTPS:** Use HTTPS in production
3. **IP Whitelisting:** Restrict to GitHub IP ranges
4. **Rate Limiting:** Implement rate limiting if needed
5. **Input Validation:** All inputs are validated and sanitized

## Production Deployment

For production deployment:

1. Use HTTPS URL for webhook
2. Set `FLASK_ENV=production`
3. Use production WSGI server (Gunicorn)
4. Configure proper logging
5. Set up monitoring and alerting
6. Use proper database configuration
7. Implement backup and recovery

## Next Steps

After webhook configuration:

1. Test all event types
2. Verify data storage
3. Check API endpoints
4. Monitor webhook deliveries
5. Set up frontend dashboard (if needed)
6. Configure monitoring and alerts
