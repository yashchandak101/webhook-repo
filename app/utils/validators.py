import re
import logging
from datetime import datetime
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

def validate_github_webhook_payload(payload: Dict[str, Any]) -> bool:
    """Validate basic structure of GitHub webhook payload"""
    try:
        if not isinstance(payload, dict):
            return False
        
        # Check for required fields based on event type
        if 'ref' in payload:
            # Push event validation
            if 'pusher' not in payload or 'name' not in payload['pusher']:
                return False
        elif 'pull_request' in payload:
            # Pull request event validation
            pr = payload['pull_request']
            if 'user' not in pr or 'login' not in pr['user']:
                return False
            if 'head' not in pr or 'ref' not in pr['head']:
                return False
            if 'base' not in pr or 'ref' not in pr['base']:
                return False
        
        return True
    except Exception as e:
        logger.error(f"Error validating webhook payload: {e}")
        return False

def sanitize_branch_name(branch: str) -> str:
    """Sanitize and validate branch name"""
    if not branch:
        return 'unknown'
    
    # Remove refs/heads/ prefix if present
    if branch.startswith('refs/heads/'):
        branch = branch.replace('refs/heads/', '')
    
    # Basic validation - allow alphanumeric, hyphens, underscores, and slashes
    if not re.match(r'^[a-zA-Z0-9_\-/]+$', branch):
        return 'invalid'
    
    return branch

def sanitize_author_name(author: str) -> str:
    """Sanitize and validate author name"""
    if not author:
        return 'unknown'
    
    # Remove HTML tags and special characters
    author = re.sub(r'<[^>]+>', '', author)
    author = re.sub(r'[^\w\s\-\.@]', '', author)
    
    # Trim whitespace
    author = author.strip()
    
    if not author or len(author) > 100:
        return 'unknown'
    
    return author

def validate_event_type(event_type: str) -> bool:
    """Validate event type"""
    valid_types = ['push', 'pull_request', 'merge']
    return event_type in valid_types

def validate_timestamp(timestamp: str) -> bool:
    """Validate timestamp format"""
    try:
        datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return True
    except (ValueError, AttributeError):
        return False

def format_timestamp(timestamp: Optional[str]) -> str:
    """Format timestamp to ISO format"""
    if not timestamp:
        return datetime.utcnow().isoformat()
    
    try:
        # Try to parse existing timestamp
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.isoformat()
    except (ValueError, AttributeError):
        # If parsing fails, return current time
        return datetime.utcnow().isoformat()

def validate_event_data(event_data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and sanitize event data"""
    try:
        validated_data = event_data.copy()
        
        # Validate event type
        if 'event_type' in validated_data:
            if not validate_event_type(validated_data['event_type']):
                raise ValidationError(f"Invalid event type: {validated_data['event_type']}")
        
        # Sanitize author name
        if 'author' in validated_data:
            validated_data['author'] = sanitize_author_name(validated_data['author'])
        
        # Sanitize branch names
        if 'to_branch' in validated_data:
            validated_data['to_branch'] = sanitize_branch_name(validated_data['to_branch'])
        
        if 'from_branch' in validated_data:
            validated_data['from_branch'] = sanitize_branch_name(validated_data['from_branch'])
        
        # Format timestamp
        if 'timestamp' in validated_data:
            validated_data['timestamp'] = format_timestamp(validated_data['timestamp'])
        
        return validated_data
    except Exception as e:
        logger.error(f"Error validating event data: {e}")
        raise ValidationError(f"Validation failed: {str(e)}")

def validate_pagination_params(limit: int, offset: int = 0) -> tuple[int, int]:
    """Validate pagination parameters"""
    # Validate limit
    if limit < 1:
        limit = 10
    elif limit > 200:
        limit = 200
    
    # Validate offset
    if offset < 0:
        offset = 0
    
    return limit, offset

def validate_object_id(object_id: str) -> bool:
    """Validate MongoDB ObjectId format"""
    if not object_id:
        return False
    
    # Basic ObjectId validation (24-character hex string)
    return bool(re.match(r'^[a-fA-F0-9]{24}$', object_id))

def extract_repo_info(payload: Dict[str, Any]) -> Dict[str, str]:
    """Extract repository information from webhook payload"""
    repo_info = {}
    
    try:
        if 'repository' in payload:
            repo = payload['repository']
            repo_info['repo_name'] = repo.get('name', 'unknown')
            repo_info['repo_full_name'] = repo.get('full_name', 'unknown')
            repo_info['repo_url'] = repo.get('html_url', '')
        
        return repo_info
    except Exception as e:
        logger.error(f"Error extracting repo info: {e}")
        return {'repo_name': 'unknown', 'repo_full_name': 'unknown', 'repo_url': ''}

def log_validation_error(error: ValidationError, context: str = ""):
    """Log validation error with context"""
    logger.error(f"Validation error {context}: {str(error)}")

def is_safe_string(s: str, max_length: int = 255) -> bool:
    """Check if string is safe for storage"""
    if not isinstance(s, str):
        return False
    
    if len(s) > max_length:
        return False
    
    # Check for potentially dangerous characters
    dangerous_chars = ['<', '>', '&', '"', "'", '\x00', '\n', '\r']
    return not any(char in s for char in dangerous_chars)
