# Final Model Testing Notes

This file is the current testing note for the frozen implementation. Older files such as `MODEL_TESTING_NOTES.md` and `MODEL_COMPARISON.md` are retained as historical notes from earlier experiments.

## Final Stack Tested

- ASR: `mlx_whisper` with `mlx-community/whisper-large-v3-turbo`
- LLM: `ollama_openeurollm` with `jobautomation/OpenEuroLLM-German`
- TTS: `chatterbox` with `chatterbox-de`
- UI: browser frontend served by FastAPI at `http://127.0.0.1:8000`

## Verification Results

The final stabilization pass verified:

- Python backend compilation succeeds.
- Frontend JavaScript syntax succeeds.
- Shell script syntax succeeds for `start.sh` and `stop.sh`.
- Vocabulary, dictionary, and LLM evaluation JSON files parse successfully.
- `/health` returns the active ASR, LLM, TTS, and SQLite storage status.
- `/api/dev/config` exposes only the frozen final runtime options.
- `/api/stats` returns valid learning statistics.
- `/api/tutor` correction mode returns structured OpenEuroLLM output with both `explanation` and `explanation_en`.
- `/api/tts` returns valid `audio/wav` from Chatterbox.
- `/` returns the frontend HTML.

## Correction Smoke Test

Input:

```text
Kannst du mir verstehen?
```

Observed correction:

```text
Kannst du mich verstehen?
```

The response included:

- `mistake_type`: `grammar`
- German explanation in `explanation`
- English explanation in `explanation_en`
- spoken tutor line in `tutor_says`
- manual repeat sentence in `repeat_prompt`

## TTS Behavior

Correction mode speaks only `tutor_says`. The English fields are used for subtitles or UI toggles, not for separate spoken output.

The frontend sends the spoken line as one Chatterbox request with `lang=de`, including short bilingual A1 phrases when present.

## Documentation Status

Use this file together with:

- [`CODE_FREEZE_HANDOFF.md`](CODE_FREEZE_HANDOFF.md)
- [`FINAL_MODEL_STACK.md`](FINAL_MODEL_STACK.md)
- [`LLM_PROMPTS_AND_INPUTS_BY_MODE.md`](LLM_PROMPTS_AND_INPUTS_BY_MODE.md)
- [`LLM_MODEL_COMPARISON.md`](LLM_MODEL_COMPARISON.md)
