# Final Model Stack

This file records the frozen runtime stack for the documentation, report, presentation, manual, and poster.

## Frozen Stack

| Layer | Runtime ID | Model / Backend | Role |
| --- | --- | --- | --- |
| ASR | `mlx_whisper` | `mlx-community/whisper-large-v3-turbo` | Speech-to-text transcription |
| LLM | `ollama_openeurollm` | `jobautomation/OpenEuroLLM-German` | Conversation, correction, and structured feedback |
| TTS | `chatterbox` | `chatterbox-de` | Spoken tutor output |
| Storage | SQLite | `Code/data/progress.sqlite3` | Session and progress history |

## Why This Stack

- OpenEuroLLM produced the strongest German correction behavior in the project model comparison.
- MLX Whisper gives local ASR on Apple Silicon with acceptable accuracy and speed.
- Chatterbox gives one consistent local voice and avoids mixed browser/native TTS output.
- The final stack keeps normal tutoring local after initial model downloads.

## Correction Mode Output Contract

The LLM returns structured JSON. The frontend uses the fields separately:

- `tutor_says`: spoken by TTS.
- `you_said`: displayed in the correction card.
- `correct_version`: displayed as the corrected sentence.
- `explanation`: displayed as the default explanation.
- `explanation_en`: displayed when the user clicks the `EN` toggle.
- `repeat_prompt`: displayed for the learner to repeat manually.
- `tutor_says_en` and `repeat_prompt_en`: subtitle/UI translation fields only.

## Historical Alternatives

Earlier prototypes and notes mention Gemma, Qwen GGUF, VibeVoice, Kokoro, Piper, and llama.cpp. These are preserved as historical experiments in the documentation, but they are not the frozen demo stack.

See also:

- [`CODE_FREEZE_HANDOFF.md`](CODE_FREEZE_HANDOFF.md)
- [`FINAL_MODEL_TESTING_NOTES.md`](FINAL_MODEL_TESTING_NOTES.md)
- [`LLM_MODEL_COMPARISON.md`](LLM_MODEL_COMPARISON.md)
- [`MODEL_INVENTORY.md`](MODEL_INVENTORY.md)
