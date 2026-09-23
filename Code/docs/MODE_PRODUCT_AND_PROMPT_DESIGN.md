# LocalLingo Mode Product and Prompt Design

## Purpose

This document captures the current product decisions for the voice-enabled German tutor before deeper implementation work on UI, mode behavior, and Gemma 4 prompts.

The goal is to define, in concrete terms:

- which learning modes the product keeps
- what each mode is for
- what UI each mode needs
- what data each mode consumes
- what Gemma 4 should be instructed to do
- which questions remain open before implementation

---

## Final Visible Mode Set

### Core voice modes to keep for implementation finish

1. **Conversation** (merged with former Sentence Correction)
2. **Vocabulary Practice**

### Recommendation

For the final implementation pass, keep the two modes above as the visible product. Conversation absorbs the correction behavior so the learner always gets natural dialogue plus a corrected sentence, brief explanation, and repeat prompt. Vocabulary remains a focused word practice surface.

### Recommendation on additions/deletions

- **Keep these 2 as the main top-level modes**.
- **Do not keep too many top-level modes immediately**. Too many modes will dilute both UI and prompting quality.
- **Grammar Mode** remains useful background/planned work, but is not part of the final visible mode set.
- **Listening & Repeating** remains deferred because the merged Conversation mode already includes repeat prompts.
- **Roleplay** has been removed from the frozen product scope and is no longer part of the active code path.

---

## Product Philosophy

The tutor should feel like a **single German-speaking learning companion** rather than a set of disconnected tools.

Across all modes:

- the user speaks first or responds by voice
- all learner input should be voice-first
- the recognized text should be shown in the right-side UI so the learner can verify what the system heard
- the tutor gives guided spoken feedback
- the tutor remains encouraging, concise, and level-aware
- the interface should clearly show what mode the learner is in and what the next action is

---

## Shared UI Principles

## Layout behavior

### Confirmed direction

- The **orb remains visible**.
- When an active learning interaction begins, the **orb shifts to the left**.
- A **right-side mode panel** opens.
- The right-side panel is the main place for mode-specific UI.

### Shared right-side panel behavior

- panel appears when interaction starts
- panel content depends on mode
- panel stays visible through the session
- panel content is session-based, not persistent across unrelated sessions
- corrections, prompts, and recognized learner text should stay inside the right-side chat/work panel instead of appearing in separate disconnected UI zones

---

## Shared tutor behavior rules

- CEFR-aware (A1 / A2 / B1)
- supportive and non-judgmental
- avoid over-explaining unless the mode specifically asks for explanation
- keep responses short enough for spoken tutoring
- prioritize German learning value over generic chatbot behavior

---

## Shared Gemma 4 Prompting Rules

Based on the Gemma 4 prompt-format documentation, the project should use a clear role-based chat structure:

- `system` for stable tutor rules
- `user` for learner turn + mode metadata
- `model` for tutor output

### Prompting principles for this project

1. **Use a dedicated system instruction per mode**.
2. **Pass mode state explicitly** instead of expecting the model to infer it.
3. **Pass CEFR level explicitly**.
4. **Pass scenario / grammar / vocabulary topic explicitly when relevant**.
5. **Use structured output fields** for predictable frontend rendering.
6. **Do not enable Gemma thinking mode for normal tutoring turns initially**.
7. **Keep tutor outputs optimized for spoken delivery**, not essay-style prose.

### Practical implication

Each mode should likely have its own response schema, even if the schemas overlap.

### Current implementation status

The active backend does not yet use a dedicated schema per visible mode. `Code/backend/app/services/llm_tutor.py` currently builds one shared tutor prompt and output contract for the two visible modes (`free_conversation` and `vocabulary_practice`), then appends a short mode-specific context line. For A1/A2 the conversation mode also injects the focused correction policy. The richer mode-specific schemas in this document should be treated as design targets until the backend prompt builder is split by mode.

---

## Mode 1 — Free Conversation

## Goal

Practice speaking to a person naturally.

## Learning value

- speaking confidence
- turn-taking
- spontaneous production
- maintaining a real interaction

## Confirmed UI direction

- orb shifts left
- right panel opens with **chat UI**
- chat shows:
  - user message bubble
  - tutor message bubble
  - audio playback icon(s)
- history remains visible for the current session only

## Tutor behavior

- conversation should **flow naturally**
- correction strictness should be **moderate**
- the tutor should not interrupt every sentence with heavy instruction
- the tutor should favor **flow first, correction second**

## Suggested output structure

```json
{
  "mode": "free_conversation",
  "user_transcript": "...",
  "tutor_reply": "...",
  "light_correction": "...",
  "better_phrase": "...",
  "next_question": "...",
  "should_continue": true
}
```

## LLM system prompt intent

Gemma 4 should be told to:

- act as a friendly German tutor in natural conversation
- keep the conversation moving
- give only light/moderate correction
- ask a follow-up question when appropriate
- avoid turning the interaction into a grammar lecture

## Data used

- session conversation history
- CEFR level
- user transcript
- optional topic / chapter later if curriculum is added

