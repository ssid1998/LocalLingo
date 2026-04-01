# Product Backlog: LocalLingo (v2 - Technical Refinement)

**Status:** Architecture Phase Complete
**Created:** 2026-04-01
**Last Updated:** 2026-04-01
**Focus:** Transforming the Product Vision into a Technical Execution Plan
**Workspace:** `code/` folder at repository root

---

## Introduction

This backlog represents the technical evolution of LocalLingo from concept to implementation plan. While Phase 0 (Inception) focused on *what* the user experiences, this document adds the *how*—specifically, how we will use **Whisper, a fine-tuned 7B LLM, and Piper TTS** to build a responsive, offline German language tutor.

We have structured the work into a chronological **Execution Plan**. We do not build everything at once; we build in layers to manage risk and validate assumptions early.

**All code will be developed in the `code/` folder:**
```
code/
├── src/           # Application source code
├── data/          # Data files (transcripts, training data, lessons)
├── models/        # Downloaded/fine-tuned models (gitignored)
├── scripts/       # Utility scripts
├── training/      # Fine-tuning code (runs on GTX 5090)
├── tests/         # Test suite
└── requirements.txt
```

---

## Legend

| Tag | Meaning |
|-----|---------|
| `[FEAT]` | **Feature:** Delivers value to the user |
| `[ARCH]` | **Architecture:** Technical foundation work |
| `[DATA]` | **Data:** Data preparation and processing |
| `[DOCS]` | **Documentation:** Written deliverables |
| `[RESEARCH]` | **Research:** Investigation and decision-making |
| `[TECH-ENABLER]` | **Technical Enabler:** Required for other stories to work |
| `[ARCH-ADD]` | **Architecture Addition:** Added during architecture phase |

---

# Execution Plan (Sprints)

## Phase 1: Foundation & Validation (Days 1-5)

**Goal:** Prove that our core technical assumptions are valid. We need to verify that (1) we can transcribe the Pimsleur audio with acceptable quality, (2) a 7B model runs fast enough on MacBook, and (3) the voice pipeline achieves <5s latency.

> *Rationale: If any of these fail, we need to pivot immediately. Better to discover blockers in Week 1 than Week 3.*

---

### `[RESEARCH]` Story 2.1: Research and Compare Base Models

* **As a** developer,
* **I want to** research available open-source LLMs and compare their suitability,
* **So that** I can select the best base model for fine-tuning.

**Demo:** Present a comparison table with recommendations.

*Acceptance Criteria:*
- [ ] Minimum 5 models evaluated (Mistral 7B, Llama 3 8B, Phi-3, Gemma 2B, Qwen 1.5)
- [ ] Evaluation criteria: size, multilingual capability, fine-tuning ease, Mac compatibility
- [ ] Test each model with German prompts (zero-shot) using Ollama
- [ ] Document findings with recommendation

*Tech Note:* Prioritize models with strong German/multilingual support. Mistral 7B and Llama 3 8B are top candidates based on community benchmarks.

---

### `[ARCH-ADD]` Story 0.1: Set Up Development Environment

* **As a** developer,
* **I want to** have a fully configured development environment on MacBook and GTX 5090,
* **So that** I can start building immediately without setup friction.

**Demo:** Run a test inference on MacBook, run a test fine-tuning job on GTX 5090.

*Acceptance Criteria:*
- [ ] `code/` folder structure created as per PROJECT_VISION.md
- [ ] MacBook: Python 3.11+ virtual environment in `code/`
- [ ] MacBook: `code/requirements.txt` with all dependencies
- [ ] MacBook: Ollama installed, Whisper installed
- [ ] MacBook: Test model (Mistral 7B Q8) running in Ollama
- [ ] GTX 5090: CUDA configured, Unsloth/Axolotl installed
- [ ] GTX 5090: Test fine-tuning job completes without OOM
- [ ] `code/.gitignore` configured (models/, data/raw/, .env)
- [ ] `code/setup.sh` script created for one-click setup

