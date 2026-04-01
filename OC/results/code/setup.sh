#!/bin/bash
# ============================================================
# LocalLingo - One-Click Setup Script (Mac/Linux)
# ============================================================
# This script sets up everything you need to run LocalLingo.
# Just run: ./setup.sh
# ============================================================

set -e  # Exit on any error

echo "========================================"
echo "   LocalLingo - Setup Script"
echo "========================================"
echo ""

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# ===== Step 1: Check Python =====
echo "📍 Step 1: Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1)
    echo "   ✅ Found: $PYTHON_VERSION"
else
    echo "   ❌ Python 3 not found!"
    echo "   Please install Python 3.11 or later from https://python.org"
    exit 1
fi

# ===== Step 2: Create Virtual Environment =====
echo ""
echo "📍 Step 2: Creating virtual environment..."
if [ -d "venv" ]; then
    echo "   ✅ Virtual environment already exists"
else
    python3 -m venv venv
    echo "   ✅ Virtual environment created"
fi

# ===== Step 3: Activate and Install Dependencies =====
echo ""
echo "📍 Step 3: Installing Python dependencies..."
source venv/bin/activate
pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
echo "   ✅ Dependencies installed"

# ===== Step 4: Check/Install Ollama =====
echo ""
echo "📍 Step 4: Checking Ollama..."
if command -v ollama &> /dev/null; then
    echo "   ✅ Ollama is installed"
else
    echo "   ⚠️  Ollama not found. Installing via Homebrew..."
    if command -v brew &> /dev/null; then
        brew install ollama
        echo "   ✅ Ollama installed"
    else
        echo "   ❌ Homebrew not found. Please install Ollama manually:"
        echo "      https://ollama.ai/download"
        exit 1
    fi
fi

# ===== Step 5: Download a test model =====
echo ""
echo "📍 Step 5: Checking for LLM model..."
if ollama list 2>/dev/null | grep -q "mistral"; then
    echo "   ✅ Mistral model already downloaded"
else
    echo "   ⚠️  Downloading Mistral 7B model (this may take a few minutes)..."
    ollama pull mistral
    echo "   ✅ Mistral model downloaded"
fi

# ===== Step 6: Create data directories =====
echo ""
echo "📍 Step 6: Creating data directories..."
mkdir -p data/raw/audio
mkdir -p data/transcripts
mkdir -p data/lessons
mkdir -p models
echo "   ✅ Directories created"

# ===== Done =====
echo ""
echo "========================================"
echo "   ✅ Setup Complete!"
echo "========================================"
echo ""
echo "To activate the environment, run:"
echo "   source venv/bin/activate"
echo ""
echo "To test Ollama, run:"
echo "   ollama run mistral 'Say hello in German'"
echo ""
echo "To start the voice pipeline demo, run:"
echo "   ./start.sh"
echo ""
