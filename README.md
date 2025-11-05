# AI Chatbot with Local LLM, CrewAI & Search Agent

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)](https://www.python.org/downloads/release/python-3110/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0-05998b.svg)](https://fastapi.tiangolo.com/)
[![CrewAI](https://img.shields.io/badge/CrewAI-0.28.8-orange.svg)](https://crewai.com/)
[![Docker](https://img.shields.io/badge/Docker-blue?logo=docker&logoColor=white)](https://www.docker.com/)

This project is a fully containerized, intelligent chatbot powered by local Large Language Models (LLMs) and a CrewAI agent. It uses FastAPI for the API, Redis for chat history, and DuckDuckGo for real-time web search capabilities.

The entire application is orchestrated with Docker Compose, allowing for a "one-command" setup.

## 🚀 Core Features

* **Local LLM:** Runs `ollama/llama3.1:8b` in a Docker container, ensuring data privacy and no API costs.
* **Search-Enabled Agent:** A CrewAI agent with a custom search tool (`ddgs`) can access real-time, up-to-date information from the web to answer questions.
* **Conversation History:** Chat history is persisted in a Redis database, allowing the agent to have contextual, multi-turn conversations.
* **Async API:** Built with **FastAPI**, providing a high-performance, asynchronous API with interactive documentation.
* **Fully Containerized:** The entire stack (FastAPI, Ollama, Redis) is managed by `docker-compose.yml`, including a `ollama_entrypoint.sh` script to automatically pull the model on startup.
* **Observability:** Integrated with **Comet Opik** for tracing and visualizing the agent's execution flow.

## ⚙️ Tech Stack

* **Backend:** FastAPI, Uvicorn
* **AI Orchestration:** CrewAI
* **LLM Serving:** Ollama
* **Database:** Redis
* **Search:** DuckDuckGo (`ddgs`)
* **Containerization:** Docker, Docker Compose
* **Observability:** Opik (from Comet)
* **Configuration:** Pydantic, python-dotenv

## 🛠️ How to Run

### Prerequisites

1.  **Docker & Docker Compose:** [Install Docker Desktop](https://www.docker.com/products/docker-desktop/).
2.  **NVIDIA GPU (Recommended):** To run the LLM with GPU acceleration, you must have the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html) installed.
3.  **Comet Account:** You will need a **free** Comet account to get the Opik tracing keys.
    * `OPIK_API_KEY`: Found in the Comet account settings.
    * `OPIK_WORKSPACE`: This is the **Comet username**.
    * `OPIK_PROJECT_NAME`: A name for the project (e.g., "crewai-chatbot").

### Steps

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/cristianbass01/agentic_chatbot.git
    cd agentic_chatbot
    ```

2.  **Create `.env` File:**
    * Rename `.env.example` to `.env`.
    * Open `.env` and add your **Opik API Key** and **Workspace** name. The other values are pre-configured for the Docker network.

3.  **Build and Run the Containers:**
    * Open a terminal in the project's root directory.
    * Run the following command:
        ```bash
        docker-compose up --build -d
        ```
    * This will build the `app` image, pull `redis` and `ollama`, and start all services.
    * **Patience:** On first launch, the `ollama` container will download the `llama3.1:8b` model, which can take several minutes.

4.  **Test the API:**
    * Your API is now running! Open your web browser and go to **`http://localhost:8000/docs`**.
    * You will see the FastAPI interactive documentation.
    * Test the `/chat` endpoint with a `session_id` and a `question`:

        ```json
        {
          "question": "What is the latest news about CrewAI?",
          "session_id": "user-123"
        }
        ```

5.  **Check Tracing:**
    * Log in to your Comet account to see the full Opik trace of your agent's execution.

## API Endpoints

* `GET /`: Root endpoint to check if the API is running.
* `POST /chat`: The main endpoint to ask questions.
* `POST /chat/clear`: Clears the history for a specific `session_id`.

## ⭐️ Future Improvements

* Add a simple frontend (e.g., Streamlit or React).
* Expand the CrewAI team with more specialized agents.
* Implement vector storage for long-term memory.