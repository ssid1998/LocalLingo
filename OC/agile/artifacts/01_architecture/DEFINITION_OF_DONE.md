# Definition of Done: LocalLingo

**Version:** 1.0
**Created:** 2026-04-01
**Phase:** 01_architecture

---

## Purpose

This document defines the quality standards that every User Story must meet before it can be considered "Done." These criteria ensure consistency, prevent technical debt, and maintain a demo-ready state throughout development.

> **Why This Matters:** In a 3-week project, there's no time to "fix it later." Every story must be complete when marked done, or problems will compound.

---

## Universal Definition of Done (All Stories)

Every story, regardless of type, must satisfy these criteria:

### 1. Code Quality

| Criterion | Check |
|-----------|-------|
| **Works on Target Platform** | Tested on MacBook M2 Max |
| **No Hardcoded Paths** | Uses relative paths or environment variables |
| **Error Handling** | Graceful failures with meaningful error messages |
| **No Debug Code** | Remove print statements, commented code, TODOs |
| **Documented** | Functions have docstrings explaining purpose and parameters |

### 2. Testing

| Criterion | Check |
|-----------|-------|
| **Manual Test Passed** | Developer has manually verified the feature works |
| **Edge Cases Considered** | Empty input, long input, special characters tested |
| **Demo Scenario Works** | Can be shown in a live demo without issues |

### 3. Documentation

| Criterion | Check |
|-----------|-------|
| **README Updated** | If story adds new functionality, README reflects it |
| **Usage Example** | Clear example of how to use the feature |
| **Known Limitations** | Any limitations or quirks are documented |

---

## Story-Type Specific Criteria

### `[DATA]` Stories - Data Preparation

| Criterion | Check |
|-----------|-------|
| **Data Validated** | Spot-check confirms data quality (>95% accuracy) |
| **Format Documented** | Schema/format of output data is documented |
| **Reproducible** | Script can regenerate the data from source |
| **Size Documented** | Number of records, file size, token count recorded |
| **Backup Exists** | Raw data preserved; processed data is separate |

**Example for Story 1.1 (Transcription):**
```
[ ] Whisper transcription script runs without errors
[ ] 10 random segments manually verified for accuracy
[ ] Output format: JSON with {timestamp, text, language}
[ ] Total: X hours transcribed, Y tokens generated
[ ] Raw audio preserved in /data/raw/audio/
```

---

### `[ARCH]` Stories - Architecture/Infrastructure

| Criterion | Check |
|-----------|-------|
| **Environment Reproducible** | setup.sh or requirements.txt allows fresh install |
| **Configuration Externalized** | No secrets in code; use .env or config files |
| **Performance Baseline** | Key metrics measured and documented |
| **Rollback Possible** | Can revert to previous state if needed |

**Example for Story 2.2 (Fine-tuning Environment):**
```
[ ] requirements.txt includes all dependencies with versions
[ ] CUDA version documented (12.x)
[ ] GPU memory usage documented (~20GB for 7B QLoRA)
[ ] Test training job completes in expected time
[ ] Instructions to set up on a fresh machine exist
```

---

### `[FEAT]` Stories - User-Facing Features

| Criterion | Check |
|-----------|-------|
| **User Can Complete Task** | End-to-end user journey works |
| **Latency Acceptable** | Voice features: <5s; UI features: <1s response |
| **Errors Are Friendly** | User sees helpful message, not stack trace |
| **Accessible** | Works with keyboard; text visible on screen |
| **Demo-Ready** | Can be shown to stakeholders without caveats |

**Example for Story 4.1 (Freeform Conversation):**
```
[ ] User can start a conversation by speaking
[ ] Tutor responds in <5 seconds
[ ] Conversation maintains context for 5+ turns
[ ] Tutor corrects errors gently (verified with test cases)
[ ] "Conversation feels natural" - subjective check passed
[ ] Works offline (WiFi disabled test)
```

