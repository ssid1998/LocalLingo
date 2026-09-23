#!/bin/bash
# Start the local LocalLingo tutor.
# Usage: ./start.sh [--background]

set -e
cd "$(dirname "$0")"

OLLAMA_HOST="http://127.0.0.1:11434"
PORT="${PORT:-8000}"
export GGML_METAL_MEMORY_CACHE="${GGML_METAL_MEMORY_CACHE:-off}"
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-8}"
export USE_OLLAMA="${USE_OLLAMA:-1}"
export OLLAMA_MODEL="${OLLAMA_MODEL:-jobautomation/OpenEuroLLM-German}"

ensure_ollama_running() {
  if curl -s -m 2 "$OLLAMA_HOST/api/tags" >/dev/null 2>&1; then
    echo "[ollama] Already running at $OLLAMA_HOST"
    return 0
  fi

  echo "[ollama] Not running, attempting to start..."
  if [[ "$(uname -s)" == "Darwin" ]] && [[ -d "/Applications/Ollama.app" ]]; then
    echo "[ollama] Launching macOS Ollama app..."
    open -a Ollama
  elif command -v ollama >/dev/null 2>&1; then
    echo "[ollama] Starting 'ollama serve' in background..."
    nohup ollama serve > ollama.log 2>&1 &
    echo $! > .ollama.pid
  else
    echo "[ollama] WARNING: Ollama not found."
    echo "[ollama] Install from https://ollama.com/download or make sure 'ollama' is on PATH."
    return 0
  fi

  echo "[ollama] Waiting for Ollama to become ready (up to 60s)..."
  for i in $(seq 1 60); do
    if curl -s -m 2 "$OLLAMA_HOST/api/tags" >/dev/null 2>&1; then
      echo "[ollama] Ready after ${i}s."
      return 0
    fi
    sleep 1
  done
  echo "[ollama] WARNING: Ollama did not become ready in 60s."
  echo "[ollama] Continuing; tutor calls will fail until Ollama responds."
}

ensure_ollama_model() {
  if ! command -v ollama >/dev/null 2>&1; then
    return 0
  fi
  if ! curl -s -m 2 "$OLLAMA_HOST/api/tags" >/dev/null 2>&1; then
    return 0
  fi
  if ollama list 2>/dev/null | awk 'NR>1 {print $1}' | grep -qx "$OLLAMA_MODEL"; then
    echo "[ollama] Model '$OLLAMA_MODEL' already pulled."
    return 0
  fi
  echo "[ollama] Pulling model '$OLLAMA_MODEL' (first run may take a while)..."
  ollama pull "$OLLAMA_MODEL" || echo "[ollama] WARNING: failed to pull model."
}

stop_existing_server() {
  pkill -f "uvicorn backend.app.main:app" 2>/dev/null || true
  lsof -ti:"$PORT" | xargs kill -9 2>/dev/null || true
  sleep 1
}

run_server_loop() {
  if [[ ! -f ".venv/bin/activate" ]]; then
    echo "Missing .venv. Create it with: python3 -m venv .venv"
    echo "Then install dependencies from Code/requirements.txt."
    exit 1
  fi

  source .venv/bin/activate
  echo "Starting LocalLingo server on http://localhost:${PORT}"
  echo "Server will auto-restart if it crashes."
  echo ""

  trap 'echo ""; echo "Stopping LocalLingo server."; exit 0' INT TERM

  while true; do
    echo "[$(date '+%H:%M:%S')] Starting uvicorn..."
    python -m uvicorn backend.app.main:app --app-dir Code --host 127.0.0.1 --port "$PORT" || true
    echo ""
    echo "[$(date '+%H:%M:%S')] Server exited. Restarting in 3 seconds..."
    echo ""
    sleep 3
  done
}

ensure_ollama_running
ensure_ollama_model
stop_existing_server

if [[ "$1" == "--background" ]]; then
  echo "Starting tutor server in background..."
  run_server_loop > server.log 2>&1 &
  echo $! > .server.pid
  sleep 2
  if lsof -ti:"$PORT" >/dev/null 2>&1; then
    echo "Tutor server started on http://localhost:${PORT}"
    echo "Logs: tail -f server.log"
  else
    echo "Server did not start correctly. Check server.log"
  fi
  exit 0
fi

echo "Starting tutor server in foreground (live logs enabled)."
echo "Press Ctrl+C to stop."
run_server_loop
