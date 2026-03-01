# GitHub Webhook Processor - Testing Guide

## Overview

This guide provides comprehensive testing procedures for the GitHub Webhook Processor application, including unit tests, integration tests, and end-to-end testing.

## Prerequisites

- Python 3.8+ installed
- Virtual environment set up
- Dependencies installed (`pip install -r requirements.txt`)
- MongoDB running (optional - application works in mock mode)

## Test Structure

```
webhook-repo/
├── test_app.py              # Basic functionality tests
├── test_api.py              # API endpoint tests
├── end-to-end-test.py       # Complete workflow tests
├── simple_test.py           # Quick validation test
└── tests/                   # Additional test files (if created)
```

## Running Tests

### Quick Test
```bash
source venv/bin/activate
python simple_test.py
```

### Basic Functionality Tests
```bash
source venv/bin/activate
python test_app.py
```

### API Endpoint Tests
```bash
source venv/bin/activate
python test_api.py
```

### End-to-End Tests
```bash
source venv/bin/activate
python end-to-end-test.py
```

## Test Categories

### 1. Unit Tests

#### Database Service Tests
- Connection handling
- Event insertion
- Event retrieval
- Mock mode functionality

#### Webhook Processor Tests
- Event type detection
- Push event processing
- Pull request event processing
- Merge event detection
- Signature verification

#### Utility Function Tests
- Data validation
- String sanitization
- Timestamp formatting
- Error handling

### 2. Integration Tests

#### API Endpoint Tests
- Health checks
- Event retrieval
- Statistics generation
- Error handling

#### Webhook Endpoint Tests
- Event reception
- Signature verification
- Payload validation
- Response formatting

### 3. End-to-End Tests

#### Complete Workflow Tests
- Push event workflow
- Pull request workflow
- Merge event workflow
- Data storage and retrieval
- API functionality

#### Error Scenario Tests
- Invalid event types
- Missing required fields
- Malformed payloads
- Network errors

## Manual Testing

### Health Check
```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
  "status": "healthy",
  "message": "Webhook processor is running"
}
```

### Test Webhook Endpoint
```bash
curl -X POST http://localhost:5000/webhook/test?event_type=push \
  -H "Content-Type: application/json" \
  -d '{
    "ref": "refs/heads/main",
    "pusher": {"name": "testuser"},
    "commits": [{"message": "Test commit"}]
  }'
```

### Test API Endpoints
```bash
# Get events
curl http://localhost:5000/api/events

# Get statistics
curl http://localhost:5000/api/stats

# Get event types
curl http://localhost:5000/api/events/types
```

### Test Real GitHub Webhook
1. Configure webhook in GitHub repository
2. Push code to trigger webhook
3. Check event storage via API
4. Verify webhook processing logs

## Test Data

### Push Event Payload
```json
{
  "ref": "refs/heads/main",
  "pusher": {"name": "testuser"},
  "repository": {
    "name": "test-repo",
    "full_name": "user/test-repo"
  },
  "commits": [
    {
      "id": "abc123",
      "message": "Test commit",
      "author": {"name": "testuser"},
      "timestamp": "2023-04-01T10:30:00Z"
    }
  ]
}
```

### Pull Request Event Payload
```json
{
  "action": "opened",
  "pull_request": {
    "number": 42,
    "title": "Test PR",
    "user": {"login": "testuser"},
    "head": {"ref": "feature-branch"},
    "base": {"ref": "main"}
  }
}
```

### Merge Event Payload
```json
{
  "ref": "refs/heads/main",
  "pusher": {"name": "testuser"},
  "commits": [
    {
      "message": "Merge branch feature-branch into main",
      "author": {"name": "testuser"}
    }
  ]
}
```

## Performance Testing

### Load Testing
```bash
# Install Apache Bench
sudo apt-get install apache2-utils

# Test webhook endpoint
ab -n 1000 -c 10 -p test_payload.json -T application/json \
   http://localhost:5000/webhook/test?event_type=push

# Test API endpoint
ab -n 1000 -c 10 http://localhost:5000/api/events
```

### Response Time Testing
```bash
# Measure response times
time curl http://localhost:5000/api/events
time curl -X POST http://localhost:5000/webhook/test?event_type=push \
  -H "Content-Type: application/json" \
  -d '{"ref": "refs/heads/main", "pusher": {"name": "testuser"}}'
```

