# LLM Prompts and Inputs by Mode

This document describes the current local tutor setup and what is sent to the LLM for each visible mode.

## Current Runtime

| Component | Current setup | Notes |
|---|---|---|
| ASR | `mlx-community/whisper-large-v3-turbo` through `mlx-whisper` | Conversation uses auto language detection. Correction mode passes `language="de"` to avoid German speech being detected as Icelandic/Welsh/etc. |
| LLM | Ollama `/api/chat` with `jobautomation/OpenEuroLLM-German` | Default model is set in `start.sh` and backend runtime config. |
| TTS | MLX Chatterbox local voice `chatterbox-de` | Frontend currently forces the whole spoken line through `lang=de` as one TTS call. English phrases are spoken with German-accent pronunciation by design. |
| Storage | SQLite `Code/data/progress.sqlite3` | Sessions, repeat attempts, vocabulary progress, and conversation turns. |

Ollama options used by `LlamaCppTutorService`:

```json
{
  "model": "jobautomation/OpenEuroLLM-German",
  "stream": false,
  "options": {
    "temperature": 0.35,
    "top_p": 0.88,
    "repeat_penalty": 1.15,
    "num_predict": 512
  }
}
```

## High-Level Request Flow

```text
Mic audio or typed text
  -> /api/transcribe for mic audio
     - correction mode: Whisper language="de"
     - conversation mode: Whisper auto language detection
  -> /api/tutor
     form fields: transcript, cefr_level, practice_mode, scenario, grammar_topic
  -> LlamaCppTutorService.generate_feedback()
  -> per-mode prompt builder
  -> Ollama jobautomation/OpenEuroLLM-German
  -> JSON parser and JSON-only retry if needed
  -> per-mode post-processing policy
  -> Pydantic response model
  -> frontend mode renderer
  -> Chatterbox TTS for the spoken line
```

## Visible Modes

The frontend exposes three modes:

| UI label | `practice_mode` | LLM path |
|---|---|---|
| Conversation | `free_conversation` | Yes |
| Correction | `pronunciation_correction` | Yes |
| Vocabulary | `vocabulary_practice` | No for the trainer UI; only TTS/local card logic |

## Shared `/api/tutor` Inputs

| Field | Type | Use |
|---|---|---|
| `transcript` | `str` | Text after ASR or typed input. |
| `cefr_level` | `A1`, `A2`, `B1` | Controls language mix, length caps, and prompt wording. |
| `practice_mode` | `PracticeMode` | Selects prompt, parser fields, post-processing, and response schema. |

## Response Schemas

### `ConversationFeedback`

```json
{
  "mode": "free_conversation",
  "reply": "spoken tutor reply",
  "reply_en": "English subtitle only",
  "follow_up": "optional follow-up",
  "light_correction": "optional light correction",
  "light_correction_en": "English subtitle for light correction",
  "cefr_level": "A1"
}
```

Frontend behavior:

- Speaks `reply` once.
- Shows `reply_en` as subtitle only.
- Does not show the correction card.
- Keeps conversation memory in process and stores turns in SQLite.

### `CorrectionFeedback`

```json
{
  "mode": "pronunciation_correction",
  "you_said": "what ASR/manual input produced",
  "correct_version": "minimum-change corrected German sentence",
  "explanation": "short English rule explanation",
  "explanation_en": "same or expanded English explanation",
  "tutor_says": "short spoken feedback",
  "tutor_says_en": "English subtitle only",
  "repeat_prompt": "corrected sentence for learner to repeat",
  "repeat_prompt_en": "English subtitle for repeat prompt",
  "cefr_level": "A1",
  "mistake_type": "none_detected | grammar | vocabulary | pronunciation | word_order | general_correction"
}
```

Frontend behavior:

- Speaks `tutor_says` only.
- Shows `repeat_prompt` on screen; it is not auto-spoken as a second TTS call.
- Renders a correction card with the heard sentence, corrected sentence, explanation, tutor feedback, and repeat prompt.

### `VocabFeedback`

```json
{
  "mode": "vocabulary_practice",
  "tutor_says": "short acknowledgement",
  "cefr_level": "A1"
}
```

The visible vocabulary trainer does not normally call this LLM path. It uses local vocabulary data and TTS speaker buttons.

## Conversation Mode Prompt

Conversation mode uses `_build_conversation_prompt()`.

Current A1 behavior:

- Natural code-switching is allowed.
- If the learner speaks English, the tutor answers the actual question partly in simple English and partly in German.
- The prompt explicitly avoids full German sentence followed by full English translation.
- The prompt avoids generic disclaimers like `I can help in simple English too`.

Example target style:

```json
{
  "reply": "I am your German tutor. Ich heiße Klaus. Und du?",
  "reply_en": "I am your German tutor. My name is Klaus. And you?",
  "follow_up": "Und du?",
  "light_correction": "",
  "light_correction_en": ""
}
```

