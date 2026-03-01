from datetime import datetime
import hashlib
import hmac

class WebhookProcessor:
    def __init__(self, db_service, webhook_secret):
        self.db = db_service
        self.webhook_secret = webhook_secret
    
    def verify_signature(self, payload, signature):
        """Verify GitHub webhook signature"""
        if not signature:
            return False
        
        expected_signature = 'sha256=' + hmac.new(
            self.webhook_secret.encode('utf-8'),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected_signature)
    
    def process_webhook(self, event_type, payload):
        """Process incoming webhook based on event type"""
        processors = {
            'push': self._process_push,
            'pull_request': self._process_pull_request,
        }
        
        # Handle merge as a special case of push
        if event_type == 'push' and 'forced' in payload and not payload['forced']:
            # This might be a merge, check if it has a merge commit
            if len(payload.get('commits', [])) > 0:
                commit_message = payload['commits'][0].get('message', '').lower()
                if 'merge' in commit_message:
                    return self._process_merge(payload)
        
        processor = processors.get(event_type)
        if processor:
            return processor(payload)
        return None
    
    def _process_push(self, payload):
        """Process push event"""
        return {
            'event_type': 'push',
            'author': payload['pusher']['name'],
            'to_branch': payload['ref'].replace('refs/heads/', ''),
            'timestamp': datetime.utcnow().isoformat(),
            'raw_payload': payload
        }
    
    def _process_pull_request(self, payload):
        """Process pull request event"""
        action = payload.get('action')
        if action not in ['opened', 'synchronize', 'closed']:
            return None  # Only process specific PR actions
            
        return {
            'event_type': 'pull_request',
            'author': payload['pull_request']['user']['login'],
            'from_branch': payload['pull_request']['head']['ref'],
            'to_branch': payload['pull_request']['base']['ref'],
            'timestamp': datetime.utcnow().isoformat(),
            'raw_payload': payload
        }
    
    def _process_merge(self, payload):
        """Process merge event"""
        # For merge events, we need to extract branch info from the push payload
        return {
            'event_type': 'merge',
            'author': payload['pusher']['name'],
            'from_branch': 'feature',  # This would need more sophisticated detection
            'to_branch': payload['ref'].replace('refs/heads/', ''),
            'timestamp': datetime.utcnow().isoformat(),
            'raw_payload': payload
        }
