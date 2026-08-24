import pytest
import pytest_asyncio
import asyncio
from unittest.mock import Mock, AsyncMock
from agentcommunication_d1.agents.research_agent import ResearchAgent
from agentcommunication_d1.agents.analysis_agent import AnalysisAgent
from agentcommunication_d1.communication.message_bus import MessageBus
from agentcommunication_d1.communication.message import Message, MessageType


@pytest_asyncio.fixture
async def message_bus():
    bus = MessageBus()
    await bus.start()
    yield bus
    await bus.stop()


@pytest.mark.asyncio
async def test_research_agent_initialization(message_bus):
    """Test research agent initialization"""
    agent = ResearchAgent(
        agent_id="test_research_001",
        message_bus=message_bus,
        research_topics=["AI", "Machine Learning"]
    )
    
    await agent.start()
    assert agent.is_active
    assert "research" in agent.capabilities
    assert len(agent.research_topics) == 2
    await agent.stop()


@pytest.mark.asyncio
async def test_analysis_agent_initialization(message_bus):
    """Test analysis agent initialization"""
    agent = AnalysisAgent(
        agent_id="test_analysis_001",
        message_bus=message_bus,
        analysis_domains=["data", "patterns"]
    )
    
    await agent.start()
    assert agent.is_active
    assert "analysis" in agent.capabilities
    await agent.stop()


@pytest.mark.asyncio
async def test_agent_communication(message_bus):
    """Test communication between agents"""
    research_agent = ResearchAgent(
        agent_id="test_research",
        message_bus=message_bus
    )
    analysis_agent = AnalysisAgent(
        agent_id="test_analysis",
        message_bus=message_bus
    )
    
    await research_agent.start()
    await analysis_agent.start()
    
    # Send query from research to analysis
    await research_agent.send_message(
        content={
            "requested_info": {"type": "analysis_status"}
        },
        receiver_id="test_analysis",
        message_type=MessageType.REQUEST_INFO
    )
    
    # Allow time for message processing
    await asyncio.sleep(0.5)
    
    # Check that message was processed
    assert len(message_bus.history) >= 2  # at least request and response
    
    await research_agent.stop()
    await analysis_agent.stop()