# Model Inventory

Complete inventory of all local models available for the German Voice Tutor.

## Location
All models are stored in `Code/models/`

---

## ASR Models

| Model | Directory | Size | Provider | Notes |
|-------|-----------|------|----------|-------|
| faster-whisper-tiny | `asr/faster-whisper-tiny/` | 75 MB | Hugging Face | Fastest, lower accuracy |
| faster-whisper-base | `asr/faster-whisper-base/` | 141 MB | Hugging Face | Good speed/accuracy balance |
| faster-whisper-small | `asr/faster-whisper-small/` | 464 MB | Hugging Face | Better accuracy |
| faster-whisper-medium | `asr/faster-whisper-medium/` | 1.4 GB | Hugging Face | Best accuracy (slower) |
| **mlx-whisper-large-v3-turbo** | `asr/mlx-whisper-large-v3-turbo/` | 1.5 GB | MLX Community | Final demo ASR, optimized for Apple Silicon |
| vibevoice-asr-q4_k | `asr/vibevoice-asr/` | 9.9 GB | VibeVoice | High quality, very large |

**Final backend ID:**
- `mlx_whisper`

---

## LLM Models (via Ollama)

| Model | Size | Provider | Notes |
|-------|------|----------|-------|
| **jobautomation/OpenEuroLLM-German** | varies by Ollama cache | Ollama/Hugging Face | Final default, best correction accuracy in project tests |
| gemma4 | 9.6 GB | Ollama | Tested alternative |
| qwen2.5:7b | 4.7 GB | Ollama | Good multilingual |
| llama3.2:3b | 2.0 GB | Ollama | Fast, lightweight |
| gemma3:4b | 3.3 GB | Ollama | Balanced speed/quality |
| granite4.1:8b | 5.3 GB | Ollama | IBM model |

**Final backend ID:**
- `ollama_openeurollm`

---

## TTS Models (9 models)

| Model | Directory | Size | Provider | Notes |
|-------|-----------|------|----------|-------|
| vibevoice-realtime | `tts/vibevoice-gguf/` | 612 MB | VibeVoice | Tested alternative |
| neutts-nano-german | `tts/neutts-nano-german-q4-gguf/` | 186 MB | Neuphonic | German-specific |
| piper-thorsten | `tts/piper/` | - | Piper | German male voice |
| piper-mls | `tts/piper/` | - | Piper | MLS German |
| piper-eva_k | `tts/piper/` | - | Piper | Eva female voice |
| piper-emotional | `tts/piper/` | - | Piper | Emotional Thorsten |
| **mlx-pocket-tts** | `tts/mlx-pocket-tts/` | 230 MB | MLX Community | Ultra-light, Apple optimized |
| **mlx-moss-tts-nano** | `tts/mlx-moss-tts-nano/` | 280 MB | MLX Community | Nano size, Apple optimized |
| **mlx-irodori-tts** | `tts/mlx-irodori-tts-500m/` | 1.0 GB | MLX Community | Medium quality, Apple optimized |
| **chatterbox-fp16** | `tts/chatterbox/` | 2.4 GB | MLX Community | Final demo TTS, expressive multilingual voice |
| **higgs-audio-v2** | `tts/higgs-audio/` | 5.8 GB | MLX Community | 3B param voice cloning TTS |

**Final backend ID:**
- `chatterbox`

---

## Total Storage

- ASR models: ~15.8 GB
- TTS models: ~10.7 GB
- LLM models: ~25 GB (via Ollama, stored in Ollama's cache)

**Total (local files):** ~26.5 GB in `Code/models/`

---

## Switching Models

Earlier prototypes supported runtime model switching via:
1. Open the Pipeline UI
2. Click on ASR, LLM, or TTS labels
3. Select from the dropdown
4. Click Apply

The final demo configuration is intentionally fixed to `mlx_whisper` + `ollama_openeurollm` + `chatterbox` for reproducible documentation and presentation runs.

---

## Known Issues

| Model | Issue | Workaround |
|-------|-------|------------|
| Higgs Audio v2 | Temperature 0.3 produces near-silent output | Fixed: using temperature=0.7 |
| Higgs Audio v2 | Random voice per text (smart-voice mode) | Fixed: using voice cloning with cached reference audio |
| MLX Irodori TTS | Architecture mismatch (52 extra params) | Falls back to MOSS TTS |
| Neuphonic TTS | Requires reference audio for voice cloning | Not functional without user sample |
| VibeVoice ASR | 9.9GB download timed out (partial) | Using Parakeet or Whisper instead |

## Recommendations

**Final ASR:** `mlx_whisper` using `mlx-community/whisper-large-v3-turbo`
**Final LLM:** `ollama_openeurollm` using `jobautomation/OpenEuroLLM-German`
**Final TTS:** `chatterbox`
**Reason:** this stack gives the best German correction behavior while keeping all inference local and reproducible for the final deliverables.
