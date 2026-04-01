# Technology Stack: LocalLingo

**Version:** 1.0
**Created:** 2026-04-01
**Phase:** 01_architecture

---

## Overview

This document explains the technology choices for LocalLingo in plain English. Each choice includes **what** it is, **why** we chose it, and **what alternatives** we considered.

> **For Beginners:** If you're new to AI/ML, start with the Glossary at the bottom of this document. It explains all the technical terms in simple language.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           LocalLingo System                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│    ┌──────────────┐                                                      │
│    │     USER     │                                                      │
│    │  (speaks)    │                                                      │
│    └──────┬───────┘                                                      │
│           │ audio                                                        │
│           ▼                                                              │
│    ┌──────────────┐     ┌──────────────┐     ┌──────────────┐           │
│    │   WHISPER    │     │  FINE-TUNED  │     │    PIPER     │           │
│    │    (STT)     │────▶│     LLM      │────▶│    (TTS)     │           │
│    │              │text │              │text │              │           │
│    │  "medium"    │     │  Mistral 7B  │     │   German     │           │
│    │   ~1-3s      │     │    ~2-4s     │     │   ~0.5s      │           │
│    └──────────────┘     └──────────────┘     └──────────────┘           │
│                                │                     │                   │
│                                │                     │ audio             │
│                                ▼                     ▼                   │
│                         ┌──────────────┐     ┌──────────────┐           │
│                         │   OLLAMA     │     │   SPEAKER    │           │
│                         │  (Runtime)   │     │   (output)   │           │
│                         └──────────────┘     └──────────────┘           │
│                                                                          │
├─────────────────────────────────────────────────────────────────────────┤
│  TRAINING PIPELINE (GTX 5090)                                            │
│  ┌────────────┐    ┌────────────┐    ┌────────────┐    ┌────────────┐   │
│  │  Pimsleur  │───▶│  Whisper   │───▶│  Unsloth   │───▶│   GGUF     │   │
│  │   Audio    │    │ Transcribe │    │  QLoRA     │    │  Export    │   │
│  └────────────┘    └────────────┘    └────────────┘    └────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### 1. Base LLM: Mistral 7B (or Llama 3 8B)

| Aspect | Details |
|--------|---------|
| **What It Is** | A Large Language Model with 7 billion parameters that can understand and generate text |
| **Why We Chose It** | Best balance of quality, speed, and memory usage for MacBook M2 Max |
| **Memory Required** | ~8-10 GB with Q8 quantization |
| **Speed** | ~15-30 tokens/second on M2 Max |
| **Multilingual** | Good German support out of the box |

**Alternatives Considered:**

| Model | Why Not Chosen |
|-------|----------------|
| GPT-4 / Claude | Cloud-only, defeats "local" purpose |
| Llama 2 70B | Too large for MacBook (needs ~40GB) |
| Phi-3 Mini (3.8B) | Smaller = faster, but weaker German |
| Gemma 2B | Good for edge, but too weak for primary demo |

**Teaching Moment:** 
> Model size (7B = 7 billion parameters) is like brain size. Bigger models are smarter but slower and hungrier for memory. 7B is the "sweet spot" for running on a good laptop while still being smart enough to teach German.

---

### 2. Fine-Tuning: QLoRA via Unsloth

| Aspect | Details |
|--------|---------|
| **What It Is** | A technique to teach the LLM new skills without retraining the whole model |
| **Why We Chose It** | Uses only ~8-12GB VRAM instead of 80GB+ for full fine-tuning |
| **Training Time** | ~4-8 hours for our dataset on GTX 5090 |
| **Quality** | 95%+ of full fine-tuning quality at 10% of the cost |

**How QLoRA Works (Simple Explanation):**
> Imagine the LLM is a library with millions of books. Full fine-tuning would rewrite every book. QLoRA instead adds sticky notes to existing pages—much faster and cheaper, but achieves similar results for specific tasks.

**Alternatives Considered:**

| Method | Why Not Chosen |
|--------|----------------|
| Full Fine-Tuning | Needs 80GB+ VRAM, not available |
| Prompt Engineering Only | Works but less effective than fine-tuning |
| LoRA (not Quantized) | Uses more memory than QLoRA |

---

### 3. Quantization: GGUF Format (Q8 for MacBook)

| Aspect | Details |
|--------|---------|
| **What It Is** | Compressing the model to use less memory while maintaining quality |
| **Why We Chose It** | Q8 = 8-bit precision = ~50% smaller than original, minimal quality loss |
| **File Size** | ~8GB for Mistral 7B Q8 (vs. ~14GB uncompressed) |
| **Quality Loss** | <2% degradation in output quality |

**Quantization Levels Explained:**

| Level | Size | Quality | Use Case |
|-------|------|---------|----------|
| Q8 | ~8GB | Excellent | MacBook (our choice) |
| Q6 | ~6GB | Very Good | MacBook (if memory tight) |
| Q4 | ~4GB | Good | Jetson Nano (future) |
| Q2 | ~2GB | Acceptable | Raspberry Pi (future) |

