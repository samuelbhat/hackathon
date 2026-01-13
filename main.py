from fastapi import FastAPI
from sse_starlette.sse import EventSourceResponse
from pydantic import BaseModel
from typing import AsyncIterator, Optional
import os
from dotenv import load_dotenv
import json
import asyncio

# Load environment variables
load_dotenv()

app = FastAPI(title="LangChain LangGraph Gemini Streaming API")

# Import agent graph
try:
    from agent_graph import process_user_query, app as agent_graph_app
    AGENT_GRAPH_AVAILABLE = True
except ImportError as e:
    AGENT_GRAPH_AVAILABLE = False
    print(f"Warning: Agent graph not available: {e}")

# Request/Response models
class PromptRequest(BaseModel):
    prompt: str
    stream: bool = True
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = None


class PromptResponse(BaseModel):
    response: str
    status: str = "success"


@app.get("/")
async def root():
    return {
        "message": "FastAPI LangChain LangGraph Gemini Streaming API",
        "endpoints": {
            "POST /chat": "Send a prompt and receive streaming response",
            "POST /chat/sync": "Send a prompt and receive non-streaming response",
            "POST /analyze": "Analyze client health using agent graph",
            "POST /analyze/stream": "Stream client health analysis",
            "GET /health": "Health check endpoint"
        },
        "agent_graph_available": AGENT_GRAPH_AVAILABLE
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "fastapi-langchain-gemini"}


@app.post("/chat")
async def chat_stream(request: PromptRequest) -> EventSourceResponse:
    """
    Stream chat responses using LangChain and Gemini.
    This endpoint streams the response as Server-Sent Events (SSE).
    """
    async def generate_stream() -> AsyncIterator[str]:
        try:
            # Import here to avoid errors if packages aren't installed yet
            from langchain_google_genai import ChatGoogleGenerativeAI
            from langchain_core.messages import HumanMessage
            
            # Initialize Gemini model
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                yield f"data: {json.dumps({'error': 'GOOGLE_API_KEY not found in environment variables'})}\n\n"
                return
            
            llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash",
                google_api_key=api_key,
                temperature=request.temperature,
                streaming=True
            )
            
            # Create messages
            messages = [HumanMessage(content=request.prompt)]
            
            # Stream the response
            async for chunk in llm.astream(messages):
                if chunk.content:
                    yield f"data: {json.dumps({'content': chunk.content, 'type': 'chunk'})}\n\n"
            
            # Send completion signal
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
            
        except ImportError as e:
            yield f"data: {json.dumps({'error': f'Import error: {str(e)}. Please install required packages.'})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return EventSourceResponse(generate_stream())


@app.post("/chat/sync", response_model=PromptResponse)
async def chat_sync(request: PromptRequest):
    """
    Non-streaming chat endpoint for synchronous responses.
    """
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        from langchain_core.messages import HumanMessage
        
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            return PromptResponse(
                response="Error: GOOGLE_API_KEY not found in environment variables",
                status="error"
            )
        
        llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=api_key,
            temperature=request.temperature,
            streaming=False
        )
        
        messages = [HumanMessage(content=request.prompt)]
        response = await llm.ainvoke(messages)
        
        return PromptResponse(
            response=response.content,
            status="success"
        )
        
    except ImportError as e:
        return PromptResponse(
            response=f"Import error: {str(e)}. Please install required packages.",
            status="error"
        )
    except Exception as e:
        return PromptResponse(
            response=str(e),
            status="error"
        )


@app.post("/analyze", response_model=PromptResponse)
async def analyze_clients(request: PromptRequest):
    """
    Analyze client health using the agent graph.
    This endpoint processes user queries through the complete agent pipeline.
    """
    if not AGENT_GRAPH_AVAILABLE:
        return PromptResponse(
            response="Error: Agent graph is not available. Please check dependencies.",
            status="error"
        )
    
    try:
        # Process the user query through the agent graph
        # Run in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            process_user_query,
            request.prompt
        )
        
        return PromptResponse(
            response=response,
            status="success"
        )
        
    except Exception as e:
        return PromptResponse(
            response=f"Error processing query: {str(e)}",
            status="error"
        )


@app.post("/analyze/stream")
async def analyze_clients_stream(request: PromptRequest) -> EventSourceResponse:
    """
    Stream client health analysis using the agent graph.
    This endpoint streams the analysis as it progresses through the agent pipeline.
    """
    if not AGENT_GRAPH_AVAILABLE:
        async def error_stream():
            yield f"data: {json.dumps({'error': 'Agent graph is not available. Please check dependencies.'})}\n\n"
        return EventSourceResponse(error_stream())
    
    async def generate_analysis_stream() -> AsyncIterator[str]:
        try:
            from langchain_core.messages import HumanMessage
            from agent_graph import load_data_files, app as agent_graph_app
            
            # Load data
            loop = asyncio.get_event_loop()
            api_usage_data, jira_data = await loop.run_in_executor(None, load_data_files)
            
            # Create initial state
            state_input = {
                "user_prompt": request.prompt,
                "messages": [HumanMessage(content=request.prompt)],
                "selected_company_ids": [],
                "company_data": [],
                "api_usage_data": api_usage_data,
                "jira_data": jira_data,
                "tools_input": {},
                "tools_output": {},
                "agent_signals": {},
                "usage_analysis": None,
                "jira_analysis": None,
                "final_health_report": None,
                "final_response": None
            }
            
            # Stream the graph execution
            async for chunk in agent_graph_app.astream(state_input):
                # Send progress updates
                if chunk:
                    for node_name, node_output in chunk.items():
                        if node_output:
                            yield f"data: {json.dumps({'node': node_name, 'status': 'processing', 'type': 'progress'})}\n\n"
                    
                    # Check if we have final response
                    for key in chunk.keys():
                        if "response_refinement" in key:
                            final_state = chunk.get(key, {})
                            if isinstance(final_state, dict):
                                final_response = final_state.get("final_response")
                                if final_response:
                                    # Stream the response in chunks
                                    words = final_response.split()
                                    for i in range(0, len(words), 10):  # Send 10 words at a time
                                        chunk_text = " ".join(words[i:i+10])
                                        yield f"data: {json.dumps({'content': chunk_text + ' ', 'type': 'chunk'})}\n\n"
            
            # Send completion
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e), 'type': 'error'})}\n\n"
    
    return EventSourceResponse(generate_analysis_stream())


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