*Rationale: Required before any other development work can begin.*

*Workspace:* All code goes in `code/` folder at repository root.

---

### `[ARCH-ADD]` Story 0.2: Proof of Concept - Voice Pipeline Latency

* **As a** developer,
* **I want to** measure end-to-end voice pipeline latency with off-the-shelf components,
* **So that** I know if <5s latency is achievable before investing in fine-tuning.

**Demo:** Speak a German sentence, measure time until response audio starts.

*Acceptance Criteria:*
- [ ] Whisper medium model transcribes speech in <3s
- [ ] Base LLM (not fine-tuned) generates response in <3s
- [ ] TTS converts response to audio in <1s
- [ ] Total latency measured and documented
- [ ] Bottlenecks identified

*Rationale: This is our highest-risk assumption. If we can't achieve <5s with a base model, fine-tuning won't help.*

---

### `[DATA]` Story 1.1: Transcribe German Audio Content

* **As a** developer,
* **I want to** transcribe the 30 hours of Pimsleur-style German audio using Whisper,
* **So that** I have text data to use for fine-tuning the LLM.

**Demo:** Show sample transcriptions with timestamps.

*Acceptance Criteria:*
- [ ] Whisper large model selected for accuracy
- [ ] All audio files processed through transcription pipeline
- [ ] Output saved to `code/data/transcripts/` in JSON format
- [ ] Spot-check 10 random segments for transcription accuracy (>95% target)
- [ ] Bilingual segments (English + German) correctly captured
- [ ] Script saved as `code/scripts/transcribe.py`

*Tech Note:* Pimsleur audio alternates between English instruction and German speech. Whisper should handle this, but verify language detection works correctly.

*File Locations:*
- Raw audio: `code/data/raw/audio/` (gitignored)
- Transcripts: `code/data/transcripts/`
- Script: `code/scripts/transcribe.py`

---

### `[ARCH-ADD]` Story 1.6: Scrape wasdas.com Curriculum Structure

* **As a** developer,
* **I want to** extract the lesson structure and topic list from wasdas.com,
* **So that** I have a curriculum backbone for Structured Lessons mode.

**Demo:** Show JSON file with 32 A1-A2 topics and their vocabulary themes.

*Acceptance Criteria:*
- [ ] All 19 A1 topics extracted (Nouns & Verbs through Conjunctions)
- [ ] All 13 A2 topics extracted
- [ ] Vocabulary themes mapped to each topic (Food & Drinks, Living, Traveling, etc.)
- [ ] Grammar sub-pages identified for deeper scraping if needed
- [ ] Licensing verified or content paraphrased

*Rationale: This provides the structure for Lessons mode without inventing a curriculum from scratch.*

---

## Phase 2: Data & Training (Days 6-10)

**Goal:** Prepare training data and fine-tune the model. By the end of this phase, we should have a fine-tuned model that "sounds like" a German tutor.

> *Rationale: Fine-tuning is the core differentiator of LocalLingo. A base model can chat in German; a fine-tuned model can TEACH German.*

---

### `[DATA]` Story 1.3: Clean and Normalize Training Data

* **As a** developer,
* **I want to** clean the transcribed and collected text data,
* **So that** the training data is consistent and free of errors.

**Demo:** Show before/after examples of cleaned data.

*Acceptance Criteria:*
- [ ] Remove transcription artifacts and errors
- [ ] Normalize German special characters (ä, ö, ü, ß)
- [ ] Consistent formatting across all data sources
- [ ] Document data cleaning steps taken

---

### `[DATA]` Story 1.4: Format Data for Fine-Tuning

* **As a** developer,
* **I want to** convert the cleaned data into the format required for LLM fine-tuning,
* **So that** the training pipeline can consume it directly.

**Demo:** Show sample training examples in the final format.

*Acceptance Criteria:*
- [ ] Data formatted as instruction/response pairs (Alpaca format)
- [ ] Training/validation split created (90/10)
- [ ] Format compatible with Unsloth/Axolotl
- [ ] Dataset statistics documented (total examples, token counts)
- [ ] Minimum 4,000 training examples

