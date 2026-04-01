# LocalLingo - Code Directory

This is the main development workspace for LocalLingo, a voice-enabled German language tutor.

## Quick Start

```bash
# 1. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install Ollama (macOS)
brew install ollama

# 4. Pull the base model
ollama pull mistral

# 5. Run the application
python src/main.py
```

## Folder Structure

```
code/
├── src/                 # Application source code
│   ├── stt/             # Speech-to-Text (Whisper)
│   ├── llm/             # LLM inference (Ollama)
│   ├── tts/             # Text-to-Speech (Piper)
│   ├── modes/           # Interaction modes (freeform, lessons, flashcards)
│   ├── ui/              # User interface (CLI, Gradio)
│   └── main.py          # Entry point
│
├── data/                # Data files
│   ├── raw/             # Raw audio files (gitignored)
│   ├── transcripts/     # Whisper transcriptions
│   ├── training/        # Formatted training data
│   ├── lessons/         # Lesson content
│   └── vocabulary/      # Flashcard decks
│
├── models/              # Model files (gitignored)
├── scripts/             # Utility scripts
├── training/            # Fine-tuning code (for GTX 5090)
├── tests/               # Test suite
└── requirements.txt     # Python dependencies
```

## Development Workflow

1. **Data Preparation** (scripts/)
   - Transcribe audio → `data/transcripts/`
   - Format for training → `data/training/`

2. **Fine-Tuning** (training/)
   - Run on GTX 5090 lab machine
   - Export to GGUF → `models/`

3. **Application Development** (src/)
   - Build voice pipeline
   - Implement interaction modes
   - Create UI

4. **Testing** (tests/)
   - Unit tests for each module
   - Integration tests for voice pipeline

## Environment Variables

Create a `.env` file (copy from `.env.example`):

```
OLLAMA_HOST=http://localhost:11434
WHISPER_MODEL=medium
PIPER_VOICE=de_DE-thorsten-high
```

## Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 16GB | 32GB |
| Storage | 20GB free | 50GB free |
| GPU | Not required | Apple Silicon M1+ |

## Related Documentation

- [Project Vision](../OC/agile/artifacts/01_architecture/PROJECT_VISION.md)
- [Product Backlog](../OC/agile/artifacts/01_architecture/PRODUCT_BACKLOG.md)
- [Technology Stack](../OC/agile/artifacts/01_architecture/TECHNOLOGY.md)
