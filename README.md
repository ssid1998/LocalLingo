# LocalLingo | Voice-Enabled German Language Tutor Powered by Local LLMs

![Status](https://img.shields.io/badge/Status-In%20Development-yellow)
![Platform](https://img.shields.io/badge/Platform-macOS%20(Apple%20Silicon)-blue)
![License](https://img.shields.io/badge/License-Academic-green)

## Project Overview

LocalLingo is a **voice-enabled German language tutor** that runs entirely on local hardware—no cloud, no internet required. It provides conversational practice, structured lessons, and vocabulary drills powered by a **fine-tuned Large Language Model (LLM)**.

The primary objective is to demonstrate that **high-quality AI tutoring doesn't require the cloud**. By fine-tuning an open-source LLM on Pimsleur-style teaching data and deploying it locally, we create a responsive, private, and portable language learning experience.

The project involves:
- Fine-tuning a 7B parameter LLM on German teaching methodology
- Building a complete voice pipeline (Speech-to-Text → LLM → Text-to-Speech)
- Creating three interaction modes for comprehensive language practice
- Demonstrating local AI deployment on consumer hardware

The goal is not only to build a functional tutor, but to **document the entire process** so others can learn to select, fine-tune, and deploy local LLMs for their own domains.

---

## Objectives

- Fine-tune an open-source LLM to teach German at A1-A2 level
- Build a voice interaction system with <5 second response latency
- Implement three learning modes:
  - **Freeform Conversation:** Open-ended practice with error correction
  - **Structured Lessons:** Guided learning with curriculum progression
  - **Flashcard/Quiz:** Vocabulary drilling with voice input
- Run entirely offline on MacBook Pro M2 Max
- Produce comprehensive documentation (Report, Manual, Presentation)
- Enable others to replicate the project

---

## Training Data

| Source | Content | Volume | Purpose |
|--------|---------|--------|---------|
| **Pimsleur-Style Audio** | German language lessons | 30 hours | Teaching methodology, conversation patterns |
| **wasdas.com Curriculum** | A1-A2 structured content | 32 topics | Lesson structure, grammar topics |
| **Goethe Word Lists** | Official A1-A2 vocabulary | ~2,000 words | Vocabulary coverage |

### Data Characteristics

The training data exhibits:
- **Bilingual Instruction:** Mixed German and English for progressive learning
- **Spaced Repetition:** Vocabulary reinforced at intervals
- **Error Correction Patterns:** Examples of how to gently correct mistakes
- **Conversational Context:** Realistic dialogue scenarios

These properties make the dataset ideal for teaching an LLM the Pimsleur-style teaching methodology.

### Prediction Target

| Target | Description | Model |
|--------|-------------|-------|
| **Teaching Response** | Contextually appropriate German instruction | Fine-tuned Mistral 7B |

The task is to generate pedagogically sound responses that teach German effectively.

---

## Methodology

The methodology follows an **iterative, risk-first approach** where high-risk assumptions are validated early.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         LocalLingo Pipeline                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────┐             │
│  │   WHISPER    │     │  FINE-TUNED  │     │    PIPER     │             │
│  │    (STT)     │────▶│     LLM      │────▶│    (TTS)     │             │
│  │   ~1-3s      │     │   ~2-4s      │     │   ~0.5s      │             │
│  └──────────────┘     └──────────────┘     └──────────────┘             │
│         ▲                                          │                     │
│         │              Voice Pipeline              │                     │
│         │            Target: <5 seconds            ▼                     │
│  ┌──────────────┐                          ┌──────────────┐             │
│  │  MICROPHONE  │                          │   SPEAKER    │             │
│  └──────────────┘                          └──────────────┘             │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1. Data Preparation

- Transcribe 30 hours of Pimsleur-style audio using Whisper
- Scrape curriculum structure from wasdas.com (32 A1-A2 topics)
- Clean and normalize German text (umlauts, special characters)
- Format data as instruction/response pairs for fine-tuning

### 2. Model Selection & Fine-Tuning

- Evaluate candidate models (Mistral 7B, Llama 3 8B, Phi-3, Gemma)
- Select based on: German capability, size, fine-tuning ease
- Fine-tune using QLoRA on GTX 5090 (lab machine)
- Export to GGUF format with Q8 quantization for MacBook

### 3. Voice Pipeline Integration

- Integrate Whisper (medium) for speech-to-text
- Set up Piper TTS with German voice model
- Build voice interaction loop with push-to-talk
- Optimize for <5 second end-to-end latency

### 4. Application Development

- Implement Freeform Conversation mode
- Implement Structured Lessons mode (using wasdas.com curriculum)
- Implement Flashcard/Quiz mode
- Build simple CLI/Gradio interface

### 5. Documentation

- Write technical report explaining methodology
- Create beginner-friendly manual for replication
- Prepare presentation with live demo

---

## Evaluation Metrics

### Voice Pipeline Performance

| Metric | Target | Description |
|--------|--------|-------------|
| **End-to-End Latency** | <5 seconds | Time from speech end to audio response start |
| **STT Accuracy** | >90% | Word accuracy on German/English input |
| **TTS Quality** | Natural | Subjective assessment of pronunciation |

### Teaching Quality

| Metric | Method | Description |
|--------|--------|-------------|
| **Response Relevance** | Manual review | Does the response address the user's input? |
| **Teaching Style** | Manual review | Does it feel like Pimsleur (bilingual, encouraging)? |
| **German Correctness** | Native speaker | Are grammar and vocabulary correct? |
| **Error Correction** | Test cases | Does it catch and correct user mistakes? |

### Why These Metrics?

- **Latency** directly impacts conversational flow—too slow feels broken
- **Teaching quality** is ultimately subjective but can be evaluated systematically
- **German correctness** is non-negotiable for a language tutor

---

## Results

| Metric | Target | Actual |
|--------|--------|--------|
| End-to-End Latency | <5s | TBD |
| STT Accuracy | >90% | TBD |
| Fine-tuning Loss | <0.5 | TBD |
| Teaching Quality | Good | TBD |

*Results will be updated after implementation.*

---

## Technology Stack

### Inference (MacBook M2 Max)

| Component | Tool | Purpose |
|-----------|------|---------|
| LLM Runtime | Ollama | Easy model management and inference |
| Base Model | Mistral 7B (Q8) | German teaching capability |
| Speech-to-Text | Whisper (medium) | Voice input transcription |
| Text-to-Speech | Piper | German voice synthesis |
| Interface | CLI / Gradio | User interaction |

### Training (GTX 5090 Lab Machine)

| Component | Tool | Purpose |
|-----------|------|---------|
| Fine-tuning | Unsloth + QLoRA | Memory-efficient training |
| Export | llama.cpp | GGUF conversion |
| Data Processing | Python + Pandas | Data preparation |

### Development

| Component | Tool |
|-----------|------|
| Language | Python 3.11+ |
| Audio | sounddevice, soundfile |
| Web Scraping | BeautifulSoup, requests |
| Testing | pytest |

---

## Repository Structure

```
LocalLLM2/
├── code/                          # ALL APPLICATION CODE
│   ├── src/                       # Source code
│   │   ├── stt/                   # Speech-to-Text (Whisper)
│   │   ├── llm/                   # LLM inference (Ollama)
│   │   ├── tts/                   # Text-to-Speech (Piper)
│   │   ├── modes/                 # Interaction modes
│   │   └── ui/                    # User interface
│   ├── data/                      # Data files
│   │   ├── raw/                   # Raw audio (gitignored)
│   │   ├── transcripts/           # Whisper output
│   │   ├── training/              # Fine-tuning data
│   │   ├── lessons/               # Lesson content
│   │   └── vocabulary/            # Flashcard decks
│   ├── models/                    # Model files (gitignored)
│   ├── scripts/                   # Utility scripts
│   ├── training/                  # Fine-tuning code
│   ├── tests/                     # Test suite
│   └── requirements.txt           # Dependencies
│
├── OC/                            # OpenCode Agile Artifacts
│   └── agile/
│       └── artifacts/
│           ├── 00_inception/      # Phase 0: Vision & Initial Backlog
│           └── 01_architecture/   # Phase 1: Technical Design
│
├── ProjectManagement/             # Planning documents
├── ideation/                      # Initial research and ideas
└── README.md                      # This file
```

---

## Documentation Entry Points

| Document | Location | Purpose |
|----------|----------|---------|
| **Project Vision** | `OC/agile/artifacts/01_architecture/PROJECT_VISION.md` | North star for all decisions |
| **Product Backlog** | `OC/agile/artifacts/01_architecture/PRODUCT_BACKLOG.md` | Prioritized task list |
| **Technology Stack** | `OC/agile/artifacts/01_architecture/TECHNOLOGY.md` | Technical decisions explained |
| **Definition of Done** | `OC/agile/artifacts/01_architecture/DEFINITION_OF_DONE.md` | Quality standards |
| **Code README** | `code/README.md` | Getting started with development |

---

## Quick Start

```bash
# 1. Clone the repository
git clone <repository-url>
cd LocalLLM2

# 2. Set up the code environment
cd code
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 3. Install Ollama and pull the base model
brew install ollama
ollama pull mistral

# 4. Run the application (after development is complete)
python src/main.py
```

---

## Planned Workflow

1. **Week 1: Foundation**
   - Set up development environment
   - Validate voice pipeline latency with base model
   - Begin audio transcription

2. **Week 2: Training & Integration**
   - Format training data
   - Fine-tune model on GTX 5090
   - Integrate voice pipeline components

3. **Week 3: Application & Polish**
   - Implement three interaction modes
   - Build user interface
   - Complete documentation

---

## Key Insights

- **Local LLMs are viable for specialized tasks** like language tutoring when properly fine-tuned
- **Pimsleur-style data is ideal** because it encodes teaching methodology, not just language content
- **Voice latency is the critical UX factor**—<5 seconds feels conversational, >7 seconds feels broken
- **QLoRA enables fine-tuning on consumer GPUs** without sacrificing quality
- **Simpler deployment (Ollama) beats complex setups** for single-user applications

---

## Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **Demo Machine** | MacBook M1 (16GB) | MacBook M2 Max (32GB) |
| **Training Machine** | RTX 3090 (24GB) | RTX 4090 / GTX 5090 |
| **Storage** | 20GB free | 50GB free |

---

## Status

**Current Phase:** Architecture Complete

The project has completed technical planning:
- Tech stack defined (Mistral 7B, QLoRA, Whisper, Piper, Ollama)
- Data strategy validated (30h Pimsleur audio + wasdas.com curriculum)
- Execution plan created (3 weeks, 5 phases, 24 stories)
- Code workspace initialized (`code/` folder structure)

**Next:** Sprint 1 - Environment setup and latency validation.

---

## Target Users

### Primary: German Learner

| Attribute | Description |
|-----------|-------------|
| Level | Complete beginner to elementary (A1-A2) |
| Goal | Practice conversational German affordably and privately |
| Context | Self-study, offline or on limited hardware |

### Secondary: Manual Reader

| Attribute | Description |
|-----------|-------------|
| Level | Beginner to LLMs and AI |
| Goal | Learn how to fine-tune and deploy local LLMs |
| Context | Student or hobbyist wanting to replicate this project |

---

## Future Enhancements (Post-MVP)

- **Edge Deployment:** Run on Jetson Nano and Raspberry Pi 500
- **Pronunciation Scoring:** Audio analysis for pronunciation feedback
- **Spaced Repetition:** Optimal vocabulary review scheduling
- **Progress Persistence:** Save and resume learning sessions
- **Additional Languages:** Extend framework to French, Spanish, etc.

---

## License

This project is developed for academic purposes as part of a Bachelor's thesis on Local LLMs.

---

## Acknowledgments

- **wasdas.com** for the A1-A2 German curriculum structure
- **Pimsleur** for the teaching methodology inspiration
- **Hugging Face** community for open-source LLM tools
- **Ollama** for making local LLM deployment accessible
# LocalLingo
