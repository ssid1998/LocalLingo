# Phase Summary: Architecture & Technical Strategy

**Date:** 2026-04-01
**Phase:** 01_architecture
**Agent:** @architect

---

## 1. What We Achieved

We transformed the LocalLingo vision from a "nice idea" into a **concrete technical plan**. Through our educational interview process, we:

1. **Validated the Data Strategy** — Confirmed that 30 hours of Pimsleur-style audio is excellent training data for a German tutor (it contains the teaching methodology we want the AI to learn).

2. **Discovered a Content Source** — Found wasdas.com with 32 structured A1-A2 German lessons, solving the "who writes the curriculum" problem.

3. **Made a Critical Scope Decision** — Agreed to focus MVP on MacBook (demo) + GTX 5090 (training), deferring edge deployment (Jetson Nano, Raspberry Pi) to post-MVP.

4. **Defined the Tech Stack** — Selected specific tools for each component: Mistral 7B, QLoRA via Unsloth, Whisper, Piper TTS, Ollama.

5. **Created an Execution Plan** — Organized 24 stories into 5 phases over 3 weeks, with dependencies mapped and risks identified.

---

## 2. Key Decisions & Rationales

### Decision 1: MVP = MacBook Only (Edge is Post-MVP)

**What:** Focus all energy on making LocalLingo work beautifully on MacBook. Jetson Nano and Raspberry Pi deployment moves to future phase.

**Why:** Building for three hardware targets simultaneously would triple testing effort and force aggressive model compression too early. By focusing on MacBook first, we can use a larger, higher-quality model (7B at Q8 instead of 2B at Q2) and deliver a more impressive demo.

**Impact:** Higher quality demo, reduced risk, clearer scope.

---

### Decision 2: All Three Interaction Modes in MVP

**What:** Include Freeform Conversation, Structured Lessons, AND Flashcard/Quiz modes.

**Why:** Having all three modes makes for a much more impressive demo and proves the LLM can handle different teaching contexts. The wasdas.com content discovery made Structured Lessons feasible without manual authoring.

**Impact:** More comprehensive product, reuses voice pipeline across modes.

---

### Decision 3: Mistral 7B as Base Model

**What:** Use Mistral 7B (or Llama 3 8B) as the foundation for fine-tuning.

**Why:** Best balance of quality, German support, and performance on MacBook M2 Max. 7B models fit comfortably in 32GB unified memory with Q8 quantization while being smart enough to teach effectively.

**Impact:** Good German out-of-the-box; fine-tuning improves teaching style, not language ability.

---

### Decision 4: QLoRA Fine-Tuning on GTX 5090

**What:** Train the model using QLoRA (Quantized Low-Rank Adaptation) on the lab's GTX 5090 GPU.

**Why:** Full fine-tuning would require 80GB+ VRAM (not available). QLoRA achieves 95%+ of the quality at 10% of the memory cost. The GTX 5090 has enough VRAM to handle this efficiently.

**Impact:** Training possible within our hardware constraints; ~4-8 hours per run.

---

### Decision 5: Pimsleur Audio = Primary Training Data

**What:** Use the 30 hours of Pimsleur-style German lessons as the core fine-tuning dataset.

**Why:** Pimsleur lessons already encode the teaching methodology we want—bilingual instruction, spaced repetition, error correction, progressive difficulty. The LLM will learn to "teach like Pimsleur."

**Impact:** Training data quality is EXCELLENT; reduces risk of fine-tuning failure.

---

### Decision 6: Voice Pipeline Target = <5 Seconds Latency

**What:** Total time from user finishes speaking to tutor audio begins must be under 5 seconds.

**Why:** Conversation feels natural at <5s. At >7s, it feels broken. We budgeted: Whisper ~2s, LLM ~2s, TTS ~0.5s = 4.5s target with buffer.

**Impact:** Constrains model size and response length; requires optimization.

---

## 3. What's Next

The architecture phase outputs feed directly into **Sprint 1 (Development)**. The development team (you!) now has:

| Artifact | How It's Used |
|----------|---------------|
| **PROJECT_VISION.md** | North star for all decisions; refer back when scope questions arise |
| **PRODUCT_BACKLOG.md** | Sprint planning source; pick stories from Phase 1 first |
| **DEFINITION_OF_DONE.md** | Quality checklist for every story; prevents "done but not really" |
| **TECHNOLOGY.md** | Reference for tool selection; copy-paste setup commands |
| **This SUMMARY.md** | Quick refresher on why decisions were made |

### Code Workspace

All development happens in the `code/` folder:

```
code/
├── src/           # Application source code
├── data/          # Data files (transcripts, training, lessons)
├── models/        # Downloaded/fine-tuned models (gitignored)
├── scripts/       # Utility scripts
├── training/      # Fine-tuning code (for GTX 5090)
├── tests/         # Test suite
├── requirements.txt
└── README.md      # Getting started guide
```

### Immediate Next Steps (Day 1-2):

1. **Set up development environment** (Story 0.1)
   - Install Ollama on MacBook
   - Install Whisper and Piper
   - Configure GTX 5090 with Unsloth

2. **Run latency proof-of-concept** (Story 0.2)
   - Test Whisper → base LLM → Piper pipeline
   - Measure actual latency before fine-tuning
   - Validate <5s is achievable

3. **Begin audio transcription** (Story 1.1)
   - Start Whisper processing on Pimsleur audio
   - This can run overnight

### Risk to Watch:

**Latency** remains our highest technical risk. If the proof-of-concept shows >7s latency with the base model, we need to:
- Use smaller Whisper model
- Reduce LLM response length
- Consider streaming responses

---

## 4. Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| **Data Sufficiency** | 95% | Pimsleur audio is ideal; wasdas.com provides structure |
| **Tech Stack** | 90% | Proven tools; well-documented |
| **Timeline (3 weeks)** | 75% | Tight but achievable with focus |
| **Voice Latency <5s** | 70% | Needs validation in Phase 1 |
| **Fine-tuning Success** | 85% | Pimsleur data is high quality; QLoRA is reliable |

---

## 5. For Non-Technical Stakeholders

**In Plain English:**

We're building a German tutor that runs entirely on your laptop—no internet needed. You speak to it, it listens, thinks, and speaks back, all in under 5 seconds.

The AI learns to teach by studying 30 hours of professional German lessons (Pimsleur style). We also found a website with 32 structured German topics that gives us a ready-made curriculum.

We'll build the core product for MacBook first (3 weeks), then explore running it on smaller devices like Raspberry Pi later.

The biggest technical challenge is making the conversation feel fast and natural. We're targeting less than 5 seconds from when you stop speaking to when the tutor starts responding.

---

*This summary captures the key outcomes of the Architecture phase. Refer to the detailed artifacts for implementation specifics.*
