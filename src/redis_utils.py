import json
import redis
from contextlib import asynccontextmanager
from fastapi import FastAPI

from config import REDIS_URL, REDIS_EXPIRATION_SECONDS, HISTORY_MAX_MESSAGES, logger

# --- Redis Connection Lifespan ---
@asynccontextmanager
async def lifespan_func(app: FastAPI):
    """
    Manages the Redis connection pool for the FastAPI app.
    The connection is available at `app.state.redis`.
    """
    logger.info("Connecting to Redis...")
    try:
        pool = redis.ConnectionPool.from_url(
            REDIS_URL, 
            decode_responses=True # So we don't have to .decode()
        )
        redis_client = redis.Redis(connection_pool=pool)
        redis_client.ping()
        app.state.redis = redis_client
        logger.info("Successfully connected to Redis!")
    except redis.exceptions.ConnectionError as e:
        logger.warning(f"Could not connect to Redis: {e}")
        logger.warning("The app will run without history features.")
        app.state.redis = None # App runs in degraded mode
    
    yield # App runs here
    
    # Code to run on shutdown
    if app.state.redis:
        logger.info("Closing Redis connection...")
        app.state.redis.close()

# --- Redis History Functions ---
def get_chat_history(r: redis.Redis | None, session_id: str) -> list[str]:
    """
    Retrieves and truncates chat history from Redis.
    Returns an empty list if Redis is unavailable or no history exists.
    """
    if not r:
        return [] # Return empty history if Redis is down

    # Create the key to retrieve the history
    history_key = f"chat_history:{session_id}"
    
    try:
        raw_history = r.get(history_key)
        if not raw_history:
            return []
        
        history_list = json.loads(raw_history)
        
        # Truncate to the max allowed messages (get the most recent messages)
        if len(history_list) > HISTORY_MAX_MESSAGES:
            history_list = history_list[-HISTORY_MAX_MESSAGES:]
            
        return history_list
        
    except redis.exceptions.RedisError as e:
        logger.error(f"Redis GET error: {e}. Running without history for this request.")
        return []
    except json.JSONDecodeError as e:
        logger.error(f"Corrupted history in Redis: {e}. Clearing and starting fresh.")
        try:
            r.delete(history_key) # Delete corrupted data
        except redis.exceptions.RedisError as re:
            logger.error(f"Could not delete corrupted key: {re}")
        return []

def save_chat_history(r: redis.Redis | None, session_id: str, new_question: str, new_answer: str, history_list: list[str]):
    """
    Saves the updated chat history back to Redis.
    It truncates the list before saving.
    """
    if not r:
        return

    # Create the key to retrieve the history
    history_key = f"chat_history:{session_id}"
    
    # Append new exchanges
    history_list.append(f"User: {new_question}")
    history_list.append(f"AI: {new_answer}")
    
    # Truncate again before saving, to ensure we don't save more than the limit
    if len(history_list) > HISTORY_MAX_MESSAGES:
        history_list = history_list[-HISTORY_MAX_MESSAGES:]
    
    try:
        # Save the updated list as a JSON string
        r.set(history_key, json.dumps(history_list))
        r.expire(history_key, REDIS_EXPIRATION_SECONDS)
    except redis.exceptions.RedisError as e:
        # Non-fatal. The user got their answer, but we couldn't save.
        logger.error(f"Redis SET error: {e}. Could not save history for this request.")


def delete_chat_history(r: redis.Redis | None, session_id: str) -> tuple[int, str]:
    """
    Deletes the chat history for a given session_id from Redis.

    Returns:
        tuple[int, str]: A tuple of (status_code, message)
    """
    if not r:
        logger.warning(f"Attempt to clear history for {session_id} failed: Redis not connected.")
        return (503, "History feature is not available (Redis not connected)")

    history_key = f"chat_history:{session_id}"
    
    try:
        r.delete(history_key)
        logger.info(f"History cleared for session: {session_id}")
        return (200, "history cleared")
    except redis.exceptions.RedisError as e:
        logger.error(f"Error clearing history for {session_id}: {e}")
        return (500, "Failed to clear history")
