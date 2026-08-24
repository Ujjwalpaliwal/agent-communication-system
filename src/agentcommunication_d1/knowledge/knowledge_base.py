from typing import Dict, Any, Optional, List
from datetime import datetime
import json
from ..utils.logger import get_logger

logger = get_logger(__name__)


class KnowledgeBase:
    """Knowledge storage and retrieval system"""
    
    def __init__(self, storage_path: Optional[str] = None):
        self.storage_path = storage_path or "./knowledge_store"
        self.knowledge: Dict[str, Any] = {}
        self.knowledge_metadata: Dict[str, Dict] = {}
        self.relationships: Dict[str, List[str]] = {}
        self.history: List[Dict] = []
        
    def update_knowledge(self, topic: str, information: Dict[str, Any], source: Optional[str] = None):
        """Update knowledge for a specific topic"""
        # Update knowledge
        if topic not in self.knowledge:
            self.knowledge[topic] = {}
            
        self.knowledge[topic].update(information)
        
        # Update metadata
        self.knowledge_metadata[topic] = {
            "last_updated": datetime.now().isoformat(),
            "source": source or "unknown",
            "version": self.knowledge_metadata.get(topic, {}).get("version", 0) + 1
        }
        
        # Record history
        self.history.append({
            "timestamp": datetime.now().isoformat(),
            "topic": topic,
            "action": "update",
            "source": source
        })
        
        logger.debug(f"Knowledge updated for topic: {topic}")
        
    def get_knowledge(self, topic: str, key: Optional[str] = None) -> Optional[Any]:
        """Retrieve knowledge for a topic"""
        if topic in self.knowledge:
            if key:
                return self.knowledge[topic].get(key)
            return self.knowledge[topic]
        return None
        
    def search_knowledge(self, query: str) -> List[Dict[str, Any]]:
        """Search knowledge base"""
        results = []
        query_lower = query.lower()
        
        for topic, data in self.knowledge.items():
            if query_lower in topic.lower():
                results.append({
                    "topic": topic,
                    "data": data,
                    "metadata": self.knowledge_metadata.get(topic, {})
                })
            else:
                # Search within the data
                for key, value in data.items():
                    if isinstance(value, str) and query_lower in value.lower():
                        results.append({
                            "topic": topic,
                            "key": key,
                            "value": value,
                            "metadata": self.knowledge_metadata.get(topic, {})
                        })
                        break
        return results
        
    def add_relationship(self, entity1: str, entity2: str, relationship_type: str):
        """Add a relationship between two entities"""
        relationship_key = f"{entity1}:{relationship_type}:{entity2}"
        if relationship_key not in self.relationships:
            self.relationships[relationship_key] = []
            
        self.relationships[relationship_key].append({
            "entity1": entity1,
            "entity2": entity2,
            "type": relationship_type,
            "timestamp": datetime.now().isoformat()
        })
        
    def get_relationships(self, entity: str) -> List[Dict]:
        """Get all relationships for an entity"""
        results = []
        for rel_key, rel_data in self.relationships.items():
            if entity in rel_key:
                results.extend(rel_data)
        return results
        
    def save_to_file(self, path: Optional[str] = None):
        """Save knowledge base to file"""
        save_path = path or self.storage_path
        data = {
            "knowledge": self.knowledge,
            "metadata": self.knowledge_metadata,
            "relationships": self.relationships,
            "history": self.history
        }
        with open(f"{save_path}.json", "w") as f:
            json.dump(data, f, indent=2)
            
    def load_from_file(self, path: Optional[str] = None):
        """Load knowledge base from file"""
        load_path = path or self.storage_path
        try:
            with open(f"{load_path}.json", "r") as f:
                data = json.load(f)
                
            self.knowledge = data.get("knowledge", {})
            self.knowledge_metadata = data.get("metadata", {})
            self.relationships = data.get("relationships", {})
            self.history = data.get("history", [])
            
            logger.info(f"Knowledge base loaded from {load_path}")
        except FileNotFoundError:
            logger.warning(f"Knowledge base file not found at {load_path}")