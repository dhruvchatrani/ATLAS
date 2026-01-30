from typing import Literal, Optional
from langgraph.graph import StateGraph, END
from src.agent.state import AgentState
from src.agent.router import HybridRouter
from src.agent.prompts import TOOLS, SYSTEM_PROMPT
from src.tools.shell import ShellTool
from src.tools.calendar import CalendarTool
from src.tools.memory import MemoryTool
from src.utils.config import Config
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, ToolMessage, BaseMessage, SystemMessage
import json

async def chatbot(state: AgentState):
    """
    Chatbot node that interacts with the real LLMs based on HybridRouter.
    """
    messages = state["messages"]
    last_msg = messages[-1]
    
    if isinstance(last_msg, ToolMessage) and "Error" in last_msg.content:
        return {
            "messages": [AIMessage(content=f"Reflecting on error: {last_msg.content}. I should try a different approach.")],
            "scratchpad": f"Attempt failed: {last_msg.content}"
        }
    
    prompt = messages[-1].content
    route = HybridRouter.route(prompt)
    
    if route == "cloud":
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-preview-09-2025", google_api_key=Config.GOOGLE_API_KEY)
    else:
        if Config.OPENAI_API_KEY:
            llm = ChatOpenAI(model="gpt-4o-mini", api_key=Config.OPENAI_API_KEY) 
        else:
            llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-preview-09-2025", google_api_key=Config.GOOGLE_API_KEY)
        
    llm_with_tools = llm.bind_tools(TOOLS)
    
    context_messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    
    response = await llm_with_tools.ainvoke(context_messages)
    
    return {"messages": [response]}

async def tools_node_execution(state: AgentState, config=None):
    """
    Tools node that executes requested tools and handles security hooks.
    """
    messages = state["messages"]
    last_msg = messages[-1]
    
    if not hasattr(last_msg, "tool_calls") or not last_msg.tool_calls:
        return {"messages": messages}
    
    security_hook = config.get("configurable", {}).get("security_hook")
    
    tool_outputs = []
    for tool_call in last_msg.tool_calls:
        name = tool_call["name"]
        args = tool_call["args"]
        
        try:
            if name == "execute_shell":
                command = args["command"]
                
                is_risky = any(cmd in command for cmd in ShellTool.DESTRUCTIVE_COMMANDS)
                
                if is_risky and security_hook:
                    print(f"Halt! Risky command detected: {command}")
                    confirmed = await security_hook(command)
                    if not confirmed:
                        output = f"Error: Command '{command}' was blocked by the user for security reasons."
                    else:
                        output = await ShellTool.execute(command)
                else:
                    output = await ShellTool.execute(command)
                    
            elif name == "query_memory":
                memory = MemoryTool()
                output = await memory.query_memory(args["query"])
                memory.close()
            elif name == "ingest_memory":
                memory = MemoryTool()
                output = await memory.ingest_note(args["content"], title=args.get("title", "User Fact"))
                memory.close()
            elif name == "get_calendar_events":
                calendar = CalendarTool()
                await calendar.authenticate()
                events = await calendar.get_events(args["start_time"], args["end_time"])
                output = json.dumps(events)
            elif name == "execute_cypher":
                memory = MemoryTool()
                output = await memory.direct_cypher(args["cypher"])
                memory.close()
            elif name == "get_calendar_events":
                calendar = CalendarTool()
                await calendar.authenticate()
                events = await calendar.get_events(args["start_time"], args["end_time"])
                output = json.dumps(events)
            elif name == "execute_cypher":
                memory = MemoryTool()
                output = await memory.direct_cypher(args["cypher"])
                memory.close()
            else:
                output = f"Error: Tool '{name}' not found."
        except Exception as e:
            output = f"Error calling tool '{name}': {str(e)}"
            
        tool_outputs.append(ToolMessage(
            content=output,
            tool_call_id=tool_call["id"]
        ))
        
    return {"messages": tool_outputs}

def route_logic(state: AgentState) -> Literal["tools", "__end__"]:
    """
    Determines whether to route to tools or end the conversation.
    """
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return "__end__"

workflow = StateGraph(AgentState)

workflow.add_node("chatbot", chatbot)
workflow.add_node("tools", tools_node_execution)

workflow.set_entry_point("chatbot")

workflow.add_conditional_edges(
    "chatbot",
    route_logic,
    {
        "tools": "tools",
        "__end__": END
    }
)

workflow.add_edge("tools", "chatbot")

graph = workflow
