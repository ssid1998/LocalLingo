"""!
@file main.py
@brief FastAPI entrypoint for the LocalLingo backend.

This module wires together the fixed LocalLingo runtime stack, serves the
frontend, exposes the tutor API routes, and coordinates ASR, LLM, TTS, and
SQLite-backed progress storage.
"""

from pathlib import Path
import json
import os
from datetime import datetime
import signal

from fastapi import FastAPI, Form, UploadFile, File, Query
from fastapi.responses import FileResponse, Response, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.app.db import init_db, save_session, save_repeat_attempt, get_session
from backend.app.schemas import CEFRLevel, PracticeMode, TutorResponse, RepeatResponse, SessionRecord, LearningStats
from backend.app.services import dictionary as dict_service

asr_service = None
asr_available = False
tutor_service = None
tutor_available = False
tts_service = None
tts_available = ""

runtime_config = {
    "asr": "mlx_whisper",
    "llm": "ollama_openeurollm",
    "tts": "chatterbox",
    "ollama_model": "jobautomation/OpenEuroLLM-German",
}


def _init_asr_service(backend: str):
    """! @brief Create the configured ASR service for the fixed runtime."""
    global asr_available
    if backend != "mlx_whisper":
        raise ValueError(f"Unsupported ASR backend in fixed setup: {backend}")
    from backend.app.services.mlx_asr import MLXWhisperASRService
    asr_available = True
    return MLXWhisperASRService(), "mlx_whisper"


def _init_llm_service(backend: str, ollama_model: str):
    """! @brief Create the configured tutor service for the fixed runtime."""
    global tutor_available
    if backend != "ollama_openeurollm":
        raise ValueError(f"Unsupported LLM backend in fixed setup: {backend}")

    from backend.app.services.llm_tutor import LlamaCppTutorService
    svc = LlamaCppTutorService()
    svc.use_ollama = True
    svc.ollama_model = ollama_model or "jobautomation/OpenEuroLLM-German"
    tutor_available = True
    return svc, backend


def _init_tts_service(backend: str):
    """! @brief Create the configured TTS service for the fixed runtime."""
    requested = (backend or "chatterbox").strip().lower()
    if requested != "chatterbox":
        raise ValueError(f"Unsupported TTS backend in fixed setup: {requested}")
    from backend.app.services.chatterbox_tts import ChatterboxTTSService
    print("TTS: Chatterbox multilingual")
    return ChatterboxTTSService(), "chatterbox"


def _apply_runtime_config() -> None:
    """! @brief Instantiate all runtime services from the active config."""
    global asr_service, tutor_service, tts_service, tts_available
    asr_service, runtime_config["asr"] = _init_asr_service(runtime_config["asr"])
    tutor_service, runtime_config["llm"] = _init_llm_service(runtime_config["llm"], runtime_config["ollama_model"])
    tts_service, tts_available = _init_tts_service(runtime_config["tts"])


_apply_runtime_config()


def _log(stage: str, message: str) -> None:
    """! @brief Print a timestamped backend log line."""
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] [{stage}] {message}")


CODE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = CODE_DIR / "frontend"

app = FastAPI(
    title="Local German Voice Tutor",
    description="Local ASR + llama.cpp tutor + local TTS.",
    version="0.2.0",
)


@app.on_event("startup")
def startup() -> None:
    """! @brief Initialize persistent storage when the app starts."""
    init_db()


app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def index() -> FileResponse:
    """! @brief Serve the main frontend HTML file."""
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, bool | str]:
    """! @brief Report the active local runtime stack and health state."""
    return {
        "ok": True,
        "local_only": True,
        "asr": "mlx-whisper-bilingual" if asr_available else "unavailable",
        "llm": runtime_config["ollama_model"] if tutor_available else "unavailable",
        "tts": tts_available,
        "storage": "sqlite",
        "models_path": str(CODE_DIR / "models"),
    }


def _fixed_runtime_config() -> dict[str, str]:
    """! @brief Return the fixed LocalLingo runtime configuration."""
    return {
        "asr": "mlx_whisper",
        "llm": "ollama_openeurollm",
        "tts": "chatterbox",
        "ollama_model": "jobautomation/OpenEuroLLM-German",
    }


