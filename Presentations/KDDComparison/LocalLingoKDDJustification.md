# LocalLingo KDD Diagram Justification

This note explains whether `tikz/LocalLingoKDDMachineLearningPipeline.tikz` is justified for the **current implemented LocalLingo project**. It only refers to the modes and data stores that are present in the existing code path: **Conversation**, **Correction**, and **Vocabulary**.

## Verdict

The diagram is justified if it is presented as a **KDD-inspired local tutoring pipeline**, not as a model-training pipeline.

LocalLingo does not train Whisper, OpenEuroLLM, or Chatterbox from learner data. Instead, it selects learner input and local resources, prepares them for the active mode, transforms them into structured prompts or frontend trainer data, runs local inference, returns tutor output, and stores progress locally.

## What is actually built

The visible built modes are:

| Built mode | Current pipeline use |
| --- | --- |
| Conversation | Learner speech or typed text is converted to a transcript, sent to the LLM as a conversation prompt, rendered as a tutor reply, spoken with TTS, and stored as conversation turns. |
| Correction | Learner speech or typed German text is transcribed/normalized, sent to the LLM as a correction task, returned as structured correction JSON, rendered as a correction card, spoken through TTS, and stored as a session. |
| Vocabulary | The frontend uses local vocabulary JSON for trainer cards and answer choices. TTS can pronounce German words/sentences. The visible score is handled in the frontend trainer state. |

The justification below is limited to these three built modes.

## Data stores currently used

| Data store | How it is used |
| --- | --- |
| `Code/data/progress.sqlite3` | Local SQLite progress/history database. In the active tutor pipeline it stores sessions, correction repeat attempts, and conversation turns through `Code/backend/app/db.py`. |
| `Code/data/vocab_a1_a2_b1_seed.json` | Vocabulary trainer data loaded by `/api/vocabulary/trainer`. |
| `Code/data/de_en_core_dict.json` | Local dictionary data used by the click-to-translate feature. |
| `Code/docs/llm_eval_results.json` and `Code/eval/a1_a2_correction_eval_set.json` | Evaluation artifacts used to support model comparison and correction testing, not live learner training. |

The SQLite database is a progress and history database. It is not a model-training database.

## Mapping from diagram blocks to the existing code

| Diagram block | Meaning for the current project | Code evidence |
| --- | --- | --- |
| Local Data `(SQLite + JSON)` | Local progress/history plus JSON resources for vocabulary, dictionary lookup, and evaluation evidence. | `Code/data/progress.sqlite3`, `Code/data/vocab_a1_a2_b1_seed.json`, `Code/data/de_en_core_dict.json`, `Code/backend/app/db.py` |
| Data Selection | The active turn selects transcript/audio, CEFR level, and one of the built modes: Conversation, Correction, or Vocabulary. | `/api/transcribe`, `/api/tutor`, `/api/vocabulary/trainer` in `Code/backend/app/main.py`; mode schema in `Code/backend/app/schemas.py` |
| Data Preprocessing | Uploaded audio is prepared for MLX Whisper; typed text is normalized through the backend path; local JSON is loaded for vocabulary/dictionary use. | `Code/backend/app/main.py`, `Code/backend/app/services/mlx_asr.py`, `Code/backend/app/services/dictionary.py` |
| Prompt Transformation | For Conversation and Correction, transcript + CEFR + mode become a structured LLM prompt with expected JSON fields. Vocabulary trainer data is transformed by frontend logic into cards/choices. | `Code/backend/app/services/llm_tutor.py`, `Code/frontend/app.js` |
| ASR, LLM and TTS | Built local AI path: MLX Whisper transcribes speech, OpenEuroLLM-German generates conversation/correction output, and Chatterbox generates WAV audio. | `mlx_asr.py`, `llm_tutor.py`, `chatterbox_tts.py`, `Code/docs/FINAL_MODEL_STACK.md` |
| Evaluation & Verification | The built system is checked through health checks, syntax/JSON checks, correction smoke testing, TTS testing, and LLM model comparison. | `Code/docs/FINAL_MODEL_TESTING_NOTES.md`, `Code/docs/LLM_MODEL_COMPARISON.md`, `Code/eval/a1_a2_correction_eval_set.json` |
| New Learner Data | New runtime input consists of microphone audio, typed text, CEFR/mode selections, correction repeat attempts, and vocabulary answer clicks. | `/api/transcribe`, `/api/tutor`, `/api/repeat`, `/api/vocabulary/trainer` in `main.py`; vocabulary answer handling in `Code/frontend/app.js` |
| Local AI Inference | The deployed stack applies frozen local models; it does not train model weights. | Runtime config in `main.py`; `Code/docs/FINAL_MODEL_STACK.md` |
| Tutor Results | Output shown/heard by the learner: conversation reply, correction card fields, repeat prompt, vocabulary card/audio, and generated WAV response. | `Code/backend/app/schemas.py`, `Code/backend/app/main.py`, `Code/frontend/app.js` |
| Monitoring | The built app exposes runtime health/config and stores tutor records that can be reviewed through history/statistics endpoints. | `/health`, `/api/dev/config`, `/api/history`, `/api/stats`, `Code/backend/app/db.py` |

## Why this is a valid KDD-inspired structure

The diagram is valid because the implemented pipeline follows the same broad KDD sequence:

1. **Selection**: choose learner input, CEFR level, and built mode.
2. **Preprocessing**: prepare audio/text and load the local JSON/SQLite data needed by that mode.
3. **Transformation**: turn selected inputs into LLM prompts, JSON contracts, or vocabulary trainer cards.
4. **Processing / local inference**: run ASR, LLM, and TTS where the selected mode needs them.
5. **Evaluation / verification**: check model choice, correction behavior, endpoint health, JSON validity, and generated audio.
6. **Result storage and review**: save tutor sessions, conversation turns, and correction repeat attempts in SQLite; use JSON data and frontend state for the vocabulary trainer.

This is not KDD in the sense of training a new ML model. It is KDD as a project-method lens for how the implemented local tutoring system selects data, processes it, produces tutor output, and verifies the result.

## Presentation wording

Use this wording:

> This diagram uses KDD as a project-method lens for the implemented LocalLingo pipeline. The system selects learner input, CEFR level, and mode; prepares audio/text and local JSON resources; transforms the input into prompts or vocabulary cards; runs local ASR, OpenEuroLLM, and Chatterbox where needed; returns tutor results; and stores progress in SQLite. It does not train model weights from the learner database.

Short slide caption:

> KDD-inspired workflow for the built LocalLingo modes: Conversation, Correction, and Vocabulary, using local JSON resources, SQLite progress storage, and local ASR/LLM/TTS inference.

## Claims to avoid

- Do not say that SQLite trains the model.
- Do not say that learner history updates model weights.
- Do not justify the final diagram using modes outside Conversation, Correction, and Vocabulary.

## Final assessment

The current diagram is justified for the existing structure **after the labels `Local Data (SQLite + JSON)` and `Local AI Inference` are used**. These labels correctly describe what the repository does today: local data selection and storage, prompt/data transformation, frozen local inference, and verification of the built tutoring modes.