**Teaching Moment:**
> Quantization is like JPEG compression for images. A Q8 model is like a high-quality JPEG—slightly smaller than the original with almost no visible difference. Q2 is like a heavily compressed JPEG—much smaller but noticeably blurry.

---

### 4. Inference Runtime: Ollama

| Aspect | Details |
|--------|---------|
| **What It Is** | A tool that makes it easy to run LLMs on your Mac or PC |
| **Why We Chose It** | Simple setup, great Mac support, handles model loading automatically |
| **Installation** | One command: `brew install ollama` |
| **API** | Simple HTTP API for integration |

**Alternatives Considered:**

| Tool | Why Not Chosen |
|------|----------------|
| llama.cpp | More control but harder to set up |
| LM Studio | GUI-focused, less scriptable |
| vLLM | Server-focused, overkill for single-user |

---

### 5. Speech-to-Text: Whisper (Medium)

| Aspect | Details |
|--------|---------|
| **What It Is** | OpenAI's speech recognition AI that converts voice to text |
| **Why We Chose It** | Best accuracy for multilingual input, runs locally |
| **Model Size** | "Medium" = ~1.5GB, good balance of speed/accuracy |
| **Latency** | ~1-3 seconds for typical utterances |
| **Languages** | Handles both English and German seamlessly |

**Whisper Model Sizes:**

| Model | Size | Speed | Accuracy | Our Choice |
|-------|------|-------|----------|------------|
| tiny | 75MB | Very Fast | Low | No |
| base | 150MB | Fast | Medium | No |
| small | 500MB | Medium | Good | Maybe |
| **medium** | 1.5GB | Medium | Very Good | **Yes** |
| large | 3GB | Slow | Excellent | No (too slow) |

**Teaching Moment:**
> We chose "medium" because it's the sweet spot. "Large" is more accurate but takes too long—users would wait 5+ seconds just for transcription. "Small" is faster but makes more mistakes with German umlauts.

---

### 6. Text-to-Speech: Piper

| Aspect | Details |
|--------|---------|
| **What It Is** | A fast, offline TTS system that can speak multiple languages |
| **Why We Chose It** | Fast (~0.5s), good German pronunciation, runs locally |
| **Voice Model** | `de_DE-thorsten-high` for German, `en_US-amy-medium` for English |
| **Quality** | Natural-sounding, not robotic |

**Alternatives Considered:**

| Tool | Why Not Chosen |
|------|----------------|
| macOS `say` | Only works on Mac, can't deploy to edge |
| Coqui TTS | Higher quality but slower |
| ElevenLabs | Cloud-only, not local |
| eSpeak | Fast but sounds robotic |

**Teaching Moment:**
> TTS quality matters for language learning. If the tutor sounds robotic, students won't learn natural pronunciation. Piper sounds human enough that students can mimic the speech patterns.

---

### 7. Training Hardware: NVIDIA GTX 5090

| Aspect | Details |
|--------|---------|
| **What It Is** | High-end GPU in the university lab |
| **Why We Need It** | Fine-tuning requires lots of VRAM; MacBook can't do it |
| **VRAM** | 24GB+ (assumed based on GTX 5090 specs) |
| **Training Time** | ~4-8 hours for our dataset |

**Why Not Train on MacBook?**
> Fine-tuning needs to load the model AND compute gradients simultaneously. This doubles memory requirements. A 7B model needs ~15GB just to load, plus another ~15GB for gradients = 30GB minimum. MacBook has 32GB unified, but it's shared with the OS. The GTX 5090 has dedicated VRAM just for training.

---

### 8. Demo Hardware: MacBook Pro M2 Max

| Aspect | Details |
|--------|---------|
| **What It Is** | Apple Silicon laptop with 32GB unified memory |
| **Why We Chose It** | Portable for demo, powerful enough for inference |
| **Unified Memory** | CPU and GPU share 32GB—efficient for ML |
| **Inference Speed** | ~15-30 tokens/second for Mistral 7B Q8 |

**Why Mac and Not Windows/Linux Laptop?**
> Apple Silicon (M1/M2/M3) has excellent ML performance because the CPU and GPU share memory. On a Windows laptop, you'd need a dedicated GPU, which adds cost and complexity. The M2 Max is essentially a portable ML workstation.

---

## Data Pipeline

### Training Data Sources

| Source | Content | Volume | Purpose |
|--------|---------|--------|---------|
| **Pimsleur Audio** | 30 hours of German lessons | ~300K words | Teaching style, conversations |
| **wasdas.com** | A1-A2 curriculum (32 topics) | ~50K words | Lesson structure, grammar |
| **Goethe Word Lists** | Official A1-A2 vocabulary | ~2K words | Vocabulary coverage (supplement) |

### Data Processing Pipeline

```
Pimsleur MP3s ──▶ Whisper Transcription ──▶ JSON Transcripts
                                                   │
                                                   ▼
wasdas.com ─────▶ Web Scraping ───────────▶ Curriculum JSON
                                                   │
                                                   ▼
                                          ┌────────────────┐
                                          │  Data Cleaning │
                                          │  & Formatting  │
                                          └────────┬───────┘
                                                   │
                                                   ▼
                                          ┌────────────────┐
                                          │ Training JSONL │
                                          │ (Alpaca Format)│
                                          └────────────────┘
```

