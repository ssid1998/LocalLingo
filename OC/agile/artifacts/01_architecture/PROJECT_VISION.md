# Project Vision: LocalLingo (v2 - Technical Refinement)

**Date:** 2026-04-01
**Phase:** 01_architecture
**Status:** Technically Validated

---

## 1. Elevator Pitch

*For **German language learners at A1-A2 level** who want an **affordable, private, and interactive way to practice German**, **LocalLingo** is a **voice-enabled language tutor** that provides **conversational practice, structured lessons, and vocabulary drills powered by a locally-running fine-tuned LLM**. Unlike cloud-based solutions (Duolingo, ChatGPT) or expensive courses (Pimsleur), our product **runs entirely offline, respects user privacy, and demonstrates the viability of edge AI for education**.*

---

## 2. Technical Vision Statement

LocalLingo proves that **high-quality AI tutoring doesn't require the cloud**. By fine-tuning an open-source LLM on Pimsleur-style teaching data and deploying it locally, we create a responsive, private, and portable language learning experience.

### The Core Insight

> Traditional language apps either require constant internet (Duolingo, ChatGPT) or are static recordings (Pimsleur CDs). LocalLingo combines the **interactivity of AI** with the **privacy of local execution**.

### Technical Philosophy

| Principle | Implementation |
|-----------|----------------|
| **Privacy First** | All data stays on device; no cloud calls |
| **Latency Matters** | Voice response under 5 seconds feels conversational |
| **Teaching > Chatting** | Fine-tuned for pedagogy, not general conversation |
| **Graceful Degradation** | Text fallback if voice fails |

---

## 3. Business Goals (Unchanged)

| # | Goal | Success Metric |
|---|------|----------------|
| 1 | **Demonstrate Local LLM Expertise** | Successfully fine-tune a model on German teaching data |
| 2 | **Create a Functional Voice Tutor** | Working demo with all three interaction modes on MacBook |
| 3 | **Prove Edge Deployment Viability** | Model runs on Jetson Nano with documented performance (Post-MVP) |
| 4 | **Produce Comprehensive Documentation** | Report (technical), Manual (beginner-friendly), Presentation (demo-ready) |
| 5 | **Enable Replication** | Another student can follow the Manual and replicate the project |

---

## 4. Scope & Constraints (Refined)

### MVP Scope (3 Weeks)

| Area | Details |
|------|---------|
| **Language** | German only (A1-A2 level, 32 topics from wasdas.com curriculum) |
| **Interaction Modes** | Freeform conversation, Structured lessons (3-5 topics), Flashcards/Quiz |
| **Voice Pipeline** | Whisper (STT) → Fine-tuned LLM → Piper/macOS TTS |
| **Platform** | MacBook Pro M2 Max (primary demo platform) |
| **Training** | GTX 5090 lab machine with QLoRA fine-tuning |
| **Training Data** | 30 hours Pimsleur-style audio transcripts + wasdas.com content |
| **Documentation** | Report, Manual, Presentation |

### Post-MVP Scope (Future)

| Area | Details |
|------|---------|
| **Edge Deployment** | Jetson Nano (GPU-accelerated), Raspberry Pi 500 (CPU-only) |
| **Additional Lessons** | Expand from 3-5 to all 32 A1-A2 topics |
| **Advanced Features** | Spaced repetition, progress tracking, pronunciation scoring |

### Out of Scope

| Area | Reason |
|------|--------|
| **Other Languages** | Time constraint — German only for this project |
| **Levels Beyond A2** | Scope limitation — beginners only |
| **Mobile App** | No iOS/Android app — desktop/edge only |
| **Cloud Deployment** | Focus is on LOCAL LLMs |
| **Custom TTS Training** | Using existing TTS tools — no voice cloning |
| **Custom ASR Training** | Using Whisper as-is — no ASR fine-tuning |

### Constraints

| Constraint | Impact | Mitigation |
|------------|--------|------------|
| **Timeline** | 3 weeks — must prioritize ruthlessly | MVP-first approach; edge is post-MVP |
| **Solo Project** | All work done by one person | Reuse existing tools (Whisper, Ollama) |
| **Hardware** | MacBook M2 Max (32GB), Lab GTX 5090 | Optimized for these specific platforms |
| **Data** | 30 hours Pimsleur audio + wasdas.com | Sufficient for A1-A2 coverage |