---

## Mode 2 — Sentence Correction

## Goal

The learner says what they want to say in English and also attempts the sentence in German. The tutor corrects the German attempt if needed.

## Learning value

- mapping intention → correct German expression
- grammar correction
- vocabulary correction
- word order correction
- politeness/formality correction

## Confirmed behavior

- one sentence at a time
- always include:
  - what the learner said
  - corrected version
  - explanation
  - repeat prompt
- correct all relevant issues
- ask the learner to say the corrected version again

## Suggested UI

Right panel should use a **chat/workflow panel** rather than a detached correction card.

Suggested sections:

- learner English-intent transcript bubble
- learner German-attempt transcript bubble
- tutor correction bubble
- corrected sentence bubble/card inside the same right-side panel
- explanation bubble
- repeat prompt playback icon / retry bubble

## Suggested output structure

```json
{
  "mode": "sentence_correction",
  "english_intent": "...",
  "user_german_attempt": "...",
  "mistake_types": ["grammar", "word_order"],
  "corrected_sentence": "...",
  "explanation": "...",
  "repeat_prompt": "...",
  "encouragement": "..."
}
```

## LLM system prompt intent

Gemma 4 should be told to:

- compare English intent with the user’s German attempt
- preserve intended meaning
- produce the most natural CEFR-appropriate German sentence
- explain briefly and clearly
- always provide one clean repeat sentence

## Data used

- English source sentence
- German learner attempt
- CEFR level
- correction policy
- both learner inputs are captured by voice and then shown as text on the right-side panel

---

## Mode 3 — Vocabulary Practice

## Goal

Practice new words from structured word lists.

## Confirmed direction

- based on **multiple word lists** for A1 / A2 / B1
- word lists grouped by **level** and **topic / chapter**
- right-side UI should use a **flashcard / text panel**
- should teach:
  - how to use the word
  - whether it is noun / verb / pronoun / etc.
  - forms/usages where relevant

## Learning value

- active vocabulary usage
- grammar around word usage
- form recognition
- topic-based speaking practice

## Suggested UI

Right panel should show a **vocabulary practice card** with:

- target word
- level
- topic/chapter
- part of speech
- key forms
- usage example
- learner task prompt

## Suggested output structure

```json
{
  "mode": "vocabulary_practice",
  "target_word": "...",
  "part_of_speech": "noun",
  "level": "A2",
  "topic": "travel",
  "forms": {
    "base": "...",
    "plural": "...",
    "article": "..."
  },
  "usage_note": "...",
  "example_sentence": "...",
  "learner_prompt": "...",
  "feedback": "...",
  "better_answer": "..."
}
```

## LLM system prompt intent

Gemma 4 should be told to:

- focus the turn around one target word or a small set of words
- require active usage from the learner
- explain usage briefly
- stay within the target CEFR level and chapter/topic

## Data used

- A1/A2/B1 vocabulary lists
- topic/chapter mapping
- lexical metadata (part of speech, forms, translations, examples)
- optional weak-word history later

---

## Mode 4 — Roleplay

## Goal

Practice speaking in specific real-life scenarios.

## Confirmed direction

- the user gets a scenario selection UI element
- roleplay should use **different characters / voices**, not just the tutor voice
- character voices should differ from the default tutor voice
- voice references may come from Chatterbox sample voices or local reference files

## Learning value

- situational fluency
- functional language
- turn-taking under context
- confidence in real-world settings

## Suggested UI

Right panel should show:

- scenario title
- character name(s)
- short context setup
- visible speaking history
- who is speaking now

## Initial roleplay scenario set

The initial selectable scenario list should include:

- restaurant
- shopping
- train station
- doctor
- university
- apartment viewing
- job interview
- café
- airport

## Suggested output structure

```json
{
  "mode": "roleplay",
  "scenario": "restaurant",
  "character_name": "Waiter",
  "character_goal": "take the order politely",
  "character_reply": "...",
  "light_correction": "...",
  "better_phrase": "...",
  "next_roleplay_prompt": "...",
  "stay_in_character": true
}
```

## LLM system prompt intent

Gemma 4 should be told to:

- stay in scenario
- keep the roleplay realistic
- correct moderately, not constantly
- keep the learner moving through the situation
- avoid dropping out of character unless a correction layer is intentionally separated

## Data used

- selected scenario
- character definition
- CEFR level
- scenario objectives
- optional chapter/topic mapping later

---

## Mode 5 — Grammar Mode

Grammar is confirmed as a standalone mode.

## Confirmed grammar direction

- grammar content source should use **WasDas grammar concepts**
- support **A1 / A2 / B1**
- learner should get a UI option for **what to learn today**
- there should be a side UI element for grammar text/explanation
- open/embed the WasDas website next to the orb for the selected topic

## Goal

Practice one selected grammar concept in a focused way.

## Learning value

- explicit rule awareness
- targeted sentence production
- pattern repetition
- CEFR-aligned grammar progression

## Confirmed direction

