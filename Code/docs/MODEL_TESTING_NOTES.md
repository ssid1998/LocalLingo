# Model Testing, Comparison, and Decision Log (Detailed)

Last updated: 2026-05-21  
Project: Local German Voice Tutor (BA26)  
Audience: Report writing, supervisor review, future cleanup decisions

---

## 1) Why this document exists

This document is the detailed evidence log for all major model/runtime experiments attempted so far across:

- **ASR** (speech-to-text),
- **LLM** (tutor reasoning + correction generation),
- **TTS** (text-to-speech output).

It captures:

1. what was tried,
2. what worked and did not work,
3. speed/latency observations,
4. quality observations (hallucinations, repetition, "blabbering"/garbled speech),
5. model/runtime constraints,
6. final keep/delete recommendations.

This is intentionally verbose so it can be reused directly in the final report's implementation/evaluation sections.

---

## 2) Environment and constraints that shaped results

### Runtime environment
- macOS (Apple Silicon M2 Max), local-first workflow.
- Python backend (FastAPI), browser frontend.
- No cloud APIs for main pipeline behavior.

### Product constraints
- Tutor is voice-first and local.
- Must support A-level German learning feedback (A1/A2/B1).
- Must remain responsive enough for speaking practice (low friction turn-taking).

### Practical constraints encountered
- Some model families required custom forks or non-standard runtimes.
- Some HF repos were gated / approval-only.
- Some Python dependencies were incompatible with the current Python runtime environment.

---

## 3) Current active stack (at this point)

- **ASR (authoritative):** MLX Whisper German (`mlx-community/whisper-large-v3-turbo-german-f16`) via backend wrapper.
- **LLM (active):** Ollama `gemma4:latest`.
- **LLM fallback/comparison path:** local GGUF `qwen2.5-7b-instruct-q4_k_m.gguf`.
- **TTS (active):** VibeVoice realtime Q4 + German male voice pack through CrispASR backend (`TTS_BACKEND=vibevoice`).

---

## 4) ASR testing and findings

## 4.1 Models/runtimes tried

1. **MLX Whisper German (backend)**
   - Model family: Whisper large-v3 turbo German MLX build.
   - Integration: `Code/backend/app/services/mlx_asr.py` and `/api/transcribe`.

2. **Browser Web Speech API (frontend live preview)**
   - Integration: live "Listening: ..." preview while user speaks.

## 4.2 What worked

- MLX backend ASR produced reliable final transcripts for tutor submission.
- Browser preview improved UX feedback during recording.

## 4.3 What did not work / observed issues

- **Dual-ASR mismatch issue:**
  - Live browser preview and backend final transcript can differ.
  - Example observed by user: live looked correct, final "You:" line differed (phonetic distortion-like output).
  - Root cause: two recognizers with different decoding behaviors and acoustic assumptions.

## 4.4 Decision

- Keep backend ASR as **source of truth** for tutor turn submission.
- Keep browser ASR as **preview only**, with clear distinction in UI behavior.

---

## 5) LLM testing and findings

## 5.1 Models/runtimes attempted

1. **Qwen2.5-7B-Instruct GGUF** (`qwen2.5-7b-instruct-q4_k_m.gguf`)
2. **Qwen2.5-3B-Instruct GGUF variants**
3. **Ollama Gemma4 (`gemma4:latest`)**
4. **AtomicChat Gemma-4 E4B assistant GGUF** (`gemma-4-E4B-it-assistant.Q5_K_M.gguf`)
5. **Gemma-3 QAT Q4_0 GGUF repo path** (`google/gemma-3-4b-it-qat-q4_0-gguf`)

## 5.2 Quality observations (important)

### Qwen 7B path
- Strong correction structure and generally good tutoring behavior.
- More stable than 3B for grammar correction tasks.

### Qwen 3B path
- Not robust enough for this tutor use case.
- Observed quality degradation included repetitive/odd output patterns and weaker correction reliability.

### Gemma4 via Ollama
- Better conversational feel in current interactive flow.
- Adopted as active runtime for current sprint progression.

## 5.3 Hallucination/repetition patterns seen

Across experiments (especially weaker/less constrained setups):
- repetitive encouragement openings,
- over-English outputs for A2 before policy hardening,
- occasional drift from strict structured response intent.

Mitigations implemented:
- stricter prompt schema,
- post-processing policy layer,
- repetition cleanup,
- CEFR-mode-specific fallback scaffolds.

## 5.4 Runtime/compatibility blockers

### AtomicChat Gemma-4 E4B assistant GGUF
- Failed in stock llama.cpp/llama-cpp-python path.
- Requires custom architecture support (`gemma4_assistant`) and specialized fork/runtime.
- Decision: not suitable for current reproducible baseline.

### Gemma-3 QAT GGUF repo
- Access denied/gated during download.
- Could not proceed to local benchmark in this setup.

## 5.5 LLM speed notes

- Qwen 7B with optimized params was previously usable; historical notes showed a substantial speed improvement after reducing context/batch overhead.
- Current active Gemma4 path runs via Ollama HTTP API; practical responsiveness is acceptable for ongoing tutor loop work.

## 5.6 Decision

- **Keep active:** Gemma4 (Ollama).
- **Keep fallback/comparison:** Qwen 7B Q4_K_M GGUF.
- **Reject/delete candidates:** Qwen 3B variants, unsupported/gated Gemma candidates (unless archived purely for documentation).

---

