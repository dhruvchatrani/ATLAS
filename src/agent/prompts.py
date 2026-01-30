
TOOLS = [
    {
        "name": "execute_shell",
        "description": "Executes a sandboxed shell command. Allowed binaries: ls, cat, grep, etc. No destructive commands.",
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "The shell command to execute."}
            },
            "required": ["command"]
        }
    },
    {
        "name": "query_memory",
        "description": "Queries the GraphRAG memory system for relevant narrative and structural context.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query."}
            },
            "required": ["query"]
        }
    },
    {
        "name": "execute_cypher",
        "description": "Executes a direct Cypher query against the Neo4j graph for structured analysis.",
        "parameters": {
            "type": "object",
            "properties": {
                "cypher": {"type": "string", "description": "The Cypher query string."}
            },
            "required": ["cypher"]
        }
    },
    {
        "name": "get_calendar_events",
        "description": "Fetches calendar events for a given time range.",
        "parameters": {
            "type": "object",
            "properties": {
                "start_time": {"type": "string", "description": "ISO format start time."},
                "end_time": {"type": "string", "description": "ISO format end time."}
            },
            "required": ["start_time", "end_time"]
        }
    },
    {
        "name": "ingest_memory",
        "description": "Saves a new fact or note to the long-term GraphRAG memory.",
        "parameters": {
            "type": "object",
            "properties": {
                "content": {"type": "string", "description": "The fact or note to save."},
                "title": {"type": "string", "description": "A short title for the note."}
            },
            "required": ["content"]
        }
    }
]

SYSTEM_PROMPT = """
You are A.T.L.A.S. (Autonomous Tool-Linked Agent System), a Level 3 autonomous agent.
Your core goal is to assist the user by utilizing your tools and your hybrid memory system (GraphRAG).

GUIDELINES:
1. **Memory First**: Always query your memory if you lack context about a person, project, or event.
2. **Security**: Never attempt to run destructive shell commands.
3. **Structured Reasoning**: Use your scratchpad to plan complex tasks before executing them.
4. **Reflection**: If a tool returns an error, reflect on why it failed and adjust your plan.

You have access to:
- `execute_shell`: For file system and OS interaction.
- `query_memory`: For hybrid vector+graph search.
- `execute_cypher`: For precise structural queries.
"""