- grammar content source should use **WasDas grammar concepts**
- support **A1 / A2 / B1**
- learner should get a UI option for **what to learn today**
- there should be a side UI element for grammar explanation text
- possibly open the WasDas website next to the orb

## Suggested UI

Right panel should show:

- initial “What do you want to study today?” selection step
- selected level
- grammar topic selector
- short concept summary
- example sentence(s)
- learner task prompt
- correction/result card

Optional extension:

- embedded WasDas reference panel aligned to the chosen grammar topic

## Suggested output structure

```json
{
  "mode": "grammar_mode",
  "level": "A2",
  "grammar_topic": "dative_articles",
  "concept_summary": "...",
  "example": "...",
  "learner_prompt": "...",
  "user_answer": "...",
  "mistake_types": ["case", "article"],
  "corrected_sentence": "...",
  "explanation": "...",
  "retry_prompt": "..."
}
```

## LLM system prompt intent

Gemma 4 should be told to:

- focus only on the selected grammar concept
- ask for one targeted learner response at a time
- correct specifically against that concept
- explain briefly, clearly, and at CEFR level
- always give a retry sentence or follow-up prompt

## Data used

- WasDas-derived grammar concept list
- CEFR mapping A1/A2/B1
- grammar topic metadata
- short examples and rule summaries

## Confirmed grammar flow

1. learner opens Grammar Mode
2. learner is asked what they want to study
3. learner selects level and grammar topic
4. orb stays visible on the left
5. WasDas content for that grammar topic opens/embeds on the right
6. Gemma handles practice turns, corrections, and retries around that selected concept

---

## Conversation UI Recommendation

The user proposed a strong direction for Free Conversation:

- orb shifts left
- right-side chat UI appears
- conversation builds over time

### Recommendation

Use this as the **primary conversational layout pattern**.

Then adapt the right panel by mode:

- Free Conversation → chat timeline
- Sentence Correction → correction workflow inside chat/work panel
- Vocabulary Practice → flashcard/task card
- Roleplay → scenario + character chat timeline
- Grammar Mode → topic selector + WasDas pane + guided practice thread

---

## Roleplay Voice Strategy

The user wants roleplay characters to sound different from the tutor.

### Confirmed direction

- tutor voice is used whenever the tutor interrupts to correct or explain
- character voices are used for in-character roleplay turns
- character references should initially be sourced from Chatterbox demo/sample voices

### Implication

This requires a **voice reference library** for named characters.

Recommended structure later:

```text
Code/models/tts/chatterbox/refs/
  tutor_default.wav
  roleplay_waiter.wav
  roleplay_cashier.wav
  roleplay_professor.wav
  roleplay_landlord.wav
```

### Open caution

If using public sample voices from external demo pages, confirm what may be reused in the repository or local runtime.

---

## Gemma 4 Prompt Architecture Recommendation

For each mode, prompt construction should likely use:

1. **System instruction** — stable tutor behavior for that mode
2. **Context block** — CEFR, scenario/topic/target word
3. **User block** — learner transcript / English intent / target task
4. **Output contract** — required structured fields

### Recommendation

Do not use one generic system prompt for all modes.

Instead, create:

- one shared tutor identity block
- one mode-specific behavior block per mode
- one schema block per mode

---

## Confirmed Decisions Summary

- Final visible top-level modes:
  - Conversation (merged with former Sentence Correction)
  - Vocabulary Practice
- Conversation mode should use chat UI with right-side panel
- Conversation mode should always include the full correction package: corrected sentence, short explanation, and a repeat prompt that is auto-spoken
- For A1/A2 the merged Conversation mode uses a focused correction policy (highest-impact error first, short tutor_says, voice-first)
- For B1 the merged Conversation mode is lighter and flow-oriented
- Vocabulary should use A1/A2/B1 word lists grouped by topic/chapter
- Roleplay has been removed from the visible product and from the settings panel
- Grammar mode is deferred/hidden for this implementation finish
- All learner input should be voice-first, with recognized text shown on the right
- Sentence correction should stay inside the right-side chat/work panel
- Listening & Repeating is deferred/hidden and should not be presented as a completed mode

---

## Open Questions

1. **Vocabulary forms**
   - What exact form metadata should be stored per part of speech?
   - Example: noun article/plural, verb infinitive/Präsens/Perfekt, pronoun case table, etc.

2. **Roleplay voice library**
   - Which exact characters/scenarios should get distinct reference voices first?

3. **WasDas embedding implementation**
   - Should WasDas be embedded directly in-app, or opened in a dedicated side browser/webview panel?

---

## Suggested Next Documentation Steps

After the remaining open questions are answered, create:

1. `Code/docs/GEMMA4_MODE_PROMPTS.md`
   - system prompt per mode
   - user prompt template per mode
   - output schema per mode

2. `Code/docs/MODE_UI_BLUEPRINT.md`
   - screen layout per mode
   - side panel behavior
   - state transitions

3. `Code/docs/LEARNING_CONTENT_MAP.md`
   - A1/A2/B1 word lists
   - grammar concept map
   - roleplay scenario library
