# LocalLingo - German Language Tutor

A local, offline German language tutor powered by AI. Learn German using the Pimsleur method with voice interaction.

## Quick Start

### Prerequisites
- **macOS** (Apple Silicon or Intel) or **Windows**
- **Python 3.11+** installed
- **Ollama** installed ([download here](https://ollama.ai/download))

### Run the Demo

**Mac/Linux:**
```bash
cd OC/results/code
./start.sh
```

**Windows:**
```bash
cd OC\results\code
start.bat
```

### Stop the Demo

**Mac/Linux:**
```bash
./stop.sh
```

**Windows:**
```bash
stop.bat
```

## What's Included (Sprint 1.1)

### Voice Pipeline Demo
A proof-of-concept showing the complete voice interaction loop:
- Speech-to-Text (Whisper)
- LLM Response (Ollama + Mistral)
- Text-to-Speech (Piper)

**Latency achieved: ~2.7 seconds** (target was <5 seconds)

### Transcription Script
Process audio files into JSON transcripts:
```bash
python scripts/transcribe.py --demo
python scripts/transcribe.py your_audio.mp3
```

### Curriculum Generator
Generate the A1-B1 German curriculum:
```bash
python scripts/curriculum_generator.py
```

## Project Structure

```
code/
├── src/                    # Application source code
│   └── voice_pipeline_demo.py
├── scripts/                # Utility scripts
│   ├── transcribe.py
│   └── curriculum_generator.py
├── data/
│   ├── lessons/           # Curriculum data
│   ├── transcripts/       # Audio transcriptions
│   └── raw/               # Raw audio files (gitignored)
├── models/                 # Downloaded models (gitignored)
├── docs/                   # Documentation
│   ├── MODEL_COMPARISON.md
│   └── LATENCY_REPORT.md
├── training/              # Fine-tuning code (future)
├── tests/                 # Test suite (future)
├── setup.sh               # One-click setup
├── start.sh / start.bat   # Start the demo
├── stop.sh / stop.bat     # Stop the demo
└── requirements.txt       # Python dependencies
```

## Documentation

- [Model Comparison Report](docs/MODEL_COMPARISON.md) - Evaluation of 5+ LLMs for German teaching
- [Latency Report](docs/LATENCY_REPORT.md) - Voice pipeline performance analysis

## Current Status

**Sprint 1.1: Foundation & Validation** - ✅ Complete

### What Works
- Voice pipeline demo with <3s latency
- Transcription script for audio files
- Curriculum structure (48 chapters: A1 + A2 + B1)
- Model comparison with recommendations

### Coming Next (Sprint 1.2)
- Fine-tuning environment setup
- Data cleaning and formatting
- Initial model fine-tuning

## License

This project is for educational purposes as part of a Bachelor's thesis on Local LLMs.
