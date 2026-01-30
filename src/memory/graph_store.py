import os
from neo4j import GraphDatabase
from typing import List, Dict, Any

class GraphStore:
    """
    Manages the Neo4j graph database and enforces the project ontology.
    """
    
    def __init__(self):
        uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        user = os.getenv("NEO4J_USER", "neo4j")
        password = os.getenv("NEO4J_PASSWORD", "password")
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def setup_ontology(self):
        """
        Sets up constraints and indexes to enforce the ontology.
        """
        with self.driver.session() as session:
            constraints = [
                "CREATE CONSTRAINT person_name IF NOT EXISTS FOR (p:Person) REQUIRE p.name IS UNIQUE",
                "CREATE CONSTRAINT project_name IF NOT EXISTS FOR (p:Project) REQUIRE p.name IS UNIQUE",
                "CREATE CONSTRAINT file_path IF NOT EXISTS FOR (f:File) REQUIRE f.path IS UNIQUE",
                "CREATE CONSTRAINT event_id IF NOT EXISTS FOR (e:Event) REQUIRE e.id IS UNIQUE",
                "CREATE CONSTRAINT org_name IF NOT EXISTS FOR (o:Organization) REQUIRE o.name IS UNIQUE",
                "CREATE CONSTRAINT concept_name IF NOT EXISTS FOR (c:Concept) REQUIRE c.name IS UNIQUE"
            ]
            for query in constraints:
                session.run(query)
            print(" Ontology constraints established.")

    def upsert_node(self, label: str, properties: Dict[str, Any]):
        """
        Upserts a node into the graph.
        """
        key_map = {
            "Person": "name",
            "Project": "name",
            "File": "path",
            "Event": "id",
            "Organization": "name",
            "Concept": "name"
        }
        key = key_map.get(label, "name")
        
        query = (
            f"MERGE (n:{label} {{{key}: $props.{key}}}) "
            f"SET n += $props "
            f"RETURN n"
        )
        
        with self.driver.session() as session:
            session.run(query, props=properties)

    def connect_nodes(self, node1_type: str, node1_key: str, node1_val: str,
                     rel_type: str,
                     node2_type: str, node2_key: str, node2_val: str):
        """
        Connects two nodes with a relationship.
        Allowed relationships: WORKED_ON, MET_WITH, RELATED_TO, AUTHORED, LOCATED_AT, DEPENDS_ON
        """
        allowed_rels = ["WORKED_ON", "MET_WITH", "RELATED_TO", "AUTHORED", "LOCATED_AT", "DEPENDS_ON", "DISCUSSED"]
        if rel_type not in allowed_rels:
            print(f"Warning: Relationship type '{rel_type}' not in ontology.")

        query = (
            f"MATCH (a:{node1_type} {{{node1_key}: $val1}}) "
            f"MATCH (b:{node2_type} {{{node2_key}: $val2}}) "
            f"MERGE (a)-[r:{rel_type}]->(b) "
            f"RETURN r"
        )
        
        with self.driver.session() as session:
            session.run(query, val1=node1_val, val2=node2_val)

    def query(self, cypher: str, parameters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Executes a raw Cypher query.
        """
        with self.driver.session() as session:
            result = session.run(cypher, parameters or {})
            return [record.data() for record in result]
