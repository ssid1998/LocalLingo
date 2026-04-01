# Project Vision: LocalLingo

**Date:** 2026-04-01
**Status:** Approved

---

## 1. Elevator Pitch

*For **German language learners at A1-A2 level** who want an **affordable, private, and interactive way to practice German**, **LocalLingo** is a **voice-enabled language tutor** that provides **conversational practice, structured lessons, and vocabulary drills powered by a locally-running fine-tuned LLM**. Unlike cloud-based solutions (Duolingo, ChatGPT) or expensive courses (Pimsleur), our product **runs entirely offline, respects user privacy, and can be deployed on edge devices like Raspberry Pi or Jetson Nano**.*

---

## 2. Business Goals

| # | Goal | Success Metric |
|---|------|----------------|
| 1 | **Demonstrate Local LLM Expertise** | Successfully fine-tune a model on German teaching data |
| 2 | **Create a Functional Voice Tutor** | Working demo with all three interaction modes on MacBook |
| 3 | **Prove Edge Deployment Viability** | Model runs on Jetson Nano and/or Raspberry Pi 500 with documented performance |
| 4 | **Produce Comprehensive Documentation** | Report (technical), Manual (beginner-friendly), Presentation (demo-ready) |
| 5 | **Enable Replication** | Another student can follow the Manual and replicate the project |

---

## 3. Scope & Constraints

### In Scope

| Area | Details |
|------|---------|
| **Language** | German only (A1-A2 level) |
| **Interaction Modes** | Freeform conversation, Structured lessons, Flashcards/Quiz |
| **Voice Pipeline** | Speech-to-text (Whisper) → Fine-tuned LLM → Text-to-speech (existing TTS) |
| **Platforms** | MacBook Pro M2 Max (primary), Jetson Nano (edge), Raspberry Pi 500 (edge) |
| **Training** | Fine-tuning on open-source German audio transcripts + text content |
| **Documentation** | Report, Manual, Presentation |

### Out of Scope

| Area | Reason |
|------|--------|
| **Other Languages** | Time constraint — German only for this project |
| **Levels Beyond A2** | Scope limitation — beginners only |
| **Mobile App** | No iOS/Android app — desktop/edge only |
| **Cloud Deployment** | Focus is on LOCAL LLMs |
| **Custom TTS Training** | Using existing TTS tools — no voice cloning |
| **Custom ASR Training** | Using Whisper as-is — no ASR fine-tuning |
| **Production-Grade UI** | Functional interface sufficient for demo |

### Constraints

| Constraint | Impact |
|------------|--------|
| **Timeline** | 3 weeks — must prioritize ruthlessly |
| **Solo Project** | All work done by one person |
| **Hardware** | MacBook M2 Max (32GB), Lab GTX 5090, Pi 500, Jetson Nano |
| **Data** | ~30 hours of open-source German audio (needs transcription) |

### Risks

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| **Transcription quality issues** | Medium | Use Whisper large model; manual spot-checks |
| **Fine-tuning doesn't improve German teaching** | Medium | Start with strong base model; evaluate early |
| **Model too large for edge devices** | High | Plan for aggressive quantization (4-bit); accept slower inference |
| **Voice pipeline latency too high** | Medium | Optimize each component; accept trade-offs for edge |
| **Insufficient training data** | Low | Supplement with open-source text datasets |
| **Time overrun** | High | Strict scope; MVP first, enhancements later |

---

## 4. Roadmap (The Epics)

| Epic | Title | Goal |
|------|-------|------|
| **E1** | Data Preparation | Transcribe audio, gather text data, clean and format for training |
| **E2** | LLM Selection & Fine-Tuning | Research, select, and fine-tune a local LLM for German teaching |
| **E3** | Voice Pipeline Integration | Integrate Whisper (STT) and TTS into a seamless voice interaction flow |
| **E4** | Tutor Application | Build the three interaction modes: Freeform, Lessons, Flashcards |
| **E5** | Edge Deployment | Deploy quantized model to Jetson Nano and Raspberry Pi 500; benchmark performance |
| **E6** | Documentation & Deliverables | Create Report (technical), Manual (beginner guide), Presentation (demo) |

---

## 5. First Usable Version (MVP)

**Milestone:** Working voice tutor on MacBook Pro with at least ONE interaction mode (Freeform Conversation).

**Definition of Done:**
- User can speak in English or German
- Whisper transcribes the speech
- Fine-tuned LLM generates a teaching response (mixed German/English)
- TTS speaks the response aloud
- Conversation feels natural and educational

**Target:** End of Week 2

---

## 6. Target Users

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

## 7. Technical Stack (Preliminary)

| Component | Candidate Tools |
|-----------|-----------------|
| **Base LLM** | TBD — candidates: Phi-3, Mistral 7B, Llama 3 8B, Gemma 2B (for edge) |
| **Fine-Tuning** | LoRA/QLoRA via Hugging Face PEFT, Unsloth, or Axolotl |
| **Speech-to-Text** | OpenAI Whisper (local) |
| **Text-to-Speech** | Piper, Coqui TTS, or macOS built-in |
| **Orchestration** | LangChain (optional — for agent capabilities) |
| **Quantization** | llama.cpp, GGUF format, 4-bit quantization |
| **Edge Runtime** | Ollama, llama.cpp, or custom inference |
| **Interface** | CLI initially; simple web UI if time permits |

---

*This vision document serves as the north star for the LocalLingo project. All decisions should align with the goals and constraints defined here.*
