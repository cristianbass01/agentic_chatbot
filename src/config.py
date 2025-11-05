import os
import logging
from dotenv import load_dotenv

# Set the debug option
DEBUG = True

# Load environment variables from .env file
load_dotenv()

# --- Service Configuration ---
OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# --- Model Configuration ---
MODEL = os.getenv("MODEL", "ollama/llama3.1:8b")

# --- Redis Configuration ---
REDIS_EXPIRATION_SECONDS = int(os.getenv("REDIS_EXPIRATION_SECONDS", 86400))  # 24h
HISTORY_MAX_MESSAGES = int(os.getenv("HISTORY_MAX_MESSAGES", 20))  # 10 Q&A pairs

# --- Tracing Configuration ---
OPIK_PROJECT_NAME = os.getenv("OPIK_PROJECT_NAME", "crewai-chatbot")

# --- Logging Setup ---
def get_logger(name: str) -> logging.Logger:
    """Configures and returns a logger."""
    logger = logging.getLogger(name)
    log_level = logging.DEBUG if DEBUG else logging.INFO
    logger.setLevel(log_level)
    
    # Basic console handler if no handlers are configured
    if not logger.handlers:
        stream_handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
        
    return logger

logger = get_logger("chatbot")
