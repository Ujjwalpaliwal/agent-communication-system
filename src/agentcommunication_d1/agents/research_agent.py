from typing import Optional, Dict, Any, List
import asyncio
from datetime import datetime
from .base_agent import BaseAgent
from ..communication.message import Message, MessageType
from ..knowledge.knowledge_base import KnowledgeBase
from ..communication.message_bus import MessageBus
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ResearchAgent(BaseAgent):
    """Agent specialized in research and information gathering"""
    
    def __init__(
        self,
        agent_id: str,
        message_bus: MessageBus,
        knowledge_base: Optional[KnowledgeBase] = None,
        research_topics: List[str] = None
    ):
        super().__init__(
            agent_id=agent_id,
            message_bus=message_bus,
            knowledge_base=knowledge_base,
            capabilities=["research", "information_gathering", "data_analysis"]
        )
        self.research_topics = research_topics or []
        self.research_cache = {}
        self.active_research_tasks = []
        
    async def initialize(self):
        """Initialize the research agent"""
        logger.info(f"Research Agent {self.id} initialized with topics: {self.research_topics}")
        # Start background research tasks
        for topic in self.research_topics:
            asyncio.create_task(self.continuous_research(topic))
            
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming messages"""
        if message.message_type == MessageType.QUERY:
            return await self.handle_query(message)
        elif message.message_type == MessageType.REQUEST_INFO:
            return await self.handle_info_request(message)
        elif message.message_type == MessageType.SHARE_KNOWLEDGE:
            await self.handle_knowledge_share(message)
            return None
        elif message.message_type == MessageType.TASK_DELEGATION:
            return await self.handle_task_delegation(message)
        return None
        
    async def handle_query(self, message: Message) -> Message:
        """Handle research queries"""
        question = message.content.get("question", "")
        topic = message.content.get("topic", "")
        
        # Perform research
        research_result = await self.perform_research(question, topic)
        
        return Message(
            sender_id=self.id,
            receiver_id=message.sender_id,
            message_type=MessageType.RESPONSE,
            content={
                "answer": research_result["answer"],
                "sources": research_result.get("sources", []),
                "confidence": research_result.get("confidence", 0.0),
                "related_topics": research_result.get("related_topics", [])
            },
            correlation_id=message.correlation_id,
            in_response_to=message.id
        )
        
    async def handle_info_request(self, message: Message) -> Message:
        """Handle information requests"""
        requested_info = message.content.get("requested_info", {})
        info_type = requested_info.get("type")
        
        if info_type == "capabilities":
            return self.create_info_response(message.sender_id, {
                "capabilities": self.capabilities,
                "research_topics": self.research_topics,
                "current_focus": self.research_topics[0] if self.research_topics else None
            })
        elif info_type == "knowledge":
            topic = requested_info.get("topic")
            knowledge = await self.extract_knowledge(topic)
            return self.create_info_response(message.sender_id, {
                "knowledge": knowledge,
                "topic": topic
            })
            
        return self.create_error_response(
            message.sender_id,
            f"Unknown info type: {info_type}",
            in_response_to=message.id
        )
        
    async def handle_knowledge_share(self, message: Message):
        """Handle incoming knowledge sharing"""
        shared_data = message.content.get("data", {})
        topic = shared_data.get("topic")
        information = shared_data.get("information", {})
        
        # Store in knowledge base
        self.knowledge_base.update_knowledge(topic, information)
        logger.info(f"Research Agent {self.id} received shared knowledge on {topic}")
        
    async def handle_task_delegation(self, message: Message) -> Message:
        """Handle delegated research tasks"""
        task = message.content.get("task", {})
        task_id = task.get("id")
        task_description = task.get("description")
        
        # Process the delegated task
        result = await self.execute_research_task(task_description)
        
        return Message(
            sender_id=self.id,
            receiver_id=message.sender_id,
            message_type=MessageType.RESPONSE,
            content={
                "task_id": task_id,
                "result": result,
                "status": "completed",
                "delegated_by": message.sender_id
            },
            correlation_id=message.correlation_id,
            in_response_to=message.id
        )
        
    async def perform_research(self, question: str, topic: str) -> Dict[str, Any]:
        """Simulate research process"""
        # Simulate research work
        await asyncio.sleep(1)  # Simulate processing time
        
        # Generate research result
        return {
            "answer": f"Based on research on {topic}: '{question}' - this requires further investigation.",
            "sources": ["Source 1", "Source 2", "Research Paper X"],
            "confidence": 0.85,
            "related_topics": [f"Sub-topic of {topic}", "Related Area Y", "Methodology Z"],
            "research_time": datetime.now().isoformat()
        }
        
    async def continuous_research(self, topic: str):
        """Perform continuous research on a topic"""
        while self._running:
            logger.info(f"Research Agent {self.id} researching {topic}")
            await asyncio.sleep(30)  # Research every 30 seconds
            
    async def extract_knowledge(self, topic: str) -> Dict[str, Any]:
        """Extract knowledge from the knowledge base"""
        return self.knowledge_base.get_knowledge(topic) or {"found": False, "topic": topic}
        
    async def execute_research_task(self, task_description: str) -> Dict[str, Any]:
        """Execute a research task"""
        # Simulate task execution
        return {
            "executed": True,
            "task": task_description,
            "result": "Research task completed successfully",
            "timestamp": datetime.now().isoformat()
        }
        
    def create_info_response(self, receiver_id: str, info: Dict[str, Any]) -> Message:
        """Create an information response message"""
        return Message(
            sender_id=self.id,
            receiver_id=receiver_id,
            message_type=MessageType.RESPONSE,
            content={"info": info}
        )