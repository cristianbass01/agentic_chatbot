import redis
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from crewai import Crew

# Local imports
from config import logger
from models import Query, ClearHistory
from redis_utils import (
    lifespan_func, 
    get_chat_history, 
    save_chat_history, 
    delete_chat_history
)
from crew_setup import research_crew

# --- FastAPI App Setup ---
app = FastAPI(
    title="Chatbot API",
    description="A chatbot using CrewAI, Search Tool and history",
    lifespan=lifespan_func
)

# --- API Endpoints ---

@app.get("/")
def read_root():
    """Root endpoint to check if the API is running."""
    return JSONResponse(
        status_code = 200,
        content = {"status": "CrewAI Chatbot API is running"}
    )

@app.post("/chat")
def run_chat(query: Query, request: Request):
    """
    Main chat endpoint.
    1. Gets history (if available)
    2. Conditionally builds the history context
    3. Creates and runs the Crew
    4. Saves new history (if available)
    """
    r: redis.Redis | None = request.app.state.redis 
    history_list = get_chat_history(r, query.session_id)
    
    history_context_str = "" # Start with an empty string

    if history_list:
        # If we have history, format it into a block
        history_str = "\n".join(history_list)
        history_context_str = (
            "Based on this past chat history:\n---\n"
            f"{history_str}\n"
            "---\n\n"
        )
    # If history_list is empty, history_context_str remains ""

    try:
        # 1. Prepare the inputs
        crew_inputs = {
            "history_context": history_context_str, # Pass the formatted block
            "question": query.question
        }

        # 2. Pass them to kickoff()
        output_object = research_crew.kickoff(
            inputs=crew_inputs,
            opik_args={
                "trace": {
                    # This groups all traces from this session into one "thread"
                    "thread_id": query.session_id,
                    
                    # Custom key-value pair to this specific trace.
                    "properties": {
                        "session_id": query.session_id
                    }
                }
            }
        )

        result = output_object.raw

        logger.info(f"Crew kickoff successful for session: {query.session_id}")
    except Exception as e:
        logger.error(f"Crew kickoff failed for session {query.session_id}: {e}")
        return JSONResponse(
            status_code = 500,
            content = {"error": "An error occurred while processing your request."}
        )
    
    save_chat_history(r, query.session_id, query.question, result, history_list)
        
    return JSONResponse(
        status_code = 200, 
        content = {"response": result}
        )

@app.post("/chat/clear")
def clear_history_endpoint(body: ClearHistory, request: Request):
    """
    An endpoint to clear the history for a specific session_id.
    """
    r: redis.Redis | None = request.app.state.redis
    
    status_code, message = delete_chat_history(r, body.session_id)
    
    if status_code == 200:
        content = {"status": message, "session_id": body.session_id}
    else:
        content = {"error": message}
        
    return JSONResponse(
        status_code=status_code,
        content=content
    )
