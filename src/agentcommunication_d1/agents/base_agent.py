from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List, Set
import asyncio
import uuid
from datetime import datetime
from ..communication.message import Message, MessageType, MessagePriority
from ..communication.message_bus import MessageBus
from ..knowledge.knowledge_base import KnowledgeBase
from ..utils.logger import get_logger

logger = get_logger(__name__)


class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(
        self,
        agent_id: str,
        message_bus: MessageBus,
        knowledge_base: Optional[KnowledgeBase] = None,
        capabilities: Optional[List[str]] = None
    ):
        self.id = agent_id
        self.message_bus = message_bus
        self.knowledge_base = knowledge_base or KnowledgeBase()
        self.capabilities = capabilities or []
        self.subscribed_topics: Set[str] = set()
        self.is_active = False
        self.messages_sent = 0
        self.messages_received = 0
        self.start_time = datetime.now()
        self._running = False
        self._task: Optional[asyncio.Task] = None
        
    @abstractmethod
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming message and return response"""
        pass
    
    @abstractmethod
    async def initialize(self):
        """Initialize agent with any setup"""
        pass
    
    async def start(self):
        """Start the agent"""
        if self._running:
            return
            
        self._running = True
        await self.message_bus.register_agent(self.id)
        await self.message_bus.subscribe(
            self.id, 
            self.get_subscription_types()
        )
        self.message_bus.register_callback(self.id, self.handle_message)
        await self.initialize()
        self.is_active = True
        logger.info(f"Agent {self.id} started with capabilities: {self.capabilities}")
        
    async def stop(self):
        """Stop the agent"""
        self._running = False
        if self._task:
            self._task.cancel()
        self.is_active = False
        await self.message_bus.deregister_agent(self.id)
        logger.info(f"Agent {self.id} stopped")
        
    async def handle_message(self, message: Message):
        """Handle incoming message"""
        self.messages_received += 1
        logger.debug(f"Agent {self.id} received message {message.id} from {message.sender_id}")
        
        try:
            response = await self.process_message(message)
            if response:
                response.in_response_to = message.id
                response.sender_id = self.id
                if not response.receiver_id:
                    response.receiver_id = message.sender_id
                await self.message_bus.publish(response)
                self.messages_sent += 1
                logger.info(f"Agent {self.id} sent response {response.id} to {response.receiver_id}")
        except Exception as e:
            logger.error(f"Agent {self.id} error processing message: {e}")
            error_response = self.create_error_response(
                message.sender_id,
                str(e),
                in_response_to=message.id
            )
            await self.message_bus.publish(error_response)
            self.messages_sent += 1
            
    async def send_message(
        self,
        content: Dict[str, Any],
        receiver_id: Optional[str] = None,
        message_type: MessageType = MessageType.QUERY,
        priority: MessagePriority = MessagePriority.MEDIUM,
        correlation_id: Optional[str] = None,
        in_response_to: Optional[uuid.UUID] = None
    ) -> Message:
        """Send a message through the message bus"""
        message = Message(
            sender_id=self.id,
            receiver_id=receiver_id,
            message_type=message_type,
            content=content,
            priority=priority,
            correlation_id=correlation_id or str(uuid.uuid4()),
            in_response_to=in_response_to,
            metadata={
                "timestamp": datetime.now().isoformat(),
                "sender_capabilities": self.capabilities
            }
        )
        await self.message_bus.publish(message)
        self.messages_sent += 1
        logger.info(f"Agent {self.id} sent message {message.id} to {receiver_id or 'broadcast'}")
        return message
        
    def create_error_response(
        self,
        receiver_id: str,
        error_message: str,
        in_response_to: Optional[uuid.UUID] = None
    ) -> Message:
        """Create an error response message"""
        return Message(
            sender_id=self.id,
            receiver_id=receiver_id,
            message_type=MessageType.ERROR,
            content={"error": error_message},
            priority=MessagePriority.HIGH,
            in_response_to=in_response_to
        )
        
    def get_subscription_types(self) -> List[MessageType]:
        """Get message types this agent subscribes to"""
        return [
            MessageType.QUERY,
            MessageType.REQUEST_INFO,
            MessageType.SHARE_KNOWLEDGE,
            MessageType.TASK_DELEGATION
        ]
        
    def get_status(self) -> Dict[str, Any]:
        """Get current status of the agent"""
        return {
            "id": self.id,
            "is_active": self.is_active,
            "capabilities": self.capabilities,
            "messages_sent": self.messages_sent,
            "messages_received": self.messages_received,
            "uptime": (datetime.now() - self.start_time).total_seconds(),
            "subscribed_topics": list(self.subscribed_topics)
        }