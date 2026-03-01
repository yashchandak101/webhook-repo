from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum

class EventType(str, Enum):
    PUSH = "push"
    PULL_REQUEST = "pull_request"
    MERGE = "merge"

class EventBase(BaseModel):
    event_type: EventType
    author: str = Field(..., min_length=1, max_length=100)
    timestamp: datetime
    to_branch: Optional[str] = Field(None, max_length=100)
    from_branch: Optional[str] = Field(None, max_length=100)
    
    @validator('author')
    def validate_author(cls, v):
        if not v or not v.strip():
            raise ValueError('Author name cannot be empty')
        return v.strip()
    
    @validator('to_branch', 'from_branch')
    def validate_branch(cls, v):
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError('Branch name cannot be empty')
        return v

class EventCreate(EventBase):
    raw_payload: Dict[str, Any]
    
    @validator('raw_payload')
    def validate_raw_payload(cls, v):
        if not isinstance(v, dict):
            raise ValueError('Raw payload must be a dictionary')
        return v

class EventResponse(EventBase):
    id: str
    created_at: datetime
    raw_payload: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True

class EventSummary(BaseModel):
    event_type: EventType
    author: str
    timestamp: datetime
    to_branch: Optional[str]
    from_branch: Optional[str]
    commit_message: Optional[str] = None
    
    class Config:
        from_attributes = True

class EventStats(BaseModel):
    total_events: int
    event_types: list[Dict[str, Any]]
    latest_event: Optional[datetime]
    authors_count: int
