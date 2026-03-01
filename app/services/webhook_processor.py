from datetime import datetime
import hashlib
import hmac
import logging
import re

logger = logging.getLogger(__name__)

class WebhookProcessor:
    def __init__(self, db_service, webhook_secret):
        self.db = db_service
        self.webhook_secret = webhook_secret
    
    def verify_signature(self, payload, signature):
        """Verify GitHub webhook signature"""
        if not signature:
            logger.warning("No signature provided")
            return False
        
        try:
            expected_signature = 'sha256=' + hmac.new(
                self.webhook_secret.encode('utf-8'),
                payload,
                hashlib.sha256
            ).hexdigest()
            
            is_valid = hmac.compare_digest(signature, expected_signature)
            if not is_valid:
                logger.warning("Invalid webhook signature")
            return is_valid
        except Exception as e:
            logger.error(f"Error verifying signature: {e}")
            return False
    
    def process_webhook(self, event_type, payload):
        """Process incoming webhook based on event type"""
        try:
            logger.info(f"Processing {event_type} event")
            
            processors = {
                'push': self._process_push,
                'pull_request': self._process_pull_request,
            }
            
            # Handle merge events - GitHub sends them as push events
            if event_type == 'push':
                merge_event = self._detect_merge_event(payload)
                if merge_event:
                    return merge_event
            
            processor = processors.get(event_type)
            if processor:
                return processor(payload)
            
            logger.warning(f"Unsupported event type: {event_type}")
            return None
        except Exception as e:
            logger.error(f"Error processing webhook: {e}")
            return None
    
    def _detect_merge_event(self, payload):
        """Detect if a push event is actually a merge"""
        try:
            commits = payload.get('commits', [])
            if len(commits) == 1:
                commit = commits[0]
                commit_message = commit.get('message', '').lower()
                
                # Check for merge patterns
                merge_patterns = [
                    r'merge branch \w+ into \w+',
                    r'merge pull request #\d+',
                    r'merge remote-tracking branch \w+',
                ]
                
                for pattern in merge_patterns:
                    if re.search(pattern, commit_message):
                        # Extract branch information from commit message
                        from_match = re.search(r'merge branch (\w+)', commit_message)
                        to_branch = payload['ref'].replace('refs/heads/', '')
                        from_branch = from_match.group(1) if from_match else 'unknown'
                        
                        return {
                            'event_type': 'merge',
                            'author': payload['pusher']['name'],
                            'from_branch': from_branch,
                            'to_branch': to_branch,
                            'timestamp': datetime.utcnow().isoformat(),
                            'raw_payload': payload
                        }
        except Exception as e:
            logger.error(f"Error detecting merge event: {e}")
        
        return None
    
    def _process_push(self, payload):
        """Process push event"""
        try:
            # Skip if this is a tag creation
            if payload.get('ref', '').startswith('refs/tags/'):
                return None
            
            return {
                'event_type': 'push',
                'author': payload['pusher']['name'],
                'to_branch': payload['ref'].replace('refs/heads/', ''),
                'timestamp': datetime.utcnow().isoformat(),
                'raw_payload': payload
            }
        except Exception as e:
            logger.error(f"Error processing push event: {e}")
            return None
    
    def _process_pull_request(self, payload):
        """Process pull request event"""
        try:
            action = payload.get('action')
            
            # Process specific PR actions
            valid_actions = ['opened', 'synchronize', 'closed', 'reopened']
            if action not in valid_actions:
                return None
            
            # For closed PRs, check if they were merged
            if action == 'closed' and payload.get('pull_request', {}).get('merged'):
                # This is a merged PR, treat as merge event
                return {
                    'event_type': 'merge',
                    'author': payload['pull_request']['user']['login'],
                    'from_branch': payload['pull_request']['head']['ref'],
                    'to_branch': payload['pull_request']['base']['ref'],
                    'timestamp': datetime.utcnow().isoformat(),
                    'raw_payload': payload
                }
            
            return {
                'event_type': 'pull_request',
                'author': payload['pull_request']['user']['login'],
                'from_branch': payload['pull_request']['head']['ref'],
                'to_branch': payload['pull_request']['base']['ref'],
                'timestamp': datetime.utcnow().isoformat(),
                'raw_payload': payload
            }
        except Exception as e:
            logger.error(f"Error processing pull request event: {e}")
            return None
    
    def format_event_message(self, event_data):
        """Format event data into human-readable message"""
        if not event_data:
            return "Unknown event"
        
        event_type = event_data.get('event_type')
        author = event_data.get('author', 'Unknown')
        timestamp = event_data.get('timestamp', '')
        
        if event_type == 'push':
            to_branch = event_data.get('to_branch', 'unknown')
            return f"{author} pushed to {to_branch} on {timestamp}"
        elif event_type == 'pull_request':
            from_branch = event_data.get('from_branch', 'unknown')
            to_branch = event_data.get('to_branch', 'unknown')
            return f"{author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}"
        elif event_type == 'merge':
            from_branch = event_data.get('from_branch', 'unknown')
            to_branch = event_data.get('to_branch', 'unknown')
            return f"{author} merged branch {from_branch} to {to_branch} on {timestamp}"
        else:
            return f"{author} performed {event_type} on {timestamp}"