### Risks (Updated with Mitigations)

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| **Transcription quality issues** | Medium | Medium | Use Whisper large model; manual spot-checks |
| **Fine-tuning doesn't improve teaching** | Medium | High | Start with strong base model; evaluate early; fallback to prompt engineering |
| **Voice pipeline latency too high** | Medium | High | Target <5s; optimize each component; accept text fallback |
| **Model too large for MacBook** | Low | High | Use 7B model with Q8 quantization; fits in 32GB |
| **wasdas.com licensing issues** | Low | Medium | Use structure only; supplement with open sources |
| **Time overrun** | High | High | Strict scope; MVP first, polish later |

---

## 5. Target Users (Unchanged)

### Primary User: German Learner

| Attribute | Description |
|-----------|-------------|
| **Level** | Complete beginner to elementary (A1-A2) |
| **Goal** | Practice conversational German affordably and privately |
| **Context** | Self-study, possibly offline or on limited hardware |
| **Pain Points** | Expensive courses, lack of speaking practice, privacy concerns with cloud AI |

### Secondary User: Manual Reader

| Attribute | Description |
|-----------|-------------|
| **Level** | Beginner to LLMs and AI |
| **Goal** | Understand how to select, fine-tune, and deploy local LLMs |
| **Context** | Student or hobbyist wanting to replicate or learn from this project |
| **Pain Points** | Overwhelming technical jargon, lack of step-by-step guidance |

---

## 6. Technical Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │  Freeform   │  │   Lessons   │  │  Flashcards │              │
│  │    Mode     │  │    Mode     │  │    Mode     │              │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘              │
└─────────┼────────────────┼────────────────┼─────────────────────┘
          │                │                │
          ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      VOICE PIPELINE                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │   Whisper   │  │  Fine-tuned │  │    Piper    │              │
│  │    (STT)    │→ │     LLM     │→ │    (TTS)    │              │
│  │  ~1-3 sec   │  │   ~2-4 sec  │  │  ~0.5 sec   │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
└─────────────────────────────────────────────────────────────────┘
          │                │                │
          ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    LOCAL INFERENCE                               │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Ollama / llama.cpp                                      │    │
│  │  Running: Fine-tuned 7B model (Q8 quantization)          │    │
│  │  Memory: ~8-10GB                                         │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
User speaks → Microphone captures audio
                    ↓
            Whisper transcribes to text (1-3 seconds)
                    ↓
            LLM generates teaching response (2-4 seconds)
                    ↓
            Piper converts to speech (0.5 seconds)
                    ↓
            Speaker plays audio → User hears response

