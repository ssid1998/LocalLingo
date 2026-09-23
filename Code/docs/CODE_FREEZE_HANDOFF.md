# Code Freeze Handoff

Date: 2026-06-18

## Final Runtime Stack

- ASR: `mlx_whisper` using `mlx-community/whisper-large-v3-turbo`
- LLM: `ollama_openeurollm` using `jobautomation/OpenEuroLLM-German`
- TTS: `chatterbox` with frontend requests sent as `voice=chatterbox-de&lang=de`
- Storage: local SQLite at `Code/data/progress.sqlite3`
- Server: FastAPI on `http://127.0.0.1:8000`

## Final Product Modes

- Conversation: lightweight bilingual/code-switched tutor replies for A1 learners.
- Correction: OpenEuroLLM is the correction authority. The LLM returns structured JSON with separate UI fields and spoken TTS text.
- Vocabulary: local vocabulary trainer with German audio, English answer choices, usage examples, and click-to-translate word popovers.

## Correction Mode Contract

- Spoken by TTS: `tutor_says` only.
- Correction card UI: `you_said`, `correct_version`, `explanation`, `repeat_prompt`, `mistake_type`.
- English explanation toggle: `explanation_en` is shown via the `EN` / `DE` button in the correction card.
- Subtitle-only fields: `tutor_says_en`, `repeat_prompt_en`, `explanation_en`.
- `repeat_prompt` is displayed for the learner to repeat manually; it is not auto-spoken.

## Verified Checks

- Backend Python compile: `python3 -m compileall -q Code/backend/app Code/scripts`
- Frontend syntax: `node --check Code/frontend/app.js`
- Shell syntax: `bash -n start.sh && bash -n stop.sh`
- JSON data validation: `python3 -m json.tool` on the vocabulary, dictionary, and LLM eval result JSON files.
- Health endpoint: `GET /health` returned ASR, LLM, TTS, and SQLite as healthy.
- Runtime config endpoint: `GET /api/dev/config` returned the fixed final stack only.
- Stats endpoint: `GET /api/stats` returned valid learning stats.
- Correction smoke test: `Kannst du mir verstehen?` returned `Kannst du mich verstehen?` with `explanation` and `explanation_en`.
- TTS smoke test: `GET /api/tts?text=Sehr%20gut&voice=chatterbox-de&lang=de&quality=fast` returned `200 audio/wav`.
- Frontend smoke test: `GET /` returned `200 text/html`.

## Documentation Priorities

- Manual: update setup, startup, final modes, correction-card explanation toggle, and troubleshooting for Ollama/Chatterbox startup.
- Report: align architecture and evaluation sections with the final fixed stack and OpenEuroLLM comparison result.
- Presentation: show the ASR -> OpenEuroLLM -> Chatterbox pipeline and emphasize local-only execution.
- Poster: keep the feature list concise: conversation, correction, vocabulary, local inference, and privacy.
