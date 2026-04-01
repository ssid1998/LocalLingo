# Product Backlog: LocalLingo

**Status:** Initial Draft
**Created:** 2026-04-01
**Last Updated:** 2026-04-01

---

## Legend

| Tag | Meaning |
|-----|---------|
| `[FEAT]` | **Feature:** Delivers value to the user |
| `[ARCH]` | **Architecture:** Technical foundation work |
| `[DATA]` | **Data:** Data preparation and processing |
| `[DOCS]` | **Documentation:** Written deliverables |
| `[RESEARCH]` | **Research:** Investigation and decision-making |

---

# High Priority (Ready)

---

## Epic 1: Data Preparation

**Goal (Business Value):** Prepare high-quality training data so the LLM can learn to teach German effectively.

**Experience (User Experience):** At the end of this epic, we have a clean, formatted dataset ready for fine-tuning — transcribed audio, curated text content, and structured teaching examples.

---

### `[DATA]` Story 1.1: Transcribe German Audio Content

* **As a** developer,
* **I want to** transcribe the 30 hours of German audio content using Whisper,
* **So that** I have text data to use for fine-tuning the LLM.

**Demo:** Show sample transcriptions with timestamps and speaker identification (if possible).

*Acceptance Criteria:*
- [ ] Whisper model selected and running locally
- [ ] All MP3 files processed through transcription pipeline
- [ ] Output saved in structured format (JSON or CSV with timestamps)
- [ ] Spot-check 10 random segments for transcription accuracy

---

### `[DATA]` Story 1.2: Gather Open-Source German Text Content

* **As a** developer,
* **I want to** collect open-source German learning materials (grammar, vocabulary, dialogues),
* **So that** I have diverse text data to supplement the audio transcriptions.

**Demo:** Show the collected datasets with source attribution.

*Acceptance Criteria:*
- [ ] Minimum 3 open-source text sources identified and downloaded
- [ ] Sources are confirmed to be open-source/Creative Commons
- [ ] Content covers A1-A2 level topics
- [ ] Data is saved in a consistent format

---

### `[DATA]` Story 1.3: Clean and Normalize Training Data

* **As a** developer,
* **I want to** clean the transcribed and collected text data,
* **So that** the training data is consistent and free of errors.

**Demo:** Show before/after examples of cleaned data.

*Acceptance Criteria:*
- [ ] Remove transcription artifacts and errors
- [ ] Normalize German special characters (umlauts, eszett)
- [ ] Consistent formatting across all data sources
- [ ] Document data cleaning steps taken

---

### `[DATA]` Story 1.4: Format Data for Fine-Tuning

* **As a** developer,
* **I want to** convert the cleaned data into the format required for LLM fine-tuning,
* **So that** the training pipeline can consume it directly.

**Demo:** Show sample training examples in the final format.

*Acceptance Criteria:*
- [ ] Data formatted as instruction/response pairs or conversation format
- [ ] Training/validation split created (e.g., 90/10)
- [ ] Format compatible with chosen fine-tuning framework
- [ ] Dataset statistics documented (total examples, token counts)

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

## Epic 2: LLM Selection & Fine-Tuning

**Goal (Business Value):** Select the right base model and fine-tune it to become an effective German language tutor.

**Experience (User Experience):** At the end of this epic, we have a fine-tuned model that can teach German at A1-A2 level with natural, pedagogically sound responses.

---

### `[RESEARCH]` Story 2.1: Research and Compare Base Models

* **As a** developer,
* **I want to** research available open-source LLMs and compare their suitability,
* **So that** I can select the best base model for fine-tuning.

**Demo:** Present a comparison table with recommendations.

*Acceptance Criteria:*
- [ ] Minimum 5 models evaluated (e.g., Phi-3, Mistral 7B, Llama 3 8B, Gemma 2B, Qwen)
- [ ] Evaluation criteria: size, multilingual capability, fine-tuning ease, edge deployment potential
- [ ] Test each model with German prompts (zero-shot)
- [ ] Document findings with recommendation

---

### `[ARCH]` Story 2.2: Set Up Fine-Tuning Environment

* **As a** developer,
* **I want to** set up the fine-tuning environment on the GTX 5090 lab machine,
* **So that** I can train the model efficiently.

**Demo:** Show the environment running a test fine-tuning job.

*Acceptance Criteria:*
- [ ] CUDA and drivers configured correctly
- [ ] Fine-tuning framework installed (Hugging Face, Unsloth, or Axolotl)
- [ ] Test run completes without errors
- [ ] GPU memory utilization documented

