# Model Comparison Notes for Local German Voice Tutor

## Purpose

This document records the first architecture-level model shortlist for the local Mac prototype. It is written so it can later support the report, manual, and evaluation section. The goal is not to declare a final winner before testing; the goal is to explain which models are worth testing and why.

The project uses a modular pipeline:

```text
Learner speech → ASR → tutor LLM → TTS → spoken tutor response
```

This is different from one large audio-to-audio model. The modular design is easier to inspect and evaluate because each part has a clear job: ASR listens, the LLM teaches, and TTS speaks.

## Selection Criteria

The models were selected using project-local Hugging Face CLI searches and the confirmed project constraints:

- must support local or local-friendly execution,
- should work on a Mac prototype where possible,
- should support German or be usable for German tutoring,
- should avoid external APIs,
- should be suitable for academic comparison,
- should have clear enough licensing notes to investigate before final use.

## ASR Candidates: Speech to German Text

ASR means Automatic Speech Recognition. It converts learner audio into text. This project needs ASR that can handle non-native German, pauses, hesitation, and small pronunciation differences. The ASR should not silently repair all learner mistakes because the tutor needs to see the learner's attempt.

| Candidate | Role | Why it is interesting | Main risk |
| --- | --- | --- | --- |
| `mlx-community/whisper-large-v3-turbo-german-f16` | Primary Mac ASR candidate | It is German ASR and tagged for MLX, which is relevant for Apple Silicon. It is based on `primeline/whisper-large-v3-german` and uses Apache-2.0 licensing. | Needs local testing for latency and learner-accent accuracy. |
| `mlx-community/whisper-large-v3-turbo-german-f16-q4` | Faster Mac fallback | It is a quantized MLX German Whisper option and may run faster on Mac. | Quantization may reduce accuracy, especially for accented beginner speech. |
| `primeline/whisper-large-v3-turbo-german` | Quality/reference ASR candidate | It has much higher Hugging Face download activity and is German-specific. It is useful as the reference model for accuracy. | It may be heavier on Mac unless optimized through MLX, faster-whisper, or another runtime. |
| `jimmymeister/whisper-large-v3-turbo-german-ct2` or similar CTranslate2 variants | Runtime comparison candidate | CTranslate2/faster-whisper style models can be practical for local inference. | Must be tested against MLX on the user's Mac; licensing and exact runtime setup need checking. |

### Initial ASR Recommendation

Start with `mlx-community/whisper-large-v3-turbo-german-f16`. If it is too slow, test `mlx-community/whisper-large-v3-turbo-german-f16-q4`. Keep `primeline/whisper-large-v3-turbo-german` as the quality reference for evaluation.

## LLM Candidates: Local Tutor Brain

The LLM is the tutor. It receives the transcript and produces structured feedback: what the learner said, the corrected version, the explanation, and what the tutor says next. The project prefers `llama.cpp` with GGUF models because it gives more direct control than Ollama over the local model file, quantization, and runtime settings.

| Candidate | Role | Why it is interesting | Main risk |
| --- | --- | --- | --- |
| `Qwen/Qwen2.5-7B-Instruct-GGUF` | Primary tutor candidate | It is an official GGUF instruct model, Apache-2.0, and a practical 7B size for local testing. Qwen models are generally strong multilingual models, which matters because the tutor needs German practice and English explanations. | German tutoring quality must be tested directly because the model tags are not a guarantee of A1-B1 teaching quality. |
| `bartowski/Qwen2.5-7B-Instruct-GGUF` | Practical GGUF source | Popular community GGUF distributions often provide convenient quantization choices. | Community packaging should be verified before final use. |
| `Qwen/Qwen2.5-3B-Instruct-GGUF` | Lightweight fallback | Smaller model can help if 7B is too slow on the Mac. | Weaker reasoning and correction quality are likely. |
| `MaziyarPanahi/em_german_leo_mistral-Mistral-7B-Instruct-v0.1-GGUF` | German-focused comparison | It is a German-focused GGUF model and useful for comparing a German-tuned model against a general multilingual model. | It may be older and weaker in instruction following than Qwen. |
| `bartowski/Meta-Llama-3.1-8B-Instruct-GGUF` | General baseline comparison | It is a strong general instruction model and includes German among tags. | License/access terms need careful handling; it may not outperform Qwen for bilingual tutoring. |

### Initial LLM Recommendation

Use Qwen 2.5 7B Instruct GGUF as the first tutor model through `llama.cpp`. Compare it later with a German-focused LeoLM/Mistral GGUF and a Llama 3.1 8B GGUF baseline. If Mac performance is weak, test a Qwen 3B GGUF fallback.

## TTS Candidates: German Text to Speech

TTS means Text-to-Speech. It turns the tutor's text into spoken German. For a first prototype, TTS should not become the hardest part of the project. The learning loop should work before investing too much time into voice quality.

| Candidate | Role | Why it is interesting | Main risk |
| --- | --- | --- | --- |
| Local macOS/browser German voice | First prototype choice | It is local, simple, fast to integrate, and avoids APIs. It is enough to prove the tutoring loop. | Quality depends on installed system/browser voices. |
| `neuphonic/neutts-nano-german-q4-gguf` | First dedicated local German TTS model candidate | It is German TTS and GGUF, making it interesting for a local-first project. | License is marked as `other`; setup and quality must be inspected before relying on it. |
| `neuphonic/neutts-nano-german-q8-gguf` | Higher-quality GGUF TTS comparison | Higher precision may improve speech quality compared with q4. | Heavier/slower than q4. |
| `eamag/f5-tts-mlx-german` | Mac-specific TTS experiment | It is German and MLX-tagged, so it is relevant to Apple Silicon testing. | CC-BY-NC-4.0 license limits commercial use; setup complexity may be higher than browser TTS. |
| German Orpheus/Kartoffel GGUF variants | Additional comparison candidates | They provide German GGUF TTS alternatives. | Some are larger or have model-family/license constraints; use only after simpler options are tested. |

### Initial TTS Recommendation

Start with local macOS/browser German TTS. If the rest of the system works, evaluate `neuphonic/neutts-nano-german-q4-gguf` and `eamag/f5-tts-mlx-german` as local model-based upgrades.

## End-to-End Audio-to-Audio Models

Audio-to-audio models are attractive because they promise a single model that listens and speaks. However, many Hugging Face `audio-to-audio` results are not conversational tutors; some are enhancement, separation, video, or audio restoration models. The few conversational candidates are often English-focused, hardware-heavy, or harder to control for grammar teaching.

For this project, audio-to-audio models should be evaluated as an architecture comparison, not as the first implementation path.

## Suggested Evaluation Table for Later Report

The report can later fill a table like this after actual testing:

| Component | Model | Runtime | Local on Mac? | German support | Latency | Quality notes | Final decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ASR | `mlx-community/whisper-large-v3-turbo-german-f16` | MLX | To test | German | To measure | To evaluate | Pending |
| LLM | `Qwen/Qwen2.5-7B-Instruct-GGUF` | llama.cpp | To test | Multilingual/German to test | To measure | To evaluate | Pending |
| TTS | macOS/browser German voice | System/browser | Yes | German voice dependent | To measure | To evaluate | Pending |

## Current Architectural Decision

The current architecture decision is to build the first prototype with a modular local pipeline. The expected first model stack is:

```text
ASR: mlx-community/whisper-large-v3-turbo-german-f16
LLM: Qwen/Qwen2.5-7B-Instruct-GGUF via llama.cpp
TTS: local macOS/browser German voice
Storage: SQLite
```

This stack is intentionally conservative. It prioritizes a working local learning loop over chasing the newest audio-to-audio model.