*Tech Note:* Target format for Unsloth:
```json
{"instruction": "User says: Wie sagt man 'apple' auf Deutsch?", "output": "Very good question! 'Apple' in German is 'der Apfel'. Notice it uses 'der' because Apfel is masculine. Can you repeat after me: der Apfel?"}
```

---

### `[DATA]` Story 1.5: Create Teaching Prompt Templates

* **As a** developer,
* **I want to** design prompt templates that guide the LLM to respond like a German tutor,
* **So that** the model learns the desired teaching style (mixed German/English, encouraging, pedagogical).

**Demo:** Show 5+ prompt templates covering different teaching scenarios.

*Acceptance Criteria:*
- [ ] Templates for greeting/introduction
- [ ] Templates for vocabulary teaching
- [ ] Templates for grammar explanation
- [ ] Templates for conversation practice
- [ ] Templates for error correction
- [ ] Templates use Pimsleur-style mixed language approach

---

### `[ARCH]` Story 2.2: Set Up Fine-Tuning Environment

* **As a** developer,
* **I want to** set up the fine-tuning environment on the GTX 5090 lab machine,
* **So that** I can train the model efficiently.

**Demo:** Show the environment running a test fine-tuning job.

*Acceptance Criteria:*
- [ ] CUDA 12.x and drivers configured correctly
- [ ] Unsloth installed and working
- [ ] Test run on small dataset completes without errors
- [ ] GPU memory utilization documented (~20GB expected for 7B QLoRA)

---

### `[FEAT]` Story 2.3: Fine-Tune the Base Model

* **As a** developer,
* **I want to** fine-tune the selected base model on the German teaching dataset,
* **So that** the model specializes in teaching German.

**Demo:** Show training logs and loss curves.

*Acceptance Criteria:*
- [ ] QLoRA configuration: r=16, alpha=32, dropout=0.05
- [ ] Training completes without OOM errors
- [ ] Training loss decreases over epochs (target: <0.5 final loss)
- [ ] Checkpoints saved at regular intervals
- [ ] Training time: ~4-8 hours for 3 epochs

---

### `[FEAT]` Story 2.4: Evaluate Fine-Tuned Model Quality

* **As a** developer,
* **I want to** evaluate the fine-tuned model's teaching quality,
* **So that** I know if it meets the bar for a German tutor.

**Demo:** Show side-by-side comparison of base vs. fine-tuned model responses.

*Acceptance Criteria:*
- [ ] Create evaluation test set (20+ diverse prompts)
- [ ] Compare fine-tuned model vs. base model responses
- [ ] Evaluate: accuracy, teaching style, German correctness, helpfulness
- [ ] Document qualitative assessment
- [ ] Decision: proceed with this model or iterate?

---

### `[ARCH]` Story 2.5: Export Model for Deployment

* **As a** developer,
* **I want to** export the fine-tuned model in a format suitable for local inference,
* **So that** it can run on MacBook.

**Demo:** Show model running inference locally via Ollama.

*Acceptance Criteria:*
- [ ] LoRA weights merged with base model
- [ ] Converted to GGUF format
- [ ] Q8 quantization for MacBook (best quality)
- [ ] Model loaded into Ollama successfully
- [ ] Inference speed benchmarked: target >10 tokens/second

---

## Phase 3: Voice Pipeline Integration (Days 11-14)

**Goal:** Build the complete voice interaction loop. User speaks → system responds with voice.

> *Rationale: Voice is what makes LocalLingo special. A text chatbot is not a tutor—a voice conversation IS.*

---

### `[ARCH]` Story 3.1: Set Up Whisper for Speech-to-Text

* **As a** developer,
* **I want to** integrate Whisper for local speech-to-text,
* **So that** users can speak their input instead of typing.

**Demo:** Speak a German sentence and show the transcription.

*Acceptance Criteria:*
- [ ] Whisper medium running locally on MacBook
- [ ] Supports both English and German input
- [ ] Latency under 3 seconds for typical utterances (5-10 words)
- [ ] Handles accented speech reasonably well

*Tech Note:* Use `whisper.cpp` or `faster-whisper` for better Mac performance.

---

### `[ARCH]` Story 3.2: Set Up Text-to-Speech for Voice Output

* **As a** developer,
* **I want to** integrate a TTS system for German and English output,
* **So that** the tutor can speak responses aloud.

**Demo:** Generate spoken German sentences with natural pronunciation.

*Acceptance Criteria:*
- [ ] Piper TTS installed with German voice model
- [ ] Supports German pronunciation (umlauts, ß)
- [ ] Supports English for explanations
- [ ] Latency under 1 second for typical responses
- [ ] Voice sounds natural, not robotic

*Tech Note:* Piper's `de_DE-thorsten-high` voice is recommended for German.

---

### `[FEAT]` Story 3.3: Build Voice Interaction Loop

* **As a** user,
* **I want to** have a continuous voice conversation with the tutor,
* **So that** I can practice speaking and listening naturally.

**Demo:** Have a 2-minute voice conversation with the tutor.

*Acceptance Criteria:*
- [ ] Microphone capture → Whisper → LLM → TTS → Speaker playback
- [ ] Push-to-talk mode implemented (hold spacebar to speak)
- [ ] System handles turn-taking gracefully
- [ ] Errors handled gracefully (unclear speech, silence)
- [ ] Total end-to-end latency < 5 seconds

---

### `[ARCH]` Story 3.5: Handle Multilingual Input/Output

* **As a** user,
* **I want to** speak in English or German and get mixed responses,
* **So that** the tutor adapts to my level like Pimsleur does.

**Demo:** Demonstrate a conversation that switches between languages.

*Acceptance Criteria:*
- [ ] Whisper correctly identifies language (or accepts both)
- [ ] LLM responds in appropriate language mix
- [ ] TTS pronounces both languages correctly
- [ ] Transitions feel natural

---

## Phase 4: Application Modes (Days 15-18)

**Goal:** Build the three interaction modes on top of the voice pipeline.

> *Rationale: The modes differentiate LocalLingo from a simple chatbot. Each mode serves a different learning need.*

---

### `[FEAT]` Story 4.1: Implement Freeform Conversation Mode

* **As a** German learner,
* **I want to** have an open conversation with the tutor,
* **So that** I can practice speaking naturally and get corrections.

**Demo:** Have a 5-minute freeform conversation about any topic.

*Acceptance Criteria:*
- [ ] User can speak about any topic
- [ ] Tutor maintains conversation context (last 5-10 turns)
- [ ] Tutor gently corrects errors
- [ ] Tutor encourages and guides to new vocabulary
- [ ] System prompt optimized for freeform teaching

---

### `[FEAT]` Story 4.2: Implement Structured Lesson Mode

* **As a** German learner,
* **I want to** follow structured lessons with specific topics,
* **So that** I can learn systematically from basics to more complex concepts.

**Demo:** Complete one structured lesson on greetings.

*Acceptance Criteria:*
- [ ] At least 3 lesson topics available (from wasdas.com structure)
- [ ] Each lesson has clear progression (intro → examples → practice → summary)
- [ ] Tutor guides through lesson steps
- [ ] Lesson includes practice exercises
- [ ] Lesson state tracked (which step user is on)

*Tech Note:* Lessons can be implemented as structured prompts:
```
LESSON: German Articles
STEP 1: "Today we'll learn about German articles: der, die, das..."
STEP 2: "Let's practice. What article goes with 'Apfel'?"
...
```

---

### `[FEAT]` Story 4.3: Implement Flashcard/Quiz Mode

* **As a** German learner,
* **I want to** practice vocabulary with flashcards and quizzes,
* **So that** I can memorize words and test my knowledge.

**Demo:** Complete a 10-word vocabulary quiz.

