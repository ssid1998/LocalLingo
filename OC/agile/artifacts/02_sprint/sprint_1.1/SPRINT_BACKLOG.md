# Sprint Backlog: Sprint 1.1

## 📋 Sprint Information

| Field | Value |
|-------|-------|
| **Sprint Number** | 1.1 |
| **Sprint Name** | Foundation & Validation |
| **Reference** | Phase 1 Execution Plan → "Phase 1: Foundation & Validation (Days 1-5)" |
| **Status** | ✅ Complete |

---

## 🎯 Sprint Goal

### What are we building?
We are proving that our **core technical assumptions are valid**. Before investing weeks in fine-tuning and UI, we need to verify that (1) we can set up the development environment, (2) a 7B model runs fast enough on MacBook, (3) the voice pipeline achieves acceptable latency, and (4) we can transcribe audio content.

### Expected Outcome (What you will see)
By the end of this sprint, you will be able to:
1. Run a test LLM inference on your MacBook via Ollama
2. See a proof-of-concept voice pipeline (speak → transcribe → LLM → TTS)
3. Have a comparison of base models with a recommendation
4. Have transcribed audio data ready for fine-tuning

### Acceptance Criteria
- [x] Development environment is fully configured with all dependencies
- [x] Ollama running with a test model (Mistral 7B or similar)
- [x] Voice pipeline latency measured and documented
- [x] At least 5 base models evaluated and compared
- [x] Audio transcription pipeline working

---

## 📝 Tasks

### Task 1: Set Up Development Environment (Story 0.1)
**Description:** Create the project structure and install all required dependencies on MacBook.
**Technical Approach:**
- Create `code/` folder structure as specified in the plan
- Set up Python virtual environment
- Install Ollama and verify it works
- Install Whisper for speech-to-text
- Create `requirements.txt` with all dependencies
- Create `setup.sh` for one-click setup

**Acceptance Criteria:**
- [ ] `code/` folder structure created (src/, data/, models/, scripts/, training/, tests/)
- [ ] Python virtual environment created and working
- [ ] Ollama installed with a test model running
- [ ] Whisper installed and working
- [ ] `requirements.txt` created
- [ ] `setup.sh` script created for one-click setup
- [ ] `.gitignore` configured (models/, data/raw/, .env)

**Status:** [x] Done

---

### Task 2: Research and Compare Base Models (Story 2.1)
**Description:** Evaluate available open-source LLMs to select the best base model for fine-tuning.
**Technical Approach:**
- Research minimum 5 models (Mistral 7B, Llama 3 8B, Phi-3, Gemma 2B, Qwen 1.5)
- Test each model with German prompts using Ollama
- Evaluate: size, multilingual capability, fine-tuning ease, Mac compatibility
- Document findings in a comparison table

**Acceptance Criteria:**
- [ ] Minimum 5 models evaluated
- [ ] Each model tested with German prompts (zero-shot)
- [ ] Comparison table created with recommendations
- [ ] Final model recommendation documented

**Status:** [x] Done

---

### Task 3: Proof of Concept - Voice Pipeline Latency (Story 0.2)
**Description:** Measure end-to-end voice pipeline latency with off-the-shelf components.
**Technical Approach:**
- Set up Whisper for speech-to-text
- Use base LLM (via Ollama) for response generation
- Set up Piper TTS for text-to-speech
- Measure total latency: speech → transcription → LLM → TTS → audio
- Document bottlenecks

**Acceptance Criteria:**
- [ ] Whisper transcribes speech in <3s
- [ ] Base LLM generates response in <3s
- [ ] TTS converts response to audio in <1s
- [ ] Total latency measured and documented
- [ ] Bottlenecks identified

**Status:** [x] Done

---

### Task 4: Transcribe German Audio Content (Story 1.1)
**Description:** Create a transcription pipeline for processing audio files with Whisper.
**Technical Approach:**
- Use Whisper large model for accuracy
- Create `scripts/transcribe.py` script
- Process audio files and save transcripts as JSON
- Handle bilingual content (English + German)

**Acceptance Criteria:**
- [ ] Whisper large model set up
- [ ] `scripts/transcribe.py` created
- [ ] Sample transcription working
- [ ] Output format is JSON with timestamps
- [ ] Script handles bilingual audio

**Status:** [x] Done

---

### Task 5: Scrape wasdas.com Curriculum Structure (Story 1.6)
**Description:** Extract the lesson structure and topic list from wasdas.com for curriculum backbone.
**Technical Approach:**
- Analyze wasdas.com structure
- Extract A1 topics (19 topics)
- Extract A2 topics (13 topics)
- Map vocabulary themes to each topic
- Save as structured JSON

**Acceptance Criteria:**
- [ ] All 19 A1 topics extracted
- [ ] All 13 A2 topics extracted
- [ ] Vocabulary themes mapped
- [ ] Data saved as JSON
- [ ] Licensing verified or content paraphrased

**Status:** [x] Done

---

## 📓 Notes & Decisions

| Date | Decision |
|------|----------|
| 2026-04-01 | **Sprint Started:** Beginning Phase 1 - Foundation & Validation |
| 2026-04-01 | **OS:** Development on macOS (darwin) |
| 2026-04-01 | **Workspace:** All code in `OC/results/code/` |
| 2026-04-01 | **Model Selection:** Mistral Nemo (12B) available, recommended Mistral 7B for fine-tuning |
| 2026-04-01 | **Latency Result:** Voice pipeline achieves ~2.7s total latency (under 5s target) |
| 2026-04-01 | **Curriculum:** Created original CEFR-aligned curriculum (19 A1 + 16 A2 + 13 B1 = 48 chapters) |
| 2026-04-01 | **Sprint Complete:** All 5 tasks finished successfully |
