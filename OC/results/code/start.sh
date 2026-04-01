#!/bin/bash
# ============================================================
# LocalLingo - Start Script (Mac/Linux)
# ============================================================
# Starts the LocalLingo voice pipeline demo
# ============================================================

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Stop any existing processes first
./stop.sh 2>/dev/null

echo ""
echo "========================================"
echo "   LocalLingo - Voice Pipeline Demo"
echo "========================================"
echo ""

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama not found!"
    echo "   Please install from: https://ollama.ai/download"
    exit 1
fi

# Check if Ollama is running, start if not
if ! pgrep -x "ollama" > /dev/null && ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "📍 Starting Ollama service..."
    ollama serve &>/dev/null &
    sleep 3
fi

# Check if required model is available
if ! ollama list 2>/dev/null | grep -q "mistral"; then
    echo "📍 Downloading Mistral model (this may take a few minutes)..."
    ollama pull mistral-nemo
fi

# Run the voice pipeline demo
echo "🎤 Starting voice pipeline demo..."
echo "   Press Ctrl+C to stop"
echo ""
python3 src/voice_pipeline_demo.py "$@"
