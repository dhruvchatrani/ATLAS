from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import asyncio
from src.agent.graph import graph
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
import uvicorn
import os

from contextlib import asynccontextmanager

compiled_graph = None
memory_saver = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global compiled_graph, memory_saver
    async with AsyncSqliteSaver.from_conn_string("data/atlas_api.sqlite") as saver:
        memory_saver = saver
        compiled_graph = graph.compile(checkpointer=memory_saver)
        yield

app = FastAPI(
    title="ATLAS API", 
    description="Autonomous Tool-Linked Agent System Backend",
    lifespan=lifespan
)

class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default_user"

class ChatResponse(BaseModel):
    response: str
    plan: str
    scratchpad: str
    thread_id: str

@app.get("/")
def read_root():
    return {"status": "ATLAS Online", "version": "4.0.0-api"}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not compiled_graph:
        raise HTTPException(status_code=500, detail="Graph not compiled")
    
    config = {"configurable": {"thread_id": request.thread_id}}
    initial_state = {
        "messages": [HumanMessage(content=request.message)],
        "plan": "",
        "scratchpad": ""
    }
    
    try:
        result = await compiled_graph.ainvoke(initial_state, config)
        
        last_msg = result["messages"][-1]
        
        content = last_msg.content
        if isinstance(content, list):
            response_text = ""
            for item in content:
                if isinstance(item, dict) and "text" in item:
                    response_text += item["text"]
                elif isinstance(item, str):
                    response_text += item
            if not response_text:
                response_text = str(content)
        else:
            response_text = str(content)
        
        return ChatResponse(
            response=response_text,
            plan=result.get("plan", "No active plan."),
            scratchpad=result.get("scratchpad", "No active thoughts."),
            thread_id=request.thread_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history/{thread_id}")
async def get_history(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    state = await compiled_graph.aget_state(config)
    if not state or not state.values:
        return {"messages": []}
    
    messages = []
    for m in state.values.get("messages", []):
        role = "user" if isinstance(m, HumanMessage) else "assistant"
        messages.append({"role": role, "content": m.content})
    
    return {"messages": messages}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