## 6) TTS testing and findings (detailed)

This was the most iterative area due to quality-speed tradeoffs.

## 6.1 TTS options tested

1. **macOS system TTS (`say`, Anna, etc.)**
2. **NeuTTS GGUF path**
3. **Kokoro ONNX German Martin**
4. **Orpheus multilingual GGUF path**
5. **Parler-TTS multilingual**
6. **OmniVoice GGUF (Q8 and Q4 variants)**
7. **VibeVoice realtime 0.5B GGUF + German voice pack via CrispASR**

## 6.2 What worked well

### macOS TTS
- Very fast startup/response.
- Reliable as emergency fallback.

### Kokoro ONNX
- Good natural German quality in direct tests.
- Useful as a viable neural fallback.

### OmniVoice GGUF
- Functionally integrated.
- Could produce acceptable output, especially with tuned settings.

### VibeVoice realtime (current winner)
- Successfully integrated using CrispASR backend.
- Fixed German male voice identity via voice pack.
- Better speed than OmniVoice in current local benchmarks.

## 6.3 What failed or degraded

### NeuTTS
- Produced garbled/unsuitable output in project tests.
- Not usable as plug-and-play tutor TTS.

### Orpheus path
- Not practical in tested direct GGUF flow for required WAV output behavior.

### Parler-TTS
- Dependency/runtime compatibility blockers in this environment.

## 6.4 "Blabbering" / garbled speech issue analysis

User-reported symptom: voice starts "blabbering" (unstable/unclear synthesis).

Likely contributors observed during iterations:

1. **Fast-mode generation shortcuts** on some backends can degrade articulation.
2. **Aggressive post-playback slowdown** (low playback rate) can magnify synthesis artifacts.
3. **Mixed-language sentence synthesis** (German + English phrases) can stress some TTS models/voices.
4. **Quality mode drift** when some call paths still defaulted to `fast` in earlier revisions.

Mitigation actions taken:
- switched key speech paths to `high` quality,
- aligned default quality behavior toward high fidelity,
- tuned playback rate iteratively (user-guided),
- settled on VibeVoice backend with fixed voice pack identity.

## 6.5 TTS speed snapshots recorded in this project session

For a representative short German sentence:

- **VibeVoice**
  - fast: ~2.12s
  - high: ~2.62s

- **OmniVoice fast**
  - ~4.11s

Interpretation:
- In current environment, VibeVoice is materially faster while maintaining more stable fixed speaker identity.

---

## 7) Size/storage considerations (model footprint)

Approximate currently present assets from `Code/models` inventory:

### LLM folder highlights
- `qwen2.5-7b-instruct-q4_k_m.gguf` (large, core fallback)
- multiple Qwen 3B quant files (collectively significant storage)
- `gemma-4-E4B-it-assistant.Q5_K_M.gguf`
- `gemma-3-4b-it-qat-q4_0-gguf/` placeholder contents

### TTS folder highlights
- VibeVoice realtime Q4 model (~606 MB) + German voice pack (~5.4 MB)
- OmniVoice Q4/Q8 pairs (multiple large GGUF files)
- Parler multilingual model directory (large safetensors package)
- Orpheus multilingual GGUF
- Kokoro German model assets

Storage implication:
- Significant disk is consumed by non-active candidates.
- A cleanup pass after final confirmation can recover substantial space and reduce maintenance complexity.

---

## 8) Keep vs candidate-delete matrix

## Keep (active or strategic fallback)

- ASR: MLX Whisper German path (active)
- LLM: Gemma4 (Ollama active)
- LLM fallback: Qwen 7B Q4_K_M GGUF
- TTS active: VibeVoice realtime Q4 + `de-Spk0_man` voice pack
- TTS backup options worth keeping (optional): OmniVoice and/or Kokoro

## Candidate delete (after one final verification run)

- Qwen 3B GGUF variants
- Gemma-4 E4B assistant GGUF (unsupported runtime path)
- Gemma-3 gated placeholder path (if not needed)
- Orpheus multilingual TTS assets
- Parler multilingual TTS assets (if not planning dependency revisit soon)
- Other clearly unused legacy TTS artifacts

---

## 9) Risks and limitations for report honesty

1. **Cross-component tradeoff risk:** faster TTS settings can reduce speech clarity.
2. **Language-mix stress:** German+English mixed tutor outputs may reduce TTS naturalness for certain engines.
3. **Runtime portability:** some promising models were blocked by tooling or custom runtime requirements.
4. **Evaluation completeness:** final standardized side-by-side metrics should still be consolidated in one benchmark table before report freeze.

---

## 10) Report-ready condensed conclusions

1. The project intentionally evaluated several local-first ASR/LLM/TTS candidates rather than locking early to one stack.
2. ASR stabilized around MLX Whisper German as reliable authoritative transcription.
3. LLM quality favored stronger models (Gemma4/Qwen7B class) over smaller 3B class for tutoring consistency.
4. TTS required the most tuning; VibeVoice realtime with fixed German voice pack gave the best observed speed-stability balance in this environment.
5. Some models were rejected due to practical constraints (runtime incompatibility, gated access, dependency breakage), not just subjective preference.

---

## 11) Suggested next action

Before deleting any model files:

1. Run one final smoke test with the active stack.
2. Export final benchmark summary table (ASR/LLM/TTS latency + quality notes).
3. Archive this document in report artifacts.
4. Delete only entries from the candidate-delete list.
