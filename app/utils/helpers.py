import json
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from hashlib import sha256

logger = logging.getLogger(__name__)

def generate_event_hash(event_data: Dict[str, Any]) -> str:
    """Generate unique hash for event data"""
    try:
        # Create a deterministic string from event data
        hash_data = {
            'event_type': event_data.get('event_type'),
            'author': event_data.get('author'),
            'timestamp': event_data.get('timestamp'),
            'to_branch': event_data.get('to_branch'),
            'from_branch': event_data.get('from_branch')
        }
        
        # Sort keys for consistent hashing
        hash_string = json.dumps(hash_data, sort_keys=True, separators=(',', ':'))
        return sha256(hash_string.encode()).hexdigest()[:16]
    except Exception as e:
        logger.error(f"Error generating event hash: {e}")
        return sha256(str(datetime.utcnow()).encode()).hexdigest()[:16]

def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"

def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate string to specified length"""
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

def extract_commit_message(payload: Dict[str, Any]) -> str:
    """Extract commit message from webhook payload"""
    try:
        if 'commits' in payload and payload['commits']:
            return payload['commits'][0].get('message', 'No message')
        elif 'pull_request' in payload:
            pr = payload['pull_request']
            return pr.get('title', 'No title')
        return 'No message available'
    except Exception as e:
        logger.error(f"Error extracting commit message: {e}")
        return 'Error extracting message'

def get_event_summary(event_data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a summary of event data"""
    try:
        summary = {
            'event_type': event_data.get('event_type', 'unknown'),
            'author': event_data.get('author', 'unknown'),
            'timestamp': event_data.get('timestamp'),
            'branches': {}
        }
        
        if event_data.get('to_branch'):
            summary['branches']['to'] = event_data['to_branch']
        
        if event_data.get('from_branch'):
            summary['branches']['from'] = event_data['from_branch']
        
        # Add commit message if available
        if 'raw_payload' in event_data:
            summary['commit_message'] = truncate_string(
                extract_commit_message(event_data['raw_payload']),
                100
            )
        
        return summary
    except Exception as e:
        logger.error(f"Error generating event summary: {e}")
        return {'error': 'Failed to generate summary'}

def filter_sensitive_data(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Filter out sensitive data from webhook payload"""
    try:
        if not isinstance(payload, dict):
            return payload
        
        # List of sensitive keys to remove
        sensitive_keys = [
            'token', 'password', 'secret', 'key', 'auth',
            'signature', 'credential', 'private'
        ]
        
        filtered_payload = {}
        for key, value in payload.items():
            # Check if key contains sensitive information
            key_lower = key.lower()
            if any(sensitive in key_lower for sensitive in sensitive_keys):
                filtered_payload[key] = '[FILTERED]'
            elif isinstance(value, dict):
                filtered_payload[key] = filter_sensitive_data(value)
            elif isinstance(value, list):
                filtered_payload[key] = [
                    filter_sensitive_data(item) if isinstance(item, dict) else item
                    for item in value
                ]
            else:
                filtered_payload[key] = value
        
        return filtered_payload
    except Exception as e:
        logger.error(f"Error filtering sensitive data: {e}")
        return {'error': 'Failed to filter data'}

def parse_github_timestamp(timestamp: str) -> Optional[datetime]:
    """Parse GitHub timestamp format"""
    try:
        # GitHub uses ISO 8601 format: 2023-04-01T12:34:56Z
        if timestamp.endswith('Z'):
            timestamp = timestamp[:-1] + '+00:00'
        return datetime.fromisoformat(timestamp)
    except Exception as e:
        logger.error(f"Error parsing GitHub timestamp: {e}")
        return None

def calculate_time_diff(timestamp1: str, timestamp2: str) -> Optional[str]:
    """Calculate time difference between two timestamps"""
    try:
        dt1 = parse_github_timestamp(timestamp1)
        dt2 = parse_github_timestamp(timestamp2)
        
        if dt1 and dt2:
            diff = abs(dt2 - dt1)
            seconds = diff.total_seconds()
            
            if seconds < 60:
                return f"{int(seconds)} seconds"
            elif seconds < 3600:
                return f"{int(seconds // 60)} minutes"
            elif seconds < 86400:
                return f"{int(seconds // 3600)} hours"
            else:
                return f"{int(seconds // 86400)} days"
    except Exception as e:
        logger.error(f"Error calculating time difference: {e}")
    
    return None

def get_client_ip(request) -> str:
    """Get client IP address from request"""
    try:
        # Check for forwarded IP
        if request.headers.get('X-Forwarded-For'):
            return request.headers.get('X-Forwarded-For').split(',')[0].strip()
        elif request.headers.get('X-Real-IP'):
            return request.headers.get('X-Real-IP')
        else:
            return request.remote_addr
    except Exception as e:
        logger.error(f"Error getting client IP: {e}")
        return 'unknown'

def create_response(status: str, message: str, data: Any = None, error: str = None) -> Dict[str, Any]:
    """Create standardized API response"""
    response = {
        'status': status,
        'message': message,
        'timestamp': datetime.utcnow().isoformat()
    }
    
    if data is not None:
        response['data'] = data
    
    if error:
        response['error'] = error
    
    return response

def log_request_info(request, event_type: str = None):
    """Log request information"""
    try:
        log_data = {
            'method': request.method,
            'url': request.url,
            'client_ip': get_client_ip(request),
            'user_agent': request.headers.get('User-Agent', 'unknown'),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        if event_type:
            log_data['event_type'] = event_type
        
        logger.info(f"Request info: {json.dumps(log_data)}")
    except Exception as e:
        logger.error(f"Error logging request info: {e}")

def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """Safely load JSON string"""
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError) as e:
        logger.error(f"Error parsing JSON: {e}")
        return default

def safe_json_dumps(obj: Any, default: str = '{}') -> str:
    """Safely dump object to JSON string"""
    try:
        return json.dumps(obj, default=str)
    except (TypeError, ValueError) as e:
        logger.error(f"Error serializing to JSON: {e}")
        return default
