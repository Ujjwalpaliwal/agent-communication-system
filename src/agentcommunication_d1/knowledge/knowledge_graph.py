from typing import Dict, Any, List, Optional, Tuple
import networkx as nx
import json
from datetime import datetime
from ..utils.logger import get_logger

logger = get_logger(__name__)


class KnowledgeGraph:
    """Graph-based knowledge representation"""
    
    def __init__(self):
        self.graph = nx.MultiDiGraph()
        self.node_attributes: Dict[str, Dict] = {}
        self.edge_attributes: Dict[Tuple, Dict] = {}
        
    def add_node(self, node_id: str, attributes: Optional[Dict] = None):
        """Add a node to the knowledge graph"""
        self.graph.add_node(node_id)
        if attributes:
            self.node_attributes[node_id] = attributes
            for key, value in attributes.items():
                self.graph.nodes[node_id][key] = value
                
    def add_edge(self, from_node: str, to_node: str, relationship: str, 
                 attributes: Optional[Dict] = None):
        """Add an edge to the knowledge graph"""
        edge_key = (from_node, to_node)
        if edge_key not in self.edge_attributes:
            self.edge_attributes[edge_key] = []
            
        edge_data = {
            "relationship": relationship,
            "attributes": attributes or {},
            "timestamp": datetime.now().isoformat()
        }
        self.edge_attributes[edge_key].append(edge_data)
        
        self.graph.add_edge(from_node, to_node, relationship=relationship, **edge_data)
        
    def find_correlations(self, entities: List[str]) -> List[Dict]:
        """Find correlations between entities"""
        correlations = []
        
        for entity1 in entities:
            for entity2 in entities:
                if entity1 != entity2 and entity1 in self.graph.nodes and entity2 in self.graph.nodes:
                    # Find paths between entities
                    try:
                        paths = list(nx.all_simple_paths(self.graph, entity1, entity2))
                        if paths:
                            correlations.append({
                                "entity1": entity1,
                                "entity2": entity2,
                                "paths": paths,
                                "path_count": len(paths)
                            })
                    except nx.NetworkXNoPath:
                        continue
                        
        return correlations
        
    def get_node_neighbors(self, node_id: str) -> List[str]:
        """Get all neighbors of a node"""
        if node_id in self.graph.nodes:
            return list(self.graph.neighbors(node_id))
        return []
        
    def get_node_relationships(self, node_id: str) -> Dict[str, List]:
        """Get all relationships for a node"""
        relationships = {"incoming": [], "outgoing": []}
        
        for edge in self.graph.edges(node_id, data=True):
            from_node, to_node, data = edge
            if from_node == node_id:
                relationships["outgoing"].append({
                    "to": to_node,
                    "relationship": data.get("relationship", "unknown"),
                    "data": data
                })
            elif to_node == node_id:
                relationships["incoming"].append({
                    "from": from_node,
                    "relationship": data.get("relationship", "unknown"),
                    "data": data
                })
                
        return relationships
        
    def update(self, knowledge_data: Dict[str, Any]):
        """Update graph with new knowledge"""
        if "nodes" in knowledge_data:
            for node in knowledge_data["nodes"]:
                self.add_node(node["id"], node.get("attributes", {}))
                
        if "edges" in knowledge_data:
            for edge in knowledge_data["edges"]:
                self.add_edge(
                    edge["from"],
                    edge["to"],
                    edge["relationship"],
                    edge.get("attributes", {})
                )
                
    def to_json(self) -> Dict:
        """Export graph to JSON format"""
        return {
            "nodes": [
                {"id": node, "attributes": self.node_attributes.get(node, {})}
                for node in self.graph.nodes
            ],
            "edges": [
                {
                    "from": u,
                    "to": v,
                    "data": data
                }
                for u, v, data in self.graph.edges(data=True)
            ]
        }