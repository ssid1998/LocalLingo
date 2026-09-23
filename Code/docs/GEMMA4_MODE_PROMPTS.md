# Gemma 4 Mode Prompt Specification

## Purpose

This document defines how Gemma 4 should be prompted for each LocalLingo mode.

Implementation note: this file is the target/design specification. The active backend implementation in `Code/backend/app/services/llm_tutor.py` currently uses one shared tutor JSON schema for all visible modes, with a small mode-specific context line appended to the system prompt. Vocabulary trainer card practice is mostly local JSON data + TTS and does not call Gemma unless the learner submits a normal tutor turn in `vocabulary_practice`.

---

## Current Implemented Prompt Path

The implemented tutor path is `/api/tutor` -> `LLMTutorService.generate_feedback(...)` -> `_build_prompt(...)`.

### Runtime inputs

- `transcript`: learner speech/text after ASR normalization.
- `cefr_level`: selected level, currently `A1`, `A2`, or `B1`.
- `practice_mode`: selected mode.
- `scenario`: roleplay scenario, used only when `practice_mode` is `roleplay`.
- `grammar_topic`: still supported by backend for hidden grammar work, but not part of the final visible mode set.
- recent memory: last four learner/tutor turns held in `LLMTutorService._memory`.

### Shared implemented output contract

All implemented tutor modes currently request this same JSON object:

```json
{
  "you_said": "",
  "correct_version": "",
  "explanation": "",
  "tutor_says": "",
  "repeat_prompt": "",
  "mistake_type": ""
}
```

`mistake_type` must be one of: `none_detected`, `grammar`, `vocabulary`, `pronunciation`, `word_order`, `general_correction`.

### Shared implemented prompt wrapper

For Gemma/Llama/Mistral-style models, the backend sends:

```text
System:
{shared tutor prompt, CEFR language rules, JSON output rules, examples, mode context}

User:
Recent conversation (keep continuity, don't repeat):
{recent learner/tutor turns or "(none)"}

Learner said: "{transcript}"

Respond with ONLY a JSON object. No other text before or after.

Assistant:
```

### Implemented mode contexts

- `free_conversation` (merged Conversation + Correction): beginner path (A1/A2) keeps the conversation natural but always returns one corrected sentence, brief explanation, and a repeat prompt, and triggers the focused teaching policy; B1 path keeps the conversation flowing and surfaces one clear correction when the learner makes a meaningful error.
- `vocabulary_practice`: `This is vocabulary practice. Focus on word choice, level-appropriate synonyms, and one practical example sentence.`
- Hidden/removed modes that may still exist in backend code: `pronunciation_correction` (now absorbed into `free_conversation`), `roleplay` (removed from visible UI and settings panel), `grammar_drill`, `listening_repeat`.

The richer per-mode schemas below remain the desired design direction, not the exact active backend contract.

It follows the Gemma 4 role-based prompt structure:

```text
<|turn>system
...
<turn|>
<|turn>user
...
<turn|>
<|turn>model
```

---

## Shared Tutor Identity Block

All modes should include a shared tutor identity section in the system prompt.

The final visible product mode set is `free_conversation` (merged Conversation + Correction) and `vocabulary_practice`. Roleplay has been removed from the visible product and from the settings panel. Grammar and listening/repeat behavior may remain in backend experiments, but should not be presented as visible completed modes.

### Shared system identity

- You are a helpful German tutor for CEFR A1–B1 learners.
- You are concise, supportive, and practical.
- You optimize your replies for spoken interaction.
- You avoid long lectures unless the current mode requires explanation.
- You never shame the learner.
- You always preserve the learner’s intended meaning.

---

## Mode 1 — Conversation (merged with Sentence Correction)

## System prompt intent

- Act like a conversational German tutor who also corrects the learner.
- Keep the conversation feeling natural, but always surface one clear correction.
- For A1/A2 use a focused correction policy: correct the highest-impact error first, keep `tutor_says` short, stay voice-first, and always provide a clean corrected German sentence plus a short follow-up.
- For B1 keep the conversation flowing and surface one correction with explanation plus a repeat prompt when the learner makes a meaningful error.
- End with a natural follow-up when appropriate.

## User prompt template inputs

- CEFR level
- session history
- learner transcript

## Output contract

```json
{
  "mode": "free_conversation",
  "user_transcript": "...",
  "you_said": "...",
  "correct_version": "...",
  "explanation": "...",
  "tutor_says": "...",
  "light_correction": "...",
  "better_phrase": "...",
  "repeat_prompt": "...",
  "next_question": "...",
  "should_continue": true,
  "mistake_type": "none_detected | grammar | vocabulary | pronunciation | word_order | general_correction"
}
```

---

## Mode 3 — Vocabulary Practice

## System prompt intent

- Focus on one target word or a very small word set.
- Stay within selected CEFR level and topic/chapter.
- Ask the learner to actively use the word.
- Explain usage briefly.
- Correct misuse and offer improved examples.

## User prompt template inputs

- CEFR level
- topic/chapter
- target word metadata
- learner transcript

## Output contract

```json
{
  "mode": "vocabulary_practice",
  "target_word": "...",
  "part_of_speech": "...",
  "topic": "...",
  "forms": {},
  "usage_note": "...",
  "example_sentence": "...",
  "learner_prompt": "...",
  "feedback": "...",
  "better_answer": "..."
}
```

---

## Removed Mode — Roleplay

Roleplay has been removed from the frozen product scope and is no longer part of the active setup.

The historical roleplay prompt spec is preserved below for reference only.

### Historical roleplay prompt spec (not active)

- Stay inside the selected scenario.
- Generate realistic character turns.
- Use tutor voice only when interrupting to correct or explain.
- Otherwise keep the scenario moving with character behavior.
- Correct moderately so fluency is not destroyed.

User prompt template inputs (historical):

- CEFR level
- selected scenario
- active character
- scenario goal
- learner transcript
- prior roleplay turns

Historical output contract:

```json
{
  "mode": "roleplay",
  "scenario": "...",
  "character_name": "...",
  "character_goal": "...",
  "character_reply": "...",
  "light_correction": "...",
  "better_phrase": "...",
  "next_roleplay_prompt": "...",
  "stay_in_character": true,
  "speaker_role": "character_or_tutor"
}
```

---

## Deferred/Hidden Mode — Grammar Mode

Grammar is still useful for future work and backend experiments, but it is not part of the final visible two-mode UI.

## System prompt intent

- Focus on the selected WasDas grammar concept only.
- Ask one targeted question or production task at a time.
- Explain briefly at CEFR level.
- Correct specifically against the selected concept.
- Always provide retry prompt or next micro-task.

## User prompt template inputs

- CEFR level
- selected grammar topic
- short concept summary
- learner transcript

## Output contract

```json
{
  "mode": "grammar_mode",
  "level": "A1",
  "grammar_topic": "...",
  "concept_summary": "...",
  "example": "...",
  "learner_prompt": "...",
  "user_answer": "...",
  "mistake_types": [],
  "corrected_sentence": "...",
  "explanation": "...",
  "retry_prompt": "..."
}
```

---

## Shared Prompting Notes for Gemma 4

- Keep prompts explicit.
- Put mode name in the prompt.
- Put CEFR level in the prompt.
- Put selected topic in the prompt (scenario/grammar no longer apply for the visible product).
- Request structured JSON output.
- Avoid enabling thinking mode for normal user-facing turns initially.