---

## Latency Budget

Total target: **< 5 seconds** from speech end to audio start.

| Component | Target | Actual (Estimated) |
|-----------|--------|-------------------|
| Whisper STT | < 2.5s | ~1.5-2.5s |
| LLM Generation | < 2.0s | ~1.5-3.0s |
| Piper TTS | < 0.5s | ~0.3-0.5s |
| **Total** | **< 5.0s** | **~3.3-6.0s** |

**Risk:** We're close to the edge. If latency exceeds 5s consistently, we'll:
1. Use smaller Whisper model (small instead of medium)
2. Reduce max response length
3. Accept slightly longer latency for better quality

---

## Project Folder Structure

All code lives in the `code/` folder at the repository root:

```
code/
├── src/                       # Main application source code
│   ├── stt/                   # Speech-to-Text module
│   │   ├── __init__.py
│   │   └── whisper_stt.py     # Whisper integration
│   ├── llm/                   # LLM inference module
│   │   ├── __init__.py
│   │   └── ollama_client.py   # Ollama API wrapper
│   ├── tts/                   # Text-to-Speech module
│   │   ├── __init__.py
│   │   └── piper_tts.py       # Piper integration
│   ├── modes/                 # Interaction modes
│   │   ├── __init__.py
│   │   ├── freeform.py        # Freeform conversation
│   │   ├── lessons.py         # Structured lessons
│   │   └── flashcards.py      # Vocabulary quiz
│   ├── ui/                    # User interface
│   │   ├── __init__.py
│   │   ├── cli.py             # Command-line interface
│   │   └── gradio_app.py      # Web UI (optional)
│   ├── config.py              # Configuration management
│   └── main.py                # Application entry point
│
├── data/                      # Data files
│   ├── raw/                   # Raw audio (gitignored, large files)
│   ├── transcripts/           # Whisper output
│   ├── training/              # Formatted training data
│   ├── lessons/               # Lesson content JSON
│   └── vocabulary/            # Flashcard decks
│
├── models/                    # Model files (gitignored)
│   └── .gitkeep               # Placeholder
│
├── scripts/                   # Utility scripts
│   ├── transcribe.py          # Batch transcription
│   ├── prepare_data.py        # Data formatting
│   ├── scrape_wasdas.py       # Curriculum scraper
│   ├── export_model.py        # GGUF conversion
│   └── benchmark.py           # Latency testing
│
├── training/                  # Fine-tuning (runs on GTX 5090)
│   ├── config.yaml            # Unsloth/Axolotl config
│   ├── train.py               # Training script
│   └── evaluate.py            # Model evaluation
│
├── tests/                     # Test suite
│   ├── test_stt.py
│   ├── test_llm.py
│   ├── test_tts.py
│   └── test_integration.py
│
├── .env.example               # Environment template
├── requirements.txt           # Python dependencies
├── setup.sh                   # One-click setup
└── README.md                  # Getting started guide
```

### File Locations Quick Reference

| What | Where |
|------|-------|
| Main app entry | `code/src/main.py` |
| Voice pipeline | `code/src/stt/`, `code/src/llm/`, `code/src/tts/` |
| Interaction modes | `code/src/modes/` |
| Training data | `code/data/training/` |
| Fine-tuning scripts | `code/training/` |
| Downloaded models | `code/models/` (gitignored) |
| Raw audio files | `code/data/raw/` (gitignored) |

---

## Security & Privacy

| Concern | Mitigation |
|---------|------------|
| **User Voice Data** | Never leaves device; processed locally |
| **Conversation History** | Stored locally only; cleared on exit |
| **No Cloud Calls** | All inference is local; works offline |
| **Model Weights** | Stored locally; no license violations |

---

## Glossary

| Term | Simple Explanation |
|------|-------------------|
| **LLM** | Large Language Model—an AI that understands and generates human language |
| **Parameters** | The "knowledge" of an AI, measured in billions (7B = 7 billion pieces of learned information) |
| **Fine-Tuning** | Teaching an existing AI new skills by showing it examples |
| **QLoRA** | A memory-efficient way to fine-tune models using "adapter" layers |
| **Quantization** | Compressing a model to use less memory (like JPEG for AI) |
| **GGUF** | A file format for compressed AI models that run on regular computers |
| **Inference** | When the AI generates a response (the "thinking" part) |
| **VRAM** | Video RAM—the memory on a graphics card, needed for AI training |
| **Whisper** | OpenAI's speech recognition AI |
| **TTS** | Text-to-Speech—converting written text into spoken audio |
| **Piper** | A fast, offline TTS tool |
| **Ollama** | A tool that makes running AI models easy on Mac/PC |
| **Token** | A chunk of text (roughly 3/4 of a word) that the AI processes |
| **Latency** | The delay between action and response |

---

*This technology document is designed to be readable by both experts and beginners. The glossary and "Teaching Moment" boxes help newcomers understand complex concepts.*
