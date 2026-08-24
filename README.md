# AgentCommunication D1

A Python-based multi-agent communication system that demonstrates asynchronous message-passing architecture between specialized AI agents through a central pub/sub message bus.

---

## Table of Contents

- [Overview](#overview)
- [Motive](#motive)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [API Reference](#api-reference)
- [Demo Walkthrough](#demo-walkthrough)
- [Testing](#testing)
- [License](#license)

---

## Overview

AgentCommunication D1 is a prototype multi-agent system where independent agents communicate through a centralized asynchronous message bus. Each agent is specialized for a specific task — research or analysis — and they collaborate by exchanging typed messages, sharing knowledge, and delegating tasks.

The system is built entirely in **Python 3.13** using **asyncio** for concurrent message processing, **Pydantic** for data validation, and **NetworkX** for graph-based knowledge representation.

### Key Features

- **Asynchronous Message Bus** — Central pub/sub hub using `asyncio.Queue` for non-blocking message delivery
- **Typed Messages** — Pydantic-validated messages with 9 message types and 4 priority levels
- **Specialized Agents** — Extensible agent system with Research and Analysis agents
- **Knowledge Layer** — Dual storage: key-value `KnowledgeBase` and graph-based `KnowledgeGraph`
- **Rich CLI** — Beautiful terminal output with tables, panels, and colored logging
- **Environment Configuration** — `.env`-based settings via Pydantic Settings
- **File Persistence** — Knowledge base save/load to JSON files

---

## Motive

The primary goals behind this project are:

1. **Understanding Multi-Agent Communication** — Exploring how independent agents can coordinate and collaborate through structured message passing, without centralized control logic.

2. **Async Architecture Practice** — Building a fully asynchronous system using Python's `asyncio` to handle concurrent message processing, background tasks, and non-blocking I/O.

3. **Message Bus Pattern** — Implementing a publish/subscribe pattern where agents subscribe to specific message types and the bus handles routing, delivery, and broadcast.

4. **Knowledge Sharing Between Agents** — Demonstrating how agents can share discovered knowledge, detect patterns in shared data, and build a collective understanding through a graph-based knowledge representation.

5. **Extensible Agent Design** — Creating an abstract base class that defines a clear contract for agent behavior, making it straightforward to add new agent types with different specializations.

6. **Production-Ready Tooling** — Integrating proper logging (colored console + file), environment-based configuration, Pydantic data validation, and a clean CLI interface.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      CLI (Click)                             │
│                  main.py :: main()                           │
└───────────────────────────┬─────────────────────────────────┘
                            │ creates
                            v
┌─────────────────────────────────────────────────────────────┐
│                     AgentSystem                              │
│   Coordinator: initializes bus, agents, orchestrates demo    │
└─────┬─────────────────────────────────────┬─────────────────┘
      │ creates & manages                   │ creates
      v                                     v
┌───────────────────────┐     ┌─────────────────────────────┐
│     MessageBus        │     │        KnowledgeBase         │
│   (pub/sub hub)       │     │   (topic-keyed storage +     │
│   asyncio.Queue       │     │    relationships + JSON)      │
│   callback routing    │     └─────────────────────────────┘
└───┬───────────┬───────┘
    │           │
    v           v
┌──────────────────┐   ┌──────────────────┐
│  ResearchAgent   │   │  AnalysisAgent   │
│  - queries       │   │  - queries       │
│  - info requests │   │  - correlations  │
│  - task deleg.   │   │  - patterns      │
│  - knowledge     │   │  - insights      │
│    sharing       │   │  - broadcasts    │
└──────────────────┘   └──────────────────┘
         │                      │
         v                      v
┌──────────────────────────────────────────┐
│           KnowledgeGraph                  │
│   (NetworkX MultiDiGraph)                 │
│   nodes, edges, path-finding              │
└──────────────────────────────────────────┘
```
## Multi-Agent Communication System - Visualization & Documentation
**1. Project Purpose & Overview**
![Project Purpose](images/project_image_1.png)
**2. System Architecture Overview**
![System Architecture Overview](images/project_image_2.png)
**3. Complete Workflow Diagram**
![Complete Workflow Diagram](images/project_image_3.png)
**4. Agent Communication Flow**
![Agent Communication Flow](images/project_image_4.png)
**5. Agent Capabilities & Interactions**
![Agent Capabilities](images/project_image_5.png)


### Communication Flow

1. Agent calls `send_message()` with content, receiver, and message type
2. A `Message` object is created with UUID, timestamp, metadata, and priority
3. Message is published to the `MessageBus` queue
4. Background `_process_messages()` loop dequeues and routes the message
5. **Direct messages** are delivered to the specified agent's callback
6. **Broadcasts** are delivered to all subscribed agents except the sender
7. Agent's `handle_message()` callback processes the message via `process_message()`
8. If a response is generated, it is published back to the bus (reply cycle)
9. On errors, an ERROR message is automatically sent back to the original sender

### Subscription Model

- Each agent subscribes to specific `MessageType`s during startup
- Default subscriptions: `QUERY`, `REQUEST_INFO`, `SHARE_KNOWLEDGE`, `TASK_DELEGATION`
- Broadcasts are only delivered to agents subscribed to that message type
- Direct messages bypass subscription checks (delivered if agent is active)

---

## Technology Stack

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | >= 3.13 | Core language |
| **Pydantic** | >= 2.0 | Data validation and message models |
| **Pydantic Settings** | >= 2.0 | Environment-based configuration |
| **asyncio** | (stdlib) | Asynchronous message processing |
| **Click** | >= 8.0 | CLI framework |
| **Rich** | >= 13.0 | Terminal formatting (tables, panels, colors) |
| **Colorama** | >= 0.4 | Cross-platform colored terminal output |
| **NetworkX** | >= 3.0 | Graph-based knowledge representation |
| **python-dotenv** | >= 1.0 | `.env` file loading |
| **pytest** | >= 7.0 | Test framework |
| **pytest-asyncio** | >= 0.21 | Async test support |
| **uv** | latest | Package manager and build tool |

---

## Project Structure

```
AgentCommunication_D1/
├── .gitignore
├── .python-version                # Python 3.13
├── README.md
├── pyproject.toml                 # Package metadata and build config
├── requirements.txt               # All dependencies
├── logs/                          # Runtime log output (auto-created)
│
├── tests/
│   └── test_agents.py             # Pytest async tests
│
└── src/
    └── agentcommunication_d1/
        ├── __init__.py            # Package entry point
        ├── main.py                # CLI + AgentSystem coordinator
        │
        ├── agents/
        │   ├── __init__.py
        │   ├── base_agent.py      # Abstract BaseAgent class
        │   ├── research_agent.py  # ResearchAgent implementation
        │   └── analysis_agent.py  # AnalysisAgent implementation
        │
        ├── communication/
        │   ├── __init__.py
        │   ├── message.py         # Message model, MessageType, MessagePriority
        │   └── message_bus.py     # Central pub/sub MessageBus
        │
        ├── knowledge/
        │   ├── __init__.py
        │   ├── knowledge_base.py  # Dict-based knowledge storage
        │   └── knowledge_graph.py # NetworkX graph knowledge representation
        │
        └── utils/
            ├── __init__.py
            ├── config.py          # Pydantic Settings configuration
            └── logger.py          # Colored console + file logging
```

---

## Installation

### Prerequisites

- Python 3.13 or higher
- [uv](https://github.com/astral-sh/uv) package manager (recommended) or pip

### Using uv (Recommended)

```bash
# Clone the repository
git clone https://github.com/your-username/AgentCommunication_D1.git
cd AgentCommunication_D1

# Install dependencies and create virtual environment
uv sync

# Activate the virtual environment
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
```

### Using pip

```bash
# Clone the repository
git clone https://github.com/your-username/AgentCommunication_D1.git
cd AgentCommunication_D1

# Create and activate virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .
```

---

## Usage

### Running the Demo

```bash
agentcommunication-d1 --demo
```

This runs a 4-step demonstration:
1. Research Agent processes a query about AI trends
2. Analysis Agent performs a data analysis
3. Cross-Agent communication (Research requests info from Analysis)
4. Knowledge sharing via broadcast

### Running in Interactive Mode

```bash
agentcommunication-d1
```

The system starts and runs until you press `Ctrl+C`.

### Running with Debug Mode

```bash
agentcommunication-d1 --demo --debug
```

### Running with Custom Config

```bash
agentcommunication-d1 --config-file /path/to/.env --demo
```

### Running as Python Module

```bash
python -m agentcommunication_d1.main --demo
```

---

## Configuration

The system uses **Pydantic Settings** to load configuration from a `.env` file in the project root. All settings are prefixed with `AGENT_`.

### Environment Variables

Create a `.env` file in the project root:

```env
# System
AGENT_SYSTEM_NAME="My Agent System"
AGENT_VERSION="1.0.0"
AGENT_DEBUG=true

# Agents
AGENT_RESEARCH_AGENT_ENABLED=true
AGENT_ANALYSIS_AGENT_ENABLED=true

# Research Agent
AGENT_RESEARCH_TOPICS=["AI","machine learning","blockchain"]
AGENT_RESEARCH_FREQUENCY=30

# Analysis Agent
AGENT_ANALYSIS_DOMAINS=["finance","healthcare","technology"]
AGENT_ANALYSIS_FREQUENCY=60

# Communication
AGENT_MESSAGE_TIMEOUT=30
AGENT_MAX_MESSAGE_HISTORY=1000

# Knowledge Base
AGENT_KNOWLEDGE_STORAGE_PATH="./data/knowledge"
AGENT_ENABLE_PERSISTENCE=true

# Logging
AGENT_LOG_LEVEL="DEBUG"
AGENT_LOG_TO_FILE=true
AGENT_LOG_FILE_PATH="./logs"

# API (future use)
AGENT_API_HOST="localhost"
AGENT_API_PORT=8000
```

### All Configuration Options

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `AGENT_SYSTEM_NAME` | str | `"Multi-Agent Communication System"` | Display name |
| `AGENT_VERSION` | str | `"0.1.0"` | System version |
| `AGENT_DEBUG` | bool | `False` | Debug mode |
| `AGENT_RESEARCH_AGENT_ENABLED` | bool | `True` | Enable research agent |
| `AGENT_ANALYSIS_AGENT_ENABLED` | bool | `True` | Enable analysis agent |
| `AGENT_RESEARCH_TOPICS` | list | `["technology","science","business"]` | Research topics |
| `AGENT_RESEARCH_FREQUENCY` | int | `30` | Seconds between research cycles |
| `AGENT_ANALYSIS_DOMAINS` | list | `["general","technical","business"]` | Analysis domains |
| `AGENT_ANALYSIS_FREQUENCY` | int | `60` | Seconds between analysis cycles |
| `AGENT_MESSAGE_TIMEOUT` | int | `30` | Message timeout (seconds) |
| `AGENT_MAX_MESSAGE_HISTORY` | int | `1000` | Max messages to retain |
| `AGENT_KNOWLEDGE_STORAGE_PATH` | str | `"./data/knowledge"` | Knowledge persistence path |
| `AGENT_ENABLE_PERSISTENCE` | bool | `True` | Enable file persistence |
| `AGENT_LOG_LEVEL` | str | `"INFO"` | Logging level |
| `AGENT_LOG_TO_FILE` | bool | `True` | Enable file logging |
| `AGENT_LOG_FILE_PATH` | str | `"./logs"` | Log directory |
| `AGENT_API_HOST` | str | `"localhost"` | API host |
| `AGENT_API_PORT` | int | `8000` | API port |

---

## API Reference

### Message Types

| Type | Value | Description |
|------|-------|-------------|
| `MessageType.QUERY` | `"query"` | Requesting information or analysis |
| `MessageType.RESPONSE` | `"response"` | Responding to a query |
| `MessageType.BROADCAST` | `"broadcast"` | Message to all active agents |
| `MessageType.ACKNOWLEDGMENT` | `"acknowledgment"` | Confirming receipt |
| `MessageType.ERROR` | `"error"` | Error notification |
| `MessageType.UPDATE` | `"update"` | Status update |
| `MessageType.REQUEST_INFO` | `"request_info"` | Requesting specific info from another agent |
| `MessageType.SHARE_KNOWLEDGE` | `"share_knowledge"` | Sharing knowledge with other agents |
| `MessageType.TASK_DELEGATION` | `"task_delegation"` | Delegating a task to another agent |

### Message Priority Levels

| Priority | Value | Description |
|----------|-------|-------------|
| `MessagePriority.LOW` | 1 | Low priority |
| `MessagePriority.MEDIUM` | 2 | Default priority |
| `MessagePriority.HIGH` | 3 | High priority |
| `MessagePriority.CRITICAL` | 4 | Critical priority |

### Message Model

```python
Message(
    id: uuid.UUID,                    # Auto-generated UUID4
    sender_id: str,                   # Sending agent ID
    receiver_id: Optional[str],       # Target agent (None for broadcast)
    message_type: MessageType,        # Type of message
    content: Dict[str, Any],          # Payload data
    priority: MessagePriority,        # Priority level
    timestamp: datetime,              # Auto-generated
    correlation_id: Optional[str],    # Groups related messages
    in_response_to: Optional[uuid],   # ID of message being responded to
    metadata: Dict[str, Any]          # Arbitrary metadata
)
```

### BaseAgent

Abstract base class for all agents.

```python
class BaseAgent(ABC):
    def __init__(self, agent_id, message_bus, knowledge_base=None, capabilities=None)
    
    # Abstract methods (must implement)
    async def process_message(self, message: Message) -> Optional[Message]
    async def initialize(self)
    
    # Concrete methods
    async def start(self)                    # Register with bus, subscribe, initialize
    async def stop(self)                     # Deregister, cancel tasks
    async def handle_message(self, message)  # Process incoming messages
    async def send_message(self, content, receiver_id=None, message_type=QUERY, ...)
    def get_status(self) -> Dict             # Returns agent stats
    def get_subscription_types(self)         # Default: [QUERY, REQUEST_INFO, SHARE_KNOWLEDGE, TASK_DELEGATION]
```

### ResearchAgent

Specialized in research and information gathering.

**Capabilities:** `["research", "information_gathering", "data_analysis"]`

```python
ResearchAgent(agent_id, message_bus, knowledge_base=None, research_topics=None)

# Handles
async def handle_query(message)           # Performs research, returns RESPONSE
async def handle_info_request(message)    # Returns capabilities or knowledge
async def handle_knowledge_share(message) # Stores shared knowledge
async def handle_task_delegation(message) # Executes delegated research tasks
async def perform_research(question, topic)  # Simulated research
```

### AnalysisAgent

Specialized in data analysis and pattern recognition.

**Capabilities:** `["analysis", "pattern_recognition", "insights_generation"]`

```python
AnalysisAgent(agent_id, message_bus, knowledge_graph=None, analysis_domains=None)

# Handles
async def handle_query(message)           # Routes to perform_analysis/find_correlations/detect_patterns
async def handle_shared_knowledge(message) # Updates knowledge graph, detects patterns
async def handle_broadcast(message)       # Processes system_update/agent_status broadcasts
async def handle_info_request(message)    # Returns analysis_status or insights
async def perform_analysis(data)          # Simulated analysis (confidence: 0.92)
async def find_correlations(query_data)   # Uses KnowledgeGraph path-finding
async def detect_patterns(query_data)     # Returns temporal/structural/behavioral patterns
```

### MessageBus

Central publish/subscribe message bus.

```python
MessageBus()

async def start()                                    # Start background processing
async def stop()                                     # Stop processing
async def publish(message: Message)                  # Queue a message
async def subscribe(agent_id, message_types)         # Subscribe agent to types
def unsubscribe(agent_id, message_types=None)        # Remove subscriptions
def register_callback(agent_id, callback)            # Register message handler
async def register_agent(agent_id)                   # Mark agent as active
async def deregister_agent(agent_id)                 # Remove agent
def get_message_history(agent_id=None) -> List[Message]  # Query history
```

### KnowledgeBase

Dictionary-based knowledge storage with metadata and persistence.

```python
KnowledgeBase(storage_path=None)

def update_knowledge(topic, information, source=None)  # Store/update knowledge
def get_knowledge(topic, key=None)                     # Retrieve knowledge
def search_knowledge(query) -> List[Dict]              # Search by topic or value
def add_relationship(entity1, entity2, relationship_type)
def get_relationships(entity) -> List[Dict]
def save_to_file(path=None)                            # Export to JSON
def load_from_file(path=None)                          # Import from JSON
```

### KnowledgeGraph

Graph-based knowledge representation using NetworkX.

```python
KnowledgeGraph()

def add_node(node_id, attributes=None)                  # Add entity node
def add_edge(from_node, to_node, relationship, attributes=None)  # Add relationship edge
def find_correlations(entities: List[str]) -> List[Dict]  # Find paths between entities
def get_node_neighbors(node_id) -> List[str]
def get_node_relationships(node_id) -> Dict[str, List]    # incoming + outgoing
def update(knowledge_data: Dict)                          # Bulk update with nodes/edges
def to_json() -> Dict                                     # Export graph as JSON
```

---

## Demo Walkthrough

When running `agentcommunication-d1 --demo`, the system executes:

### Step 1: System Initialization
```
Message bus starts
ResearchAgent("research_agent_001") created with topics: [technology, science, business]
AnalysisAgent("analysis_agent_001") created with domains: [general, technical, business]
Both agents register with the message bus and start background tasks
```

### Step 2: Research Query
```
ResearchAgent sends QUERY to itself:
  Question: "What are the latest trends in AI?"
  Topic: "artificial intelligence"

Response returned:
  Answer: "Based on research on artificial intelligence..."
  Sources: ["Source 1", "Source 2", "Research Paper X"]
  Confidence: 0.85
  Related Topics: ["Sub-topic of AI", "Related Area Y", "Methodology Z"]
```

### Step 3: Analysis Query
```
AnalysisAgent sends QUERY to itself:
  Type: "analysis"
  Dataset: "sample_data_001"

Response returned:
  Findings: ["Key pattern identified", "Outlier detected", "Trend emerging"]
  Confidence: 0.92
  Recommendations: ["Further investigation recommended", "Cross-reference with similar datasets"]
```

### Step 4: Cross-Agent Communication
```
ResearchAgent sends REQUEST_INFO to AnalysisAgent:
  Requested: {"type": "analysis_status"}

AnalysisAgent responds with:
  Analysis completed: 1
  Patterns found: 0
  Domains: ["general", "technical", "business"]
```

### Step 5: Knowledge Sharing
```
ResearchAgent broadcasts SHARE_KNOWLEDGE:
  Topic: "AI Trends"
  Data: {trend_1: "Multimodal AI", trend_2: "Efficient AI", trend_3: "Responsible AI"}

AnalysisAgent receives, stores in KnowledgeGraph, and analyzes for patterns
If patterns found, broadcasts findings with HIGH priority
```

### Step 6: Status Display
```
┌─────────────────────┬────────┬───────────────┬──────────────────┬───────────┐
│ Agent               │ Status │ Messages Sent │ Messages Received│ Uptime (s)│
├─────────────────────┼────────┼───────────────┼──────────────────┼───────────┤
│ research_agent_001  │ Active │             3 │                2 │      5.0  │
│ analysis_agent_001  │ Active │             1 │                2 │      5.0  │
└─────────────────────┴────────┴───────────────┴──────────────────┴───────────┘

Message Bus: 5 total messages
Active Agents: 2
```

---

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test
pytest tests/test_agents.py::test_agent_communication -v

# Run with deprecation warnings as errors
pytest -W error::DeprecationWarning
```

### Test Cases

| Test | Description |
|------|-------------|
| `test_research_agent_initialization` | Verifies ResearchAgent starts correctly with proper capabilities and topics |
| `test_analysis_agent_initialization` | Verifies AnalysisAgent starts correctly with proper capabilities |
| `test_agent_communication` | Tests full message flow: sends REQUEST_INFO from Research to Analysis, verifies response is generated |

---

## Extending the System

### Adding a New Agent

1. Create a new file in `src/agentcommunication_d1/agents/`:

```python
from .base_agent import BaseAgent
from ..communication.message import Message, MessageType
from ..utils.logger import get_logger

logger = get_logger(__name__)

class CustomAgent(BaseAgent):
    def __init__(self, agent_id, message_bus, **kwargs):
        super().__init__(
            agent_id=agent_id,
            message_bus=message_bus,
            capabilities=["custom_capability"],
            **kwargs
        )

    async def initialize(self):
        logger.info(f"Custom Agent {self.id} initialized")

    async def process_message(self, message: Message):
        if message.message_type == MessageType.QUERY:
            return Message(
                sender_id=self.id,
                receiver_id=message.sender_id,
                message_type=MessageType.RESPONSE,
                content={"answer": "Custom response"}
            )
        return None
```

2. Register it in `main.py`'s `AgentSystem.initialize()` method
3. Add configuration options in `config.py`

### Adding New Message Types

Add new enum values to `MessageType` in `message.py`:

```python
class MessageType(Enum):
    # ... existing types ...
    CUSTOM_TYPE = "custom_type"
```

---

## License

This project is for educational and demonstration purposes.

---

**Author:** Ujjwalpaliwal
**Email:** ujjwalpaliwal35@gmail.com