@app.get("/api/dev/config")
def dev_config() -> dict:
    """! @brief Return the current developer-facing runtime configuration."""
    return {
        "current": runtime_config,
        "options": {
            "asr": [
                "mlx_whisper",
            ],
            "llm": [
                "ollama_openeurollm",
            ],
            "tts": [
                "chatterbox",
            ],
        },
    }


@app.post("/api/dev/config")
def set_dev_config(
    asr: str = Form(default="mlx_whisper"),
    llm: str = Form(default="ollama_openeurollm"),
    tts: str = Form(default="chatterbox"),
    ollama_model: str = Form(default=""),
) -> dict:
    """! @brief Update the developer-facing runtime configuration."""
    runtime_config["asr"] = asr
    runtime_config["llm"] = llm
    runtime_config["tts"] = tts
    if ollama_model:
        runtime_config["ollama_model"] = ollama_model
    _apply_runtime_config()
    _log("DEV", f"updated config: {runtime_config}")
    return {"ok": True, "current": runtime_config, "tts_runtime": tts_available}


@app.post("/api/dev/restart")
def dev_restart() -> dict:
    """! @brief Terminate the process so the wrapper script can restart it."""
    _log("DEV", "restart requested from UI")
    os.kill(os.getpid(), signal.SIGTERM)
    return {"ok": True}


@app.get("/api/tts")
def text_to_speech(
    text: str = Query(..., description="German text to speak"),
    voice: str = Query("de-Spk0_man", description="Voice name"),
    lang: str = Query("de", description="Language code: de or en"),
    quality: str = Query("fast", description="TTS quality: high or fast"),
) -> Response:
    """! @brief Generate WAV speech output with the active local TTS service."""
    try:
        _log(
            "TTS:IN",
            f"voice={voice} lang={lang} quality={quality} text={text[:220]!r}",
        )
        try:
            result = tts_service.speak(text, voice=voice, lang=lang, quality=quality)
        except TypeError:
            # Backward compatibility for fallback TTS services
            result = tts_service.speak(text, voice=voice)

        # In-memory WAV bytes returned by the active local TTS service.
        if hasattr(result, "audio_bytes"):
            _log(
                "TTS:OUT",
                f"backend={tts_available} out_voice={getattr(result, 'voice', voice)} dur={getattr(result, 'duration_sec', 0.0):.2f}s bytes={len(result.audio_bytes)}",
            )
            return Response(
                content=result.audio_bytes,
                media_type="audio/wav",
                headers={
                    "X-Voice": str(getattr(result, "voice", voice)),
                    "X-Duration": str(getattr(result, "duration_sec", 0.0)),
                },
            )

        # macOS-style result (temporary WAV path)
        if hasattr(result, "audio_path"):
            audio_path = Path(result.audio_path)
            if not audio_path.exists():
                return JSONResponse(
                    status_code=500,
                    content={"error": f"TTS file not found: {audio_path}"},
                )

            audio_bytes = audio_path.read_bytes()
            _log(
                "TTS:OUT",
                f"backend={tts_available} out_voice={getattr(result, 'voice', voice)} dur={getattr(result, 'duration_sec', 0.0):.2f}s bytes={len(audio_bytes)}",
            )
            # Cleanup temp file if service provides cleanup
            if hasattr(tts_service, "cleanup"):
                try:
                    tts_service.cleanup(str(audio_path))
                except Exception:
                    pass

            return Response(
                content=audio_bytes,
                media_type="audio/wav",
                headers={
                    "X-Voice": str(getattr(result, "voice", voice)),
                    "X-Duration": str(getattr(result, "duration_sec", 0.0)),
                },
            )

        return JSONResponse(
            status_code=500,
            content={"error": "Unsupported TTS result type"},
        )
    except Exception as e:
        _log("TTS:ERR", str(e))
        return JSONResponse(status_code=500, content={"error": str(e)})


@app.get("/api/tts/voices")
def list_voices() -> dict[str, str]:
    """! @brief Return the frontend-visible list of TTS voices."""
    return {"chatterbox-de": "Chatterbox German (default local voice)"}


