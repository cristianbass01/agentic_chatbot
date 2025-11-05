#!/bin/bash
set -e

# Start Ollama serve in the background
/bin/ollama serve &
# Record the process ID
pid=$!

echo "Waiting for Ollama server to start..."
# Wait for the server to be ready
sleep 5

MODELS=(
  "llama3.1:8b"
)

for model in "${MODELS[@]}"; do
  echo "--- Pulling '${model}' ---"
  /bin/ollama pull "$model"
  echo "--- Model '${model}' pull complete ---"
done

# Wait for the background Ollama server process to finish
# This will keep the container running
wait $pid