*Acceptance Criteria:*
- [ ] Vocabulary deck with 100+ A1-A2 words
- [ ] German → English and English → German directions
- [ ] Voice input for answers
- [ ] Feedback on correct/incorrect with pronunciation
- [ ] Score tracking within session

---

### `[FEAT]` Story 4.5: Build User Interface

* **As a** user,
* **I want to** a simple interface to interact with the tutor,
* **So that** I can easily select modes and see my progress.

**Demo:** Walk through the UI showing all features.

*Acceptance Criteria:*
- [ ] Mode selection (Freeform, Lessons, Flashcards)
- [ ] Visual feedback during voice interaction (listening, thinking, speaking indicators)
- [ ] Conversation transcript visible
- [ ] Works as CLI or simple Gradio web app

*Tech Note:* Start with CLI, add Gradio if time permits. CLI is sufficient for demo.

---

### `[FEAT]` Story 4.6: Implement Error Correction Feedback

* **As a** German learner,
* **I want to** get clear feedback when I make mistakes,
* **So that** I can learn correct grammar and pronunciation.

**Demo:** Make intentional errors and show the correction feedback.

*Acceptance Criteria:*
- [ ] Tutor detects grammatical errors in user's German
- [ ] Corrections are gentle and encouraging (Pimsleur style)
- [ ] Correct form is repeated for reinforcement
- [ ] Works across all three modes

---

## Phase 5: Documentation & Polish (Days 19-21)

**Goal:** Complete all documentation and prepare for demo.

> *Rationale: Documentation is a course requirement AND enables others to learn from your work.*

---

### `[DOCS]` Story 6.1: Write Technical Report

* **As a** professor evaluating this project,
* **I want to** read a comprehensive technical report,
* **So that** I can assess the student's understanding of Local LLMs.

*Acceptance Criteria:*
- [ ] Introduction and motivation
- [ ] Background: Local LLM concepts explained
- [ ] Methodology: Model selection, fine-tuning, deployment
- [ ] Results: Performance benchmarks, quality evaluation
- [ ] Discussion: Lessons learned, limitations
- [ ] Conclusion and future work
- [ ] References properly cited

---

### `[DOCS]` Story 6.3: Write Beginner-Friendly Manual

* **As a** beginner to LLMs,
* **I want to** follow a clear, jargon-free manual,
* **So that** I can replicate this project step by step.

*Acceptance Criteria:*
- [ ] No assumed knowledge beyond basic Python
- [ ] Step-by-step instructions with screenshots
- [ ] Commands are copy-paste ready
- [ ] Each step explains WHY, not just WHAT
- [ ] Glossary of terms included

---

### `[DOCS]` Story 6.6: Create Presentation for Demo Day

* **As a** presenter,
* **I want to** have a polished presentation with live demo,
* **So that** I can effectively communicate my work.

*Acceptance Criteria:*
- [ ] Slides cover: problem, solution, architecture, demo, results, learnings
- [ ] Live demo scripted and tested
- [ ] Backup video of demo in case of technical issues
- [ ] Presentation fits within time limit
- [ ] Q&A preparation done

---

### `[FEAT]` Story 3.4: Optimize Voice Pipeline Latency

* **As a** user,
* **I want to** get responses quickly after I speak,
* **So that** the conversation feels natural.

**Demo:** Measure and display end-to-end latency.

*Acceptance Criteria:*
- [ ] End-to-end latency measured (speech end → audio start)
- [ ] Target: under 5 seconds on MacBook achieved
- [ ] Bottlenecks identified and optimized where possible
- [ ] Document optimization attempts and results

---

# Post-MVP: Edge Deployment (Future Phase)

**Goal:** Prove that LocalLingo can run on resource-constrained edge devices.

> *Rationale: This is a stretch goal. Only pursue after MVP is complete and stable.*

---

### `[RESEARCH]` Story 5.1: Analyze Edge Device Capabilities

* **As a** developer,
* **I want to** understand the hardware constraints of Jetson Nano and Raspberry Pi 500,
* **So that** I can plan appropriate model sizes and optimizations.

