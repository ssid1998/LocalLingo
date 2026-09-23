#!/bin/bash
# Stop local tutor server.
# Also stops Ollama if start.sh launched it via 'ollama serve'.

cd "$(dirname "$0")"

echo "Stopping tutor server..."
if [[ -f .server.pid ]]; then
  SERVER_PID=$(cat .server.pid)
  if kill -0 "$SERVER_PID" 2>/dev/null; then
    kill "$SERVER_PID" 2>/dev/null || true
  fi
  rm -f .server.pid
fi

pkill -f "uvicorn backend.app.main:app" 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

# Stop Ollama only if start.sh started it via 'ollama serve'.
# If the user already had the macOS Ollama app running, leave it alone.
if [[ -f .ollama.pid ]]; then
  OLLAMA_PID=$(cat .ollama.pid)
  if kill -0 "$OLLAMA_PID" 2>/dev/null; then
    echo "Stopping Ollama (PID $OLLAMA_PID)..."
    kill "$OLLAMA_PID" 2>/dev/null || true
  fi
  rm -f .ollama.pid
fi

if lsof -ti:8000 >/dev/null 2>&1; then
  echo "Some server process is still running on port 8000."
else
  echo "Tutor server stopped."
fi