---

### `[FEAT]` Story 2.3: Fine-Tune the Base Model

* **As a** developer,
* **I want to** fine-tune the selected base model on the German teaching dataset,
* **So that** the model specializes in teaching German.

**Demo:** Show training logs and loss curves.

*Acceptance Criteria:*
- [ ] LoRA/QLoRA configuration optimized for available GPU memory
- [ ] Training completes without OOM errors
- [ ] Training loss decreases over epochs
- [ ] Checkpoints saved at regular intervals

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

---

### `[ARCH]` Story 2.5: Export Model for Deployment

* **As a** developer,
* **I want to** export the fine-tuned model in a format suitable for local inference,
* **So that** it can run on MacBook and edge devices.

**Demo:** Show model running inference locally.

*Acceptance Criteria:*
- [ ] Model merged with base (if using LoRA)
- [ ] Converted to GGUF format for llama.cpp compatibility
- [ ] Multiple quantization levels created (Q8, Q4, Q2 for edge)
- [ ] Inference speed benchmarked on MacBook

---

## Epic 3: Voice Pipeline Integration

**Goal (Business Value):** Enable natural voice interaction so users can speak and hear German, not just type.

**Experience (User Experience):** At the end of this epic, users can speak to LocalLingo and hear responses — a true conversational experience.

---

### `[ARCH]` Story 3.1: Set Up Whisper for Speech-to-Text

* **As a** developer,
* **I want to** integrate Whisper for local speech-to-text,
* **So that** users can speak their input instead of typing.

**Demo:** Speak a German sentence and show the transcription.

*Acceptance Criteria:*
- [ ] Whisper running locally on MacBook
- [ ] Supports both English and German input
- [ ] Latency under 3 seconds for typical utterances
- [ ] Handles accented speech reasonably well

---

### `[ARCH]` Story 3.2: Set Up Text-to-Speech for Voice Output

* **As a** developer,
* **I want to** integrate a TTS system for German and English output,
* **So that** the tutor can speak responses aloud.

**Demo:** Generate spoken German sentences with natural pronunciation.

*Acceptance Criteria:*
- [ ] TTS tool selected and running locally
- [ ] Supports German pronunciation (umlauts, etc.)
- [ ] Supports English for explanations
- [ ] Voice sounds natural, not robotic

---

### `[FEAT]` Story 3.3: Build Voice Interaction Loop

* **As a** user,
* **I want to** have a continuous voice conversation with the tutor,
* **So that** I can practice speaking and listening naturally.

**Demo:** Have a 2-minute voice conversation with the tutor.

*Acceptance Criteria:*
- [ ] Microphone capture → Whisper → LLM → TTS → Speaker playback
- [ ] Conversation flows without manual button presses (or with simple push-to-talk)
- [ ] System handles turn-taking gracefully
- [ ] Errors are handled gracefully (unclear speech, silence)

---

### `[FEAT]` Story 3.4: Optimize Voice Pipeline Latency

* **As a** user,
* **I want to** get responses quickly after I speak,
* **So that** the conversation feels natural.

**Demo:** Measure and display end-to-end latency.

*Acceptance Criteria:*
- [ ] End-to-end latency measured (speech end → audio start)
- [ ] Target: under 5 seconds on MacBook
- [ ] Identify bottlenecks (STT, LLM, TTS)
- [ ] Document optimization attempts

---

### `[ARCH]` Story 3.5: Handle Multilingual Input/Output

* **As a** user,
* **I want to** speak in English or German and get mixed responses,
* **So that** the tutor adapts to my level like Pimsleur does.

**Demo:** Demonstrate a conversation that switches between languages.

*Acceptance Criteria:*
- [ ] Whisper correctly identifies language
- [ ] LLM responds in appropriate language mix
- [ ] TTS pronounces both languages correctly
- [ ] Transitions feel natural

---

## Epic 4: Tutor Application

**Goal (Business Value):** Build the actual learning experience with three distinct modes for comprehensive language practice.

**Experience (User Experience):** At the end of this epic, users can choose between freeform conversation, structured lessons, or flashcard drills.

---

### `[FEAT]` Story 4.1: Implement Freeform Conversation Mode

* **As a** German learner,
* **I want to** have an open conversation with the tutor,
* **So that** I can practice speaking naturally and get corrections.

**Demo:** Have a 5-minute freeform conversation about any topic.