@app.post("/api/translate")
def translate_word(
    word: str = Form(...),
    context: str = Form(default=""),
    cefr_level: CEFRLevel = Form(default="A1"),
) -> dict:
    """! @brief Translate a clicked German subtitle word to English.

    Used by the click-on-word feature in the subtitle. Tries the local
    dictionary first (core dict + vocab JSON), then falls back to a
    short LLM call. Results are cached process-wide.
    """
    word = (word or "").strip()
    if not word:
        return dict_service.explain_no_entry_response()

    local = dict_service.lookup(word)
    if local is not None:
        return {"word": word, **{k: v for k, v in local.items() if k != "surface" or v}, "source": "local"}

    # LLM fallback. The same LLM service is reused; we build a small
    # one-shot prompt asking for a structured translation.
    from backend.app.services.llm_tutor import LlamaCppTutorService
    if not isinstance(tutor_service, LlamaCppTutorService):
        return dict_service.explain_no_entry_response()

    ctx = (context or "").strip()
    prompt = (
        "You are a German-to-English dictionary for a {level} learner.\n"
        "Return ONLY a JSON object describing the German word below.\n\n"
        "Word: {word}\n"
        + (f"Context sentence: \"{ctx}\"\n" if ctx else "")
        + "\nJSON schema:\n"
        "{\"en\": \"<English meaning(s), comma-separated>\","
        " \"pos\": \"noun|verb|adjective|adverb|preposition|conjunction|pronoun|article|interjection|phrase|null\","
        " \"article\": \"<der|die|das or empty>\","
        " \"plural\": \"<plural form or empty>\"}\n\n"
        "If the word is unclear, give the most common meaning. Use the context sentence if provided."
    ).format(level=cefr_level, word=word)

    try:
        if tutor_service.use_ollama:
            raw = tutor_service._generate_with_ollama(prompt)
        else:
            llm = tutor_service._load_model()
            stop_tokens = ["<|im_end|>"]
            if tutor_service._model_family() != "qwen":
                stop_tokens = ["\nUser:", "\nSystem:"]
            output = llm(
                prompt,
                max_tokens=120,
                temperature=0.2,
                top_p=0.9,
                repeat_penalty=1.1,
                stop=stop_tokens,
            )
            raw = output["choices"][0]["text"]

        # Parse leniently: find the outermost JSON object
        import re as _re
        m = _re.search(r"(\{[\s\S]*\})", raw)
        if not m:
            return dict_service.explain_no_entry_response()
        parsed = json.loads(m.group(1))
        entry = {
            "en": str(parsed.get("en") or "").strip() or "(no translation found)",
            "pos": (parsed.get("pos") or "").strip() or None,
            "article": (parsed.get("article") or "").strip() or None,
            "plural": (parsed.get("plural") or "").strip() or None,
        }
        dict_service.cache_set(word, entry)
        return {"word": word, **entry, "source": "llm"}
    except Exception as e:
        _log("TRANSLATE:ERR", f"word={word!r} err={e}")
        return dict_service.explain_no_entry_response()


@app.post("/api/transcribe")
async def transcribe_audio(
    audio: UploadFile = File(...),
    practice_mode: PracticeMode = Form(default="free_conversation"),
) -> dict:
    """! @brief Transcribe uploaded audio with the active ASR service."""
    if not asr_available:
        return {"error": "MLX Whisper not available", "transcript": ""}

    import tempfile
    suffix = Path(audio.filename).suffix or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await audio.read())
        tmp_path = tmp.name

    language_hint = "de" if practice_mode == "pronunciation_correction" else None
    result = asr_service.transcribe_audio(tmp_path, language=language_hint)
    Path(tmp_path).unlink(missing_ok=True)

    _log("ASR:OUT", f"transcript={result.transcript[:220]!r} note={result.note!r}")

    return {
        "transcript": result.transcript,
        "engine": result.engine,
        "note": result.note,
    }


