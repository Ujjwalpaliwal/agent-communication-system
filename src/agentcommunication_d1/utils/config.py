from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, List, Dict
import os
from dotenv import load_dotenv

load_dotenv()


class AgentConfig(BaseSettings):
    """Configuration for the agent system"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="AGENT_"
    )
    
    # System configuration
    system_name: str = "Multi-Agent Communication System"
    version: str = "0.1.0"
    debug: bool = False
    
    # Agent configuration
    research_agent_enabled: bool = True
    analysis_agent_enabled: bool = True
    
    # Research agent specific
    research_topics: List[str] = ["technology", "science", "business"]
    research_frequency: int = 30  # seconds between research cycles
    
    # Analysis agent specific
    analysis_domains: List[str] = ["general", "technical", "business"]
    analysis_frequency: int = 60  # seconds between analysis cycles
    
    # Communication
    message_timeout: int = 30  # seconds
    max_message_history: int = 1000
    
    # Knowledge base
    knowledge_storage_path: str = "./data/knowledge"
    enable_persistence: bool = True
    
    # Logging
    log_level: str = "INFO"
    log_to_file: bool = True
    log_file_path: str = "./logs"
    
    # API (if needed)
    api_host: str = "localhost"
    api_port: int = 8000