Post-processing in `_apply_conversation_policy()`:

- Dedupe repeated sentences.
- A1 length cap: 35 words.
- A2 length cap: 50 words.
- B1 length cap: 60 words.
- If A1 learner input is English and the model replies German-only, add a short natural English opener only when needed.

## Correction Mode Prompt

Correction mode uses `_build_correction_prompt()` plus `_correction_focused_policy()`.

Current goals:

- Correct one German learner sentence.
- Preserve meaning, verbs, modal verbs, topic words, and formality.
- Use minimum-change corrections.
- Do not rewrite the sentence into a different sentence.
- Do not mark broken case/article/capitalization errors as `none_detected`.
- For actual mistakes, set `repeat_prompt` to the corrected sentence.
- For correct sentences, set `mistake_type="none_detected"`, keep `correct_version` equal to `you_said`, and leave `repeat_prompt` empty.

Current A1 spoken feedback style:

- Short.
- May code-switch naturally.
- English is used as a brief support phrase, not as a full translation.
- Full English translations live in `*_en` subtitle fields and are not spoken.

Example target correction:

```json
{
  "you_said": "Kannst du mir hören?",
  "correct_version": "Kannst du mich hören?",
  "explanation": "This verb needs an accusative object: 'mich' or 'dich'.",
  "tutor_says": "Fast richtig! Use mich oder dich here.",
  "repeat_prompt": "Kannst du mich hören?",
  "mistake_type": "grammar"
}
```

## Correction Post-Processing

Correction mode is LLM-authoritative again. The backend asks `jobautomation/OpenEuroLLM-German` to decide whether the learner sentence is correct and to produce the correction package.

Post-processing now focuses on UI safety and formatting:

- normalize missing fields;
- dedupe repeated sentences;
- keep `tutor_says` short enough for TTS;
- keep `repeat_prompt` present when the LLM says there is a mistake;
- keep `repeat_prompt` empty when the LLM says `none_detected`.

The backend should not maintain Python sentence-specific correction rules as the primary authority.

## Root Cause of the Correction-Mode Problem

The repeated false `Richtig` results are not caused primarily by the frontend. The frontend displays the `mistake_type` and fields returned by the backend.

The root cause was product integration, not model capability:

1. `_expected_fields_from_prompt()` used to classify prompts as conversation prompts whenever the word `reply` appeared.
2. The correction prompt contains ordinary words like `reply`, so correction prompts could be validated against the wrong response schema.
3. That caused the JSON retry path to run unnecessarily.
4. The retry path previously kept only the user message and replaced the correction system prompt with a generic JSON-only prompt.
5. As a result, OpenEuroLLM lost the tutor/correction instructions that work well in direct `ollama run` usage.

The fix is:

```text
Correction prompt
  -> validate against correction fields first (`correct_version`, `you_said`, etc.)
  -> if retry is needed, preserve the original correction system prompt
  -> let OpenEuroLLM decide correction package
```

Next implementation path:

1. Keep OpenEuroLLM as correction authority.
2. Improve prompt quality instead of adding Python correction rules.
3. Add observability for raw model output when debugging correction regressions.
4. Keep conversation mode on OpenEuroLLM because it performs well there.

## TTS Behavior

The frontend currently forces the entire spoken line through Chatterbox with `lang=de`.

Reason:

- The user prefers one consistent Chatterbox German voice.
- English phrases are acceptable with German-accent pronunciation.
- The previous mixed-language split caused broken word-level chunks and inconsistent voices.

Current behavior:

- `speak(text)` sends one backend TTS call for the full line.
- Backend endpoint: `/api/tts?voice=chatterbox-de&lang=de&quality=fast`.
- `*_en` fields are subtitles only.

## Persistence

`save_session()` stores the normalized learner transcript and per-mode fields:

| Mode | `raw_transcript` | `corrected_sentence` | `explanation` | `tutor_response` | `repeat_prompt` | `mistake_type` |
|---|---|---|---|---|---|---|
| Conversation | learner transcript | empty | light correction | reply | follow-up | `conversation` |
| Correction | learner transcript | corrected version | explanation | tutor_says | repeat_prompt | model/rule mistake type |
| Vocabulary | empty | empty | empty | tutor_says | empty | `vocab_ack` |

Conversation turns are also written to `conversation_turns`.

## Code Reference

| Area | File |
|---|---|
| FastAPI endpoints | `Code/backend/app/main.py` |
| ASR service | `Code/backend/app/services/mlx_asr.py` |
| LLM prompt builders and policies | `Code/backend/app/services/llm_tutor.py` |
| TTS service | `Code/backend/app/services/chatterbox_tts.py` |
| Schemas | `Code/backend/app/schemas.py` |
| Persistence | `Code/backend/app/db.py` |
| Frontend mode dispatch and TTS | `Code/frontend/app.js` |
| Visible mode selector | `Code/frontend/index.html` |
