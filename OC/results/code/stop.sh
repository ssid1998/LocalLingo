#!/bin/bash
# ============================================================
# LocalLingo - Stop Script (Mac/Linux)
# ============================================================
# Stops any running LocalLingo processes
# ============================================================

echo "🛑 Stopping LocalLingo..."

# Kill any Python processes running our scripts
pkill -f "voice_pipeline_demo.py" 2>/dev/null && echo "   Stopped voice pipeline" || true
pkill -f "transcribe.py" 2>/dev/null && echo "   Stopped transcription" || true

# Kill any process on port 8000 (if we use a web server later)
lsof -ti:8000 | xargs kill -9 2>/dev/null && echo "   Freed port 8000" || true

echo "✅ LocalLingo stopped"
