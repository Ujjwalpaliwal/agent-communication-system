from enum import Enum
from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
import uuid

class MessageType(Enum):
    QUERY = "query"
    RESPONSE = "response"
    BROADCAST = "broadcast"
    ACKNOWLEDGMENT = "acknowledgment"
    ERROR = "error"
    UPDATE = "update"
    REQUEST_INFO = "request_info"
    SHARE_KNOWLEDGE = "share_knowledge"
    TASK_DELEGATION = "task_delegation"

class MessagePriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class Message(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "sender_id": "agent_001",
                "receiver_id": "agent_002",
                "message_type": "query",
                "content": {"question": "What is the current status?"},
                "priority": "high"
            }
        }
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    sender_id: str
    receiver_id: Optional[str] = None  # None for broadcast
    message_type: MessageType
    content: Dict[str, Any]
    priority: MessagePriority = MessagePriority.MEDIUM
    timestamp: datetime = Field(default_factory=datetime.now)
    correlation_id: Optional[str] = None
    in_response_to: Optional[uuid.UUID] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
