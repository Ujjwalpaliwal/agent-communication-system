import asyncio
from typing import Dict,List,Optional,Set,Callable,Any
from collections import defaultdict
from .message import Message, MessageType, MessagePriority
from ..utils.logger import get_logger

logger =get_logger(__name__)

class MessageBus:
    """Central Message bus for central communication"""
    def __init__(self):
        self.subscribers: Dict[str, Set[str]] = defaultdict(set)  # agent_id -> set of message_types
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.history: List[Message] = []
        self.callbacks: Dict[str, List[Callable]] = defaultdict(list)
        self.active_agents: Set[str] = set()
        self.running = False
        self._lock = asyncio.Lock()
    async def start(self):
        """start the message bus"""
        self.running=True
        asyncio.create_task(self._process_messages())
        logger.info("Message bus started")
    async def stop(self):
        """stop the bus"""
        self.running=False
        logger.info("Message bus stopped")
    async def publish(self, message: Message):
        """Publish a message to the bus"""
        await self.message_queue.put(message)
        self.history.append(message)
        logger.debug(f"Message {message.id} published from {message.sender_id}")
    async def _process_messages(self):
        """Process messages from the queue"""
        while self.running:
            try:
                message = await self.message_queue.get()
                await self._deliver_message(message)
                self.message_queue.task_done()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    async def _deliver_message(self, message: Message):
        """Deliver message to appropriate subscribers"""
        if message.receiver_id:
            # Direct message
            if message.receiver_id in self.active_agents:
                await self._trigger_callbacks(message.receiver_id, message)
        else:
            # Broadcast - deliver to all active agents except sender
            for agent_id in self.active_agents:
                if agent_id != message.sender_id:
                    if self._is_subscribed(agent_id, message.message_type):
                        await self._trigger_callbacks(agent_id, message)
    def _is_subscribed(self, agent_id: str, message_type: MessageType) -> bool:
        """Check if agent is subscribed to message type"""
        return (agent_id in self.subscribers and 
                message_type.value in self.subscribers[agent_id])
                
    async def _trigger_callbacks(self, agent_id: str, message: Message):
        """Trigger callbacks for an agent"""
        if agent_id in self.callbacks:
            for callback in self.callbacks[agent_id]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(message)
                    else:
                        callback(message)
                except Exception as e:
                    logger.error(f"Error in callback for {agent_id}: {e}")

    async def subscribe(self, agent_id: str, message_types: List[MessageType]):
        """Subscribe an agent to message types"""
        for msg_type in message_types:
            self.subscribers[agent_id].add(msg_type.value)
        logger.info(f"Agent {agent_id} subscribed to {[t.value for t in message_types]}")
        
    def unsubscribe(self, agent_id: str, message_types: Optional[List[MessageType]] = None):
        """Unsubscribe an agent from message types"""
        if message_types is None:
            self.subscribers[agent_id].clear()
        else:
            for msg_type in message_types:
                self.subscribers[agent_id].discard(msg_type.value)
        logger.info(f"Agent {agent_id} unsubscribed")
    def register_callback(self, agent_id: str, callback: Callable):
        """Register a callback for an agent"""
        self.callbacks[agent_id].append(callback)
        
    async def register_agent(self, agent_id: str):
        """Register an agent with the message bus"""
        async with self._lock:
            self.active_agents.add(agent_id)
            logger.info(f"Agent {agent_id} registered with message bus")
            
    async def deregister_agent(self, agent_id: str):
        """Deregister an agent from the message bus"""
        async with self._lock:
            self.active_agents.discard(agent_id)
            self.subscribers.pop(agent_id, None)
            self.callbacks.pop(agent_id, None)
            logger.info(f"Agent {agent_id} deregistered from message bus")
    def get_message_history(self, agent_id: Optional[str] = None) -> List[Message]:
        """Get message history for an agent or all messages"""
        if agent_id:
            return [msg for msg in self.history 
                    if msg.sender_id == agent_id or msg.receiver_id == agent_id]
        return self.history.copy()         
        