## Security Testing

### Signature Verification Test
```bash
# Generate test signature
echo -n "test payload" | openssl dgst -sha256 -hmac "your-secret"

# Test with invalid signature
curl -X POST http://localhost:5000/webhook/github \
  -H "Content-Type: application/json" \
  -H "X-GitHub-Event: push" \
  -H "X-Hub-Signature-256: sha256=invalid_signature" \
  -d '{"ref": "refs/heads/main", "pusher": {"name": "testuser"}}'
```

### Input Validation Test
```bash
# Test with malformed JSON
curl -X POST http://localhost:5000/webhook/test \
  -H "Content-Type: application/json" \
  -d 'invalid json'

# Test with missing fields
curl -X POST http://localhost:5000/webhook/test?event_type=push \
  -H "Content-Type: application/json" \
  -d '{}'
```

## Database Testing

### With MongoDB
```bash
# Start MongoDB
sudo systemctl start mongod

# Set environment variable
export MONGODB_URI=mongodb://localhost:27017/github_webhooks

# Run tests
python test_app.py
```

### Mock Mode Testing
```bash
# Unset MongoDB URI to force mock mode
unset MONGODB_URI

# Run tests
python test_app.py
```

## Continuous Integration

### GitHub Actions Example
```yaml
name: Test Webhook Processor

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    
    - name: Install dependencies
      run: |
        python -m venv venv
        source venv/bin/activate
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        source venv/bin/activate
        python test_app.py
        python test_api.py
        python end-to-end-test.py
```

## Test Results Interpretation

### Success Indicators
- All tests pass without errors
- API endpoints return correct status codes
- Events are processed and stored correctly
- Error handling works as expected

### Failure Indicators
- Test exit code non-zero
- API returns 500 errors
- Events not stored in database
- Signature verification failures

### Performance Metrics
- Response time < 100ms for API calls
- Webhook processing < 50ms
- Memory usage stable
- No memory leaks

## Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Check virtual environment
   source venv/bin/activate
   python -c "import app; print('OK')"
   ```

2. **Database Connection Issues**
   ```bash
   # Check MongoDB status
   sudo systemctl status mongod
   
   # Test connection
   python -c "
   from pymongo import MongoClient
   client = MongoClient('mongodb://localhost:27017')
   print('Connected:', client.server_info())
   "
   ```

3. **Port Conflicts**
   ```bash
   # Check port usage
   netstat -tulpn | grep :5000
   
   # Kill process if needed
   sudo kill -9 <PID>
   ```

4. **Permission Issues**
   ```bash
   # Check file permissions
   ls -la logs/
   
   # Fix permissions
   chmod 755 logs/
   ```

### Debug Mode
```bash
export FLASK_ENV=development
export FLASK_DEBUG=1
python run.py
```

### Log Analysis
```bash
# View application logs
tail -f logs/webhook_processor.log

# View error logs
tail -f logs/webhook_errors.log

# View access logs (production)
tail -f logs/access.log
```

## Test Coverage

### Current Coverage
- ✅ Webhook processing (push, PR, merge)
- ✅ API endpoints (all)
- ✅ Database operations
- ✅ Error handling
- ✅ Input validation
- ✅ Signature verification

### Areas for Improvement
- Load testing
- Security penetration testing
- Browser compatibility testing
- Mobile API testing
- Performance benchmarking

## Best Practices

1. **Test Isolation**: Each test should be independent
2. **Mock External Dependencies**: Use mocks for external services
3. **Clean Test Data**: Reset database between tests
4. **Comprehensive Coverage**: Test happy path and edge cases
5. **Automated Testing**: Integrate with CI/CD pipeline
6. **Regular Testing**: Run tests before each deployment
7. **Performance Monitoring**: Track test execution times
8. **Documentation**: Keep test documentation updated

## Reporting

### Test Report Format
```
Test Suite: GitHub Webhook Processor
Date: 2023-04-01
Environment: Development

Results:
- Total Tests: 45
- Passed: 45
- Failed: 0
- Success Rate: 100%

Performance:
- Average Response Time: 45ms
- Memory Usage: 128MB
- CPU Usage: 15%

Issues Found: None
Recommendations: Ready for production
```

### Test Metrics to Track
- Test execution time
- Memory usage during tests
- Database query performance
- API response times
- Error rates
- Coverage percentage