*Acceptance Criteria:*
- [ ] User can speak about any topic
- [ ] Tutor maintains conversation context
- [ ] Tutor gently corrects errors
- [ ] Tutor encourages and guides to new vocabulary

---

### `[FEAT]` Story 4.2: Implement Structured Lesson Mode

* **As a** German learner,
* **I want to** follow structured lessons with specific topics,
* **So that** I can learn systematically from basics to more complex concepts.

**Demo:** Complete one structured lesson on greetings.

*Acceptance Criteria:*
- [ ] At least 3 lesson topics available (greetings, numbers, food/drinks)
- [ ] Each lesson has clear progression
- [ ] Tutor guides through lesson steps
- [ ] Lesson includes practice exercises

---

### `[FEAT]` Story 4.3: Implement Flashcard/Quiz Mode

* **As a** German learner,
* **I want to** practice vocabulary with flashcards and quizzes,
* **So that** I can memorize words and test my knowledge.

**Demo:** Complete a 10-word vocabulary quiz.

*Acceptance Criteria:*
- [ ] Vocabulary deck for A1-A2 level
- [ ] German → English and English → German directions
- [ ] Voice input for answers
- [ ] Feedback on correct/incorrect with pronunciation

---

### `[FEAT]` Story 4.4: Add Conversation Memory

* **As a** German learner,
* **I want to** the tutor to remember what we've covered,
* **So that** lessons build on previous sessions.

**Demo:** Start a new session and reference something from before.

*Acceptance Criteria:*
- [ ] Conversation history saved locally
- [ ] Tutor can reference previous topics
- [ ] User can start fresh or continue
- [ ] Privacy: all data stays local

---

### `[FEAT]` Story 4.5: Build User Interface

* **As a** user,
* **I want to** a simple interface to interact with the tutor,
* **So that** I can easily select modes and see my progress.

**Demo:** Walk through the UI showing all features.

*Acceptance Criteria:*
- [ ] Mode selection (Freeform, Lessons, Flashcards)
- [ ] Visual feedback during voice interaction (listening, thinking, speaking)
- [ ] Conversation transcript visible
- [ ] Settings accessible (voice speed, language mix preference)

---

### `[FEAT]` Story 4.6: Implement Error Correction Feedback

* **As a** German learner,
* **I want to** get clear feedback when I make mistakes,
* **So that** I can learn correct grammar and pronunciation.

**Demo:** Make intentional errors and show the correction feedback.

*Acceptance Criteria:*
- [ ] Tutor detects grammatical errors
- [ ] Corrections are gentle and encouraging
- [ ] Correct form is repeated for reinforcement
- [ ] Common error patterns are addressed

---

# Medium Priority (Upcoming)

---

## Epic 5: Edge Deployment

**Goal (Business Value):** Prove that LocalLingo can run on resource-constrained edge devices, demonstrating the practical potential of local LLMs.

**Experience (User Experience):** At the end of this epic, we have LocalLingo running on Jetson Nano and Raspberry Pi 500 with documented performance characteristics.

---

### `[RESEARCH]` Story 5.1: Analyze Edge Device Capabilities

* **As a** developer,
* **I want to** understand the hardware constraints of Jetson Nano and Raspberry Pi 500,
* **So that** I can plan appropriate model sizes and optimizations.

**Demo:** Present hardware specs and capability analysis.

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

**Demo:** Show model sizes at different quantization levels.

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

**Demo:** Run a conversation on Jetson Nano.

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

**Demo:** Run a conversation on Raspberry Pi 500.

*Acceptance Criteria:*
- [ ] Model loads and runs on Raspberry Pi 500
- [ ] Inference completes (even if slow)
- [ ] Document memory usage and limitations
- [ ] Identify minimum viable interaction mode

---

### `[FEAT]` Story 5.5: Benchmark and Compare Performance

* **As a** developer,
* **I want to** benchmark LocalLingo across all platforms,
* **So that** I can document performance characteristics for the report.

**Demo:** Present comparison table with benchmarks.

*Acceptance Criteria:*
- [ ] Metrics: tokens/second, latency, memory usage
- [ ] Platforms: MacBook M2 Max, Jetson Nano, Raspberry Pi 500
- [ ] Same prompts used across all platforms
- [ ] Results visualized in charts

---

### `[FEAT]` Story 5.6: Document Edge Deployment Guide

* **As a** reader of the manual,
* **I want to** step-by-step instructions for edge deployment,
* **So that** I can replicate the deployment on my own edge device.

**Demo:** Follow the guide to deploy on a fresh device.