Total latency target: < 5 seconds
```

---

## 7. Technical Stack (Finalized)

| Component | Choice | Rationale |
|-----------|--------|-----------|
| **Base LLM** | Mistral 7B or Llama 3 8B | Strong multilingual capability, well-supported, fits in 32GB |
| **Fine-Tuning** | QLoRA via Unsloth | Memory-efficient, fast training on GTX 5090 |
| **Quantization** | GGUF Q8 (MacBook), Q4 (edge) | Best quality/speed tradeoff for each platform |
| **Inference Runtime** | Ollama | Easy setup, good performance on Mac |
| **Speech-to-Text** | Whisper medium | Good accuracy, reasonable speed on M2 |
| **Text-to-Speech** | Piper (cross-platform) or macOS `say` | Fast, supports German, runs locally |
| **Interface** | CLI initially; Gradio web UI if time permits | Rapid development |
| **Training Hardware** | GTX 5090 (lab) | 24GB+ VRAM for QLoRA |
| **Demo Hardware** | MacBook Pro M2 Max (32GB) | Portable, powerful, great for presentations |

---

## 8. Glossary of Terms

> *For readers who are new to LLMs and AI, here are the key terms used in this document:*

| Term | Simple Explanation |
|------|-------------------|
| **LLM (Large Language Model)** | An AI that understands and generates human language, like ChatGPT but running on your own computer |
| **Fine-Tuning** | Teaching an existing AI model new skills by showing it examples of what you want it to do |
| **LoRA / QLoRA** | A technique that makes fine-tuning faster and cheaper by only changing a small part of the model |
| **Quantization** | Compressing a model to use less memory, like converting a high-res photo to a smaller file |
| **GGUF** | A file format for compressed AI models that can run on regular computers |
| **Inference** | When the AI generates a response to your input (the "thinking" part) |
| **Whisper** | OpenAI's speech recognition AI that converts your voice to text |
| **TTS (Text-to-Speech)** | Technology that converts written text into spoken audio |
| **Piper** | A fast, offline TTS tool that can speak multiple languages including German |
| **Ollama** | A tool that makes it easy to run AI models on your Mac or PC |
| **Edge Device** | Small, low-power computers like Raspberry Pi or Jetson Nano |
| **Latency** | The delay between when you finish speaking and when you hear a response |

---

## 9. Success Criteria for MVP

| Criteria | Target | How to Verify |
|----------|--------|---------------|
| **Voice Conversation Works** | User can speak and hear responses | Demo a 2-minute conversation |
| **Latency Acceptable** | < 5 seconds end-to-end | Measure with stopwatch |
| **Teaching Quality** | Responses feel educational, not just chatty | Qualitative review of 20 test prompts |
| **Three Modes Work** | Freeform, Lessons, Flashcards all functional | Demo each mode |
| **Runs on MacBook** | No cloud dependencies | Disconnect WiFi, demo still works |
| **German is Correct** | No major grammar/vocabulary errors | Native speaker review |

---

## 10. What's NOT in MVP (Explicit Exclusions)

To avoid scope creep, we explicitly exclude these from the 3-week MVP:

| Feature | Why Excluded | Future Phase? |
|---------|--------------|---------------|
| Edge deployment (Jetson, Pi) | Risk of distraction from core value | Yes, Phase 2 |
| All 32 A1-A2 lessons | 3-5 lessons prove the concept | Yes, Phase 2 |
| Pronunciation scoring | Requires additional ASR work | Maybe, Phase 3 |
| Spaced repetition system | Nice-to-have, not core | Maybe, Phase 3 |
| Progress persistence | Can demo without saving progress | Yes, Phase 2 |
| Polished UI | CLI/basic Gradio is sufficient | Yes, Phase 2 |

---

## 11. Project Structure

All code will be developed in the `code/` folder at the repository root:

```
LocalLLM2/
├── code/                          # ALL APPLICATION CODE LIVES HERE
│   ├── src/                       # Source code
│   │   ├── stt/                   # Speech-to-Text (Whisper integration)
│   │   ├── llm/                   # LLM inference (Ollama integration)
│   │   ├── tts/                   # Text-to-Speech (Piper integration)
│   │   ├── modes/                 # Interaction modes
│   │   │   ├── freeform.py        # Freeform conversation mode
│   │   │   ├── lessons.py         # Structured lessons mode
│   │   │   └── flashcards.py      # Flashcard/quiz mode
│   │   ├── ui/                    # User interface (CLI/Gradio)
│   │   └── main.py                # Application entry point
│   ├── data/                      # Data files
│   │   ├── raw/                   # Raw audio files (gitignored)
│   │   ├── transcripts/           # Whisper transcriptions
│   │   ├── training/              # Formatted training data
│   │   ├── lessons/               # Lesson content (from wasdas.com)
│   │   └── vocabulary/            # Flashcard vocabulary decks
│   ├── models/                    # Model files (gitignored)
│   │   └── .gitkeep
│   ├── scripts/                   # Utility scripts
│   │   ├── transcribe.py          # Whisper transcription script
│   │   ├── prepare_data.py        # Data formatting for fine-tuning
│   │   ├── scrape_wasdas.py       # Curriculum scraper
│   │   └── benchmark.py           # Latency benchmarking
│   ├── training/                  # Fine-tuning code (runs on GTX 5090)
│   │   ├── config.yaml            # Training configuration
│   │   └── train.py               # QLoRA training script
│   ├── tests/                     # Test files
│   ├── requirements.txt           # Python dependencies
│   ├── setup.sh                   # Environment setup script
│   └── README.md                  # Code-specific documentation
│
├── OC/                            # OpenCode Agile artifacts
│   └── agile/
│       └── artifacts/
│           ├── 00_inception/      # Phase 0 documents
│           └── 01_architecture/   # Phase 1 documents (this file)
│
└── README.md                      # Project overview
```

### Key Directories Explained

| Directory | Purpose | Runs On |
|-----------|---------|---------|
| `code/src/` | Main application code | MacBook (demo) |
| `code/data/` | All data files (some gitignored) | MacBook |
| `code/models/` | Downloaded and fine-tuned models | MacBook (gitignored) |
| `code/scripts/` | One-off utility scripts | MacBook |
| `code/training/` | Fine-tuning code | GTX 5090 (lab) |
| `code/tests/` | Unit and integration tests | MacBook |

---

*This vision document has been refined with technical decisions from the Architecture phase. It serves as the north star for LocalLingo development.*
