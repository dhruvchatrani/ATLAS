from typing import Annotated, List, TypedDict, Union
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """
    The state of the ATLAS agent.
    
    Attributes:
        messages: A list of chat messages that form the conversation history.
        plan: The current high-level objective and broken-down sub-tasks.
        scratchpad: A space for intermediate thoughts or raw tool outputs.
    """
    messages: Annotated[List[BaseMessage], add_messages]
    plan: str
    scratchpad: str