*Acceptance Criteria:*
- [ ] Document RAM, compute, and storage of each device
- [ ] Identify maximum model size for each device
- [ ] Research existing edge LLM deployments
- [ ] Define realistic expectations for each device

---

### `[ARCH]` Story 5.2: Create Aggressively Quantized Model

* **As a** developer,
* **I want to** create heavily quantized versions of the model (4-bit, 2-bit),
* **So that** it can fit in the limited memory of edge devices.

*Acceptance Criteria:*
- [ ] Q4_K_M quantization for Jetson Nano
- [ ] Q2_K or smaller for Raspberry Pi 500
- [ ] Quality comparison: full vs. quantized responses
- [ ] Document trade-offs

---

### `[FEAT]` Story 5.3: Deploy to Jetson Nano

* **As a** developer,
* **I want to** deploy LocalLingo on the Jetson Nano,
* **So that** I can demonstrate edge deployment with GPU acceleration.

*Acceptance Criteria:*
- [ ] Model loads and runs on Jetson Nano
- [ ] Inference uses GPU acceleration
- [ ] Basic voice pipeline functional (may be text-only if needed)
- [ ] System remains stable during use

---

### `[FEAT]` Story 5.4: Deploy to Raspberry Pi 500

* **As a** developer,
* **I want to** deploy LocalLingo on the Raspberry Pi 500,
* **So that** I can demonstrate edge deployment on CPU-only hardware.

*Acceptance Criteria:*
- [ ] Model loads and runs on Raspberry Pi 500
- [ ] Inference completes (even if slow)
- [ ] Document memory usage and limitations
- [ ] Identify minimum viable interaction mode (text-only acceptable)

---

# Icebox (Low Priority / Future Ideas)

*These items are out of scope for the 3-week timeline but could be future enhancements:*

- [ ] **Pronunciation scoring:** Use audio analysis to score user pronunciation
- [ ] **Spaced repetition:** Track vocabulary and schedule reviews optimally
- [ ] **Progress dashboard:** Visualize learning progress over time
- [ ] **Additional languages:** Extend to French, Spanish, etc.
- [ ] **Mobile companion app:** React Native app for on-the-go learning
- [ ] **Community vocabulary packs:** Allow users to share custom vocab decks
- [ ] **Gamification:** Points, streaks, achievements
- [ ] **Integration with Anki:** Export vocabulary to Anki flashcards
- [ ] **Wake word detection:** "Hey LocalLingo" to start conversation
- [ ] **Expand to all 32 lessons:** Full A1-A2 curriculum from wasdas.com
- [ ] **Conversation memory persistence:** Save and resume across sessions

---

# Summary Statistics

| Metric | Count |
|--------|-------|
| **Total Epics** | 6 |
| **MVP User Stories** | 24 |
| **Post-MVP Stories** | 4 (Edge Deployment) |
| **Tech Enabler Stories Added** | 3 |
| **Icebox Items** | 11 |

---

# Dependencies Map

```
Story 0.1 (Environment) ─────┬───→ Story 2.2 (Fine-tune Env)
                             │
                             └───→ Story 0.2 (PoC Latency)
                             
Story 1.1 (Transcribe) ──────┬───→ Story 1.3 (Clean Data)
                             │
Story 1.6 (Scrape wasdas) ───┘
                             
Story 1.3 (Clean) ───────────────→ Story 1.4 (Format Data)

Story 1.4 (Format) + Story 2.2 ──→ Story 2.3 (Fine-tune)

Story 2.3 (Fine-tune) ───────────→ Story 2.4 (Evaluate)

Story 2.4 (Evaluate) ────────────→ Story 2.5 (Export)

Story 2.5 (Export) + 3.1 + 3.2 ──→ Story 3.3 (Voice Loop)

Story 3.3 (Voice Loop) ──────────→ Stories 4.1, 4.2, 4.3 (Modes)
```

---

*This backlog is a living document. Stories will be refined during sprint planning. The execution order is designed to validate high-risk assumptions early and build incrementally.*