*Acceptance Criteria:*
- [ ] Prerequisites listed clearly
- [ ] Step-by-step commands provided
- [ ] Troubleshooting section for common issues
- [ ] Performance expectations set correctly

---

## Epic 6: Documentation & Deliverables

**Goal (Business Value):** Create comprehensive documentation that fulfills course requirements and enables others to learn from this project.

**Experience (User Experience):** At the end of this epic, we have a polished Report, Manual, and Presentation ready for submission.

---

### `[DOCS]` Story 6.1: Write Technical Report

* **As a** professor evaluating this project,
* **I want to** read a comprehensive technical report,
* **So that** I can assess the student's understanding of Local LLMs.

**Demo:** Present the report structure and key sections.

*Acceptance Criteria:*
- [ ] Introduction and motivation
- [ ] Background: Local LLM concepts explained
- [ ] Methodology: Model selection, fine-tuning, deployment
- [ ] Results: Performance benchmarks, quality evaluation
- [ ] Discussion: Lessons learned, limitations
- [ ] Conclusion and future work
- [ ] References properly cited

---

### `[DOCS]` Story 6.2: Explain Local LLM Fundamentals in Report

* **As a** reader of the report,
* **I want to** understand the underlying concepts of Local LLMs,
* **So that** I can grasp the technical foundation.

**Demo:** Review the concepts section of the report.

*Acceptance Criteria:*
- [ ] What are LLMs and how do they work?
- [ ] Local vs. cloud LLMs: trade-offs
- [ ] Model architectures (transformer basics)
- [ ] Quantization explained
- [ ] Fine-tuning methods (LoRA, QLoRA)
- [ ] Hardware requirements and selection

---

### `[DOCS]` Story 6.3: Write Beginner-Friendly Manual

* **As a** beginner to LLMs,
* **I want to** follow a clear, jargon-free manual,
* **So that** I can replicate this project step by step.

**Demo:** Have someone unfamiliar follow the first section.

*Acceptance Criteria:*
- [ ] No assumed knowledge beyond basic Python
- [ ] Step-by-step instructions with screenshots
- [ ] Commands are copy-paste ready
- [ ] Each step explains WHY, not just WHAT
- [ ] Glossary of terms included

---

### `[DOCS]` Story 6.4: Document Model Selection Process

* **As a** reader of the manual,
* **I want to** understand how to choose a local LLM,
* **So that** I can select the right model for my own project.

**Demo:** Present the decision framework.

*Acceptance Criteria:*
- [ ] Criteria for model selection explained
- [ ] Comparison of popular models
- [ ] How to evaluate for your use case
- [ ] Resource requirements for each model size

---

### `[DOCS]` Story 6.5: Document Fine-Tuning Process

* **As a** reader of the manual,
* **I want to** learn how to fine-tune a local LLM,
* **So that** I can customize a model for my own domain.

**Demo:** Present the fine-tuning section of the manual.

*Acceptance Criteria:*
- [ ] When to fine-tune vs. use prompting
- [ ] Data preparation explained
- [ ] Fine-tuning configuration explained
- [ ] Common pitfalls and how to avoid them

---

### `[DOCS]` Story 6.6: Create Presentation for Demo Day

* **As a** presenter,
* **I want to** have a polished presentation with live demo,
* **So that** I can effectively communicate my work.

**Demo:** Rehearse the full presentation.

*Acceptance Criteria:*
- [ ] Slides cover: problem, solution, architecture, demo, results, learnings
- [ ] Live demo scripted and tested
- [ ] Backup video of demo in case of technical issues
- [ ] Presentation fits within time limit
- [ ] Q&A preparation done

---

### `[DOCS]` Story 6.7: Create User Guide for LocalLingo

* **As an** end user of LocalLingo,
* **I want to** understand how to use the application,
* **So that** I can learn German effectively.

**Demo:** Follow the user guide to start a lesson.

*Acceptance Criteria:*
- [ ] Installation instructions
- [ ] How to start each mode
- [ ] Tips for effective learning
- [ ] Troubleshooting common issues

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
- [ ] **Smaller models for microcontrollers:** Explore TinyML approaches

---

# Summary Statistics

| Metric | Count |
|--------|-------|
| **Total Epics** | 6 |
| **Total User Stories** | 33 |
| **High Priority Stories** | 21 (Epics 1-4) |
| **Medium Priority Stories** | 12 (Epics 5-6) |
| **Icebox Items** | 10 |

---

*This backlog is a living document. Stories will be refined during sprint planning.*