@app.post("/api/tutor", response_model=TutorResponse)
def tutor_turn(
    transcript: str = Form(default=""),
    cefr_level: CEFRLevel = Form(default="A1"),
    practice_mode: PracticeMode = Form(default="pronunciation_correction"),
) -> TutorResponse:
    """! @brief Run one tutor turn and persist the resulting session."""
    _log(
        "TUTOR:IN",
        f"mode={practice_mode} level={cefr_level} transcript={transcript[:220]!r}",
    )
    asr_result = asr_service.transcribe(transcript)
    _log("ASR->LLM", f"normalized_transcript={asr_result.transcript[:220]!r}")
    feedback = tutor_service.generate_feedback(
        transcript=asr_result.transcript,
        cefr_level=cefr_level,
        practice_mode=practice_mode,
    )
    session = save_session(feedback, practice_mode, asr_result.transcript)

    # Per-mode log / side-effect lines
    if feedback.mode == "free_conversation":
        _log(
            "LLM:OUT",
            f"mode=conversation reply={feedback.reply[:200]!r} follow_up={feedback.follow_up[:120]!r} light_correction={feedback.light_correction[:120]!r}",
        )
        from backend.app.db import save_conversation_turn
        save_conversation_turn(session.id, "learner", asr_result.transcript)
        save_conversation_turn(session.id, "tutor", feedback.reply)
    elif feedback.mode == "pronunciation_correction":
        _log(
            "LLM:OUT",
            f"mode=correction mistake_type={feedback.mistake_type} you_said={feedback.you_said[:180]!r} correct={feedback.correct_version[:180]!r}",
        )
        _log(
            "LLM:TTS",
            f"tutor_says={feedback.tutor_says[:260]!r} repeat_prompt={feedback.repeat_prompt[:220]!r}",
        )
    elif feedback.mode == "vocabulary_practice":
        _log(
            "LLM:OUT",
            f"mode=vocab tutor_says={feedback.tutor_says[:260]!r}",
        )
    else:
        _log("LLM:OUT", f"mode={feedback.mode} feedback={str(feedback.model_dump())[:200]!r}")

    return TutorResponse(
        feedback=feedback,
        session=session,
        runtime_note=f"{asr_result.note} | {tutor_service.runtime_note}",
    )


@app.post("/api/repeat", response_model=RepeatResponse)
def repeat_attempt(
    session_id: int = Form(...),
    repeat_transcript: str = Form(default=""),
) -> RepeatResponse:
    """! @brief Evaluate and store one learner repeat attempt."""
    session = get_session(session_id)
    if not session:
        raise ValueError(f"Session {session_id} not found")

    is_correct = repeat_transcript.strip().lower() == session.corrected_sentence.strip().lower()
    
    if is_correct:
        feedback_text = f"Sehr gut! Your repeat is correct: {session.corrected_sentence}"
    else:
        feedback_text = (
            f"Not quite. Expected: {session.corrected_sentence}. "
            f"You said: {repeat_transcript}. Please try again."
        )

    attempt = save_repeat_attempt(session_id, repeat_transcript, feedback_text, is_correct)
    return RepeatResponse(
        attempt=attempt,
        session=session,
        is_correct=is_correct,
        feedback_text=feedback_text,
    )


@app.get("/api/history")
def get_history(limit: int = 50) -> list[SessionRecord]:
    """! @brief Return recent stored tutoring sessions."""
    from backend.app.db import get_learning_history
    return get_learning_history(limit)


@app.get("/api/stats")
def get_stats() -> LearningStats:
    """! @brief Return aggregate learning statistics from SQLite."""
    from backend.app.db import get_learning_stats
    stats = get_learning_stats()
    return LearningStats(**stats)
@app.get("/api/vocabulary/trainer")
def get_vocabulary_trainer_words(cefr_level: str = Query("")) -> list[dict[str, str]]:
    """! @brief Return vocabulary trainer rows for one CEFR level or all levels."""
    vocab_path = CODE_DIR / "data" / "vocab_a1_a2_b1_seed.json"
    if not vocab_path.exists():
        return []
    payload = json.loads(vocab_path.read_text(encoding="utf-8"))
    if cefr_level in payload:
        return payload.get(cefr_level, [])
    words: list[dict[str, str]] = []
    for level, rows in payload.items():
        for row in rows:
            words.append({**row, "level": level})
    return words