---

### `[RESEARCH]` Stories - Investigation

| Criterion | Check |
|-----------|-------|
| **Decision Documented** | Clear recommendation with rationale |
| **Alternatives Considered** | At least 3 options evaluated |
| **Evidence Provided** | Benchmarks, tests, or references support decision |
| **Actionable** | Next steps are clear |

**Example for Story 2.1 (Model Research):**
```
[ ] Comparison table with 5+ models
[ ] Each model tested with 5 German prompts
[ ] Inference speed measured on MacBook
[ ] Memory usage documented
[ ] Recommendation: "Use Mistral 7B because..."
[ ] Risks of chosen model documented
```

---

### `[DOCS]` Stories - Documentation

| Criterion | Check |
|-----------|-------|
| **Audience Appropriate** | Written for intended reader (beginner vs. expert) |
| **Complete** | Covers all sections required |
| **Accurate** | Technical details verified against actual implementation |
| **Formatted** | Consistent headings, code blocks, no broken links |
| **Reviewed** | Read through once for clarity and typos |

**Example for Story 6.3 (Beginner Manual):**
```
[ ] No jargon without explanation
[ ] Every command is copy-paste ready
[ ] Screenshots for complex steps
[ ] Tested: fresh reader can follow without asking questions
[ ] Glossary included for technical terms
```

---

## Voice Pipeline Specific Criteria

Since voice interaction is core to LocalLingo, these additional criteria apply to all voice-related stories:

| Criterion | Target | How to Verify |
|-----------|--------|---------------|
| **STT Accuracy** | >90% word accuracy | Test with 20 phrases, count errors |
| **TTS Pronunciation** | German sounds correct | Native speaker review or self-check |
| **End-to-End Latency** | <5 seconds | Stopwatch from speech end to audio start |
| **Handles Silence** | Graceful timeout | Wait 10s without speaking, no crash |
| **Handles Noise** | Reasonable behavior | Test with background music |
| **Works Offline** | No network required | Disable WiFi, test full conversation |

---

## German Language Quality Criteria

For all features that generate German content:

| Criterion | Check |
|-----------|-------|
| **Grammar Correct** | No obvious grammatical errors in output |
| **Vocabulary Appropriate** | A1-A2 level words used (no advanced vocabulary) |
| **Umlauts Correct** | ä, ö, ü, ß displayed and pronounced correctly |
| **Teaching Style** | Responses feel educational, not just conversational |
| **Bilingual Balance** | Mix of German and English appropriate for beginners |

---

## MVP Completion Criteria

The entire MVP is "Done" when:

| Criterion | Check |
|-----------|-------|
| **All Phase 1-4 Stories Done** | Every story meets its DoD |
| **Demo Script Tested** | Full 10-minute demo runs without issues |
| **Backup Demo Ready** | Video recording exists if live demo fails |
| **Documentation Complete** | Report, Manual, and Presentation exist |
| **Runs Offline** | Complete demo works without internet |
| **Stakeholder Approval** | Demo shown to at least one person, feedback positive |

---

## Checklist Template

Copy this checklist for each story in your sprint:

```markdown
## Story X.X: [Story Name]

### Universal Criteria
- [ ] Works on MacBook M2 Max
- [ ] No hardcoded paths
- [ ] Error handling in place
- [ ] No debug code remaining
- [ ] Functions documented

### Testing
- [ ] Manual test passed
- [ ] Edge cases tested
- [ ] Demo scenario works

### Documentation
- [ ] README updated (if applicable)
- [ ] Usage example provided
- [ ] Limitations documented

### Story-Specific Criteria
- [ ] [Add criteria from story type section]
- [ ] [Add criteria from story type section]
- [ ] [Add criteria from story type section]
```

---

*This Definition of Done ensures that "done" means "truly done"—not "works on my machine" or "mostly finished." Hold yourself to this standard.*
