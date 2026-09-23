"""!
@file chatterbox_tts.py
@brief Local Chatterbox TTS wrapper for the LocalLingo backend.
"""

from __future__ import annotations

import io
import re
import queue
import threading
import wave
from dataclasses import dataclass
from pathlib import Path

import mlx.core as mx
import numpy as np


@dataclass
class ChatterboxTTSResult:
    """! @brief In-memory WAV result returned by the TTS service."""
    audio_bytes: bytes
    voice: str = "chatterbox"
    duration_sec: float = 0.0


class ChatterboxTTSService:
    """! @brief German-oriented TTS wrapper built on the MLX Chatterbox model."""

    # Fixed seed keeps the sampled speech tokens stable between calls.
    SEED = 42
    # Chatterbox README recommendation for more deliberate pacing:
    # lower cfg_weight (~0.3) + higher exaggeration (~0.7).
    CFG_WEIGHT = 0.3
    EXAGGERATION = 0.7
    TEMPERATURE = 0.7
    # Cap generation so very long inputs don't spend tokens on silence/
    # padding. 600 audio tokens is plenty for ~100 words of German speech.
    MAX_NEW_TOKENS = 600
    VERBOSE = False
    REF_TEXT = "Guten Tag. Ich bin dein Deutschlehrer. Wir sprechen langsam, freundlich und deutlich."

    # MLX streams/devices are not thread-safe; serialize all generate calls
    # through a single dedicated worker thread so every call runs on the same
    # thread that owns the MLX stream.

    def __init__(self):
        """! @brief Initialize model paths, caching, and the worker thread."""
        repo_root = Path(__file__).resolve().parents[4]
        self.model_path = str(repo_root / "Code/models/tts/chatterbox")
        self.voice_name = "chatterbox-de"
        self._model = None
        self._voice_conds = None
        self._ref_audio_path = str(repo_root / "Code/models/tts/chatterbox/refs/stewie_ref.wav")
        self._queue = queue.Queue()
        self._worker = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker.start()

    def _load_model(self):
        """! @brief Lazy-load and cache the Chatterbox model."""
        if self._model is None:
            from mlx_audio.tts.utils import load_model
            self._model = load_model(self.model_path)
        return self._model

    def _write_wav(self, path: Path, audio: np.ndarray) -> None:
        """! @brief Write mono 24 kHz audio to an int16 WAV file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        audio = np.clip(audio, -1.0, 1.0)
        audio_int16 = (audio * 32767).astype(np.int16)
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(audio_int16.tobytes())

    def _ensure_voice_conditionals(self):
        """! @brief Create and cache the reference-voice conditionals.

        The README recommends reference clips for stable voices. The bundled
        conds.safetensors gives Chatterbox a default speaker, but generating a
        short reference once and reusing its conditionals makes voice identity
        more stable across different tutor replies.
        """
        if self._voice_conds is not None:
            return self._voice_conds

        model = self._load_model()
        ref_path = Path(self._ref_audio_path)

        if not ref_path.exists():
            mx.random.seed(self.SEED)
            ref_results = list(model.generate(
                text=self.REF_TEXT,
                lang_code="de",
                cfg_weight=self.CFG_WEIGHT,
                exaggeration=self.EXAGGERATION,
                temperature=self.TEMPERATURE,
                max_new_tokens=self.MAX_NEW_TOKENS,
                verbose=self.VERBOSE,
            ))
            ref_audio = np.concatenate([np.array(r.audio) for r in ref_results])
            self._write_wav(ref_path, ref_audio)

        self._voice_conds = model.prepare_conditionals(
            str(ref_path),
            24000,
            exaggeration=self.EXAGGERATION,
        )
        return self._voice_conds

    def _split_for_tts(self, text: str) -> list[str]:
        """! @brief Split long text into chunks that are safer for TTS generation.

        Chatterbox can handle surprisingly long German utterances in one
        pass (good prosody and no drift up to ~100 words). Because every
        generate() call has setup overhead, we keep chunks as large
        as possible while staying safely under the model's comfort zone.

        Current limits:
          - keep as one chunk if <= 100 words and <= 500 chars
          - otherwise split on sentence boundaries
          - merge adjacent short sentences into one chunk up to the limits
          - if a sentence is still too long, split on commas into ~250 char pieces
        """
        text = text.strip()
        if not text:
            return []

        # Chatterbox can hang or produce garbled, over-long audio when the
        # text contains single/curly quotes (e.g. Wir sagen: 'Ich verstehe...')
        # or a colon directly followed by direct speech. German direct speech
        # normally uses „...“ or »...«, so stripping plain quotes and turning
        # the colon into a sentence break keeps the audio natural and avoids
        # the model bug.
        text = re.sub(r"['\"'`´‘’“”]", "", text)
        text = re.sub(r"\s*:\s*", ". ", text)

        MAX_WORDS = 100
        MAX_CHARS = 500
        COMMA_CHARS = 250

        words = len(text.split())
        if words <= MAX_WORDS and len(text) <= MAX_CHARS:
            return [text]

        # Split on sentence-ending punctuation, keeping the punctuation.
        parts = re.split(r"(?<=[.!?])\s+", text)
        parts = [p.strip() for p in parts if p.strip()]

        # Merge adjacent short sentences into larger chunks when possible.
        chunks = []
        current = ""
        current_words = 0
        for part in parts:
            part_words = len(part.split())
            if (
                current
                and (current_words + part_words <= MAX_WORDS)
                and (len(current) + 1 + len(part) <= MAX_CHARS)
            ):
                current += " " + part
                current_words += part_words
            else:
                if current:
                    chunks.append(current)
                current = part
                current_words = part_words
        if current:
            chunks.append(current)

        # If any chunk is still too long, split on commas.
        final = []
        for chunk in chunks:
            if len(chunk) <= MAX_CHARS and len(chunk.split()) <= MAX_WORDS:
                final.append(chunk)
                continue
            subparts = re.split(r"(?<=,)\s+", chunk)
            sub = ""
            sub_words = 0
            for sp in subparts:
                sp = sp.strip()
                if not sp:
                    continue
                sp_words = len(sp.split())
                if (
                    sub
                    and (sub_words + sp_words <= MAX_WORDS)
                    and (len(sub) + 1 + len(sp) <= COMMA_CHARS)
                ):
                    sub += " " + sp
                    sub_words += sp_words
                else:
                    if sub:
                        final.append(sub)
                    sub = sp
                    sub_words = sp_words
            if sub:
                final.append(sub)

        return final if final else [text]

    def _generate_audio(self, model, text: str, voice_conds, voice_id: str, speed: float, lang: str) -> np.ndarray:
        """! @brief Generate audio for one text chunk and return it as a NumPy array."""
        results = list(model.generate(
            text=text,
            conds=voice_conds,
            voice=voice_id,
            speed=speed,
            lang_code=lang,
            cfg_weight=self.CFG_WEIGHT,
            exaggeration=self.EXAGGERATION,
            temperature=self.TEMPERATURE,
            max_new_tokens=self.MAX_NEW_TOKENS,
            verbose=self.VERBOSE,
        ))
        if not results:
            return np.array([], dtype=np.float32)
        chunks = [np.array(result.audio) for result in results]
        return np.concatenate(chunks) if len(chunks) > 1 else chunks[0]

    def _worker_loop(self):
        """! @brief Serialize MLX generation calls on one dedicated worker thread."""
        while True:
            item = self._queue.get()
            if item is None:
                break
            text, voice, lang, speed, quality, result_queue = item
            try:
                result = self._speak_locked(text, voice, lang, speed, quality)
                result_queue.put(("ok", result))
            except Exception as e:
                result_queue.put(("err", e))

    def speak(
        self,
        text: str,
        voice: str | None = None,
        lang: str | None = None,
        speed: float | None = None,
        quality: str | None = None,
    ) -> ChatterboxTTSResult:
        """! @brief Queue one TTS request and return the generated WAV result."""
        result_queue = queue.Queue(maxsize=1)
        self._queue.put((text, voice, lang, speed, quality, result_queue))
        status, value = result_queue.get()
        if status == "err":
            raise value
        return value

    def _speak_locked(
        self,
        text: str,
        voice: str | None = None,
        lang: str | None = None,
        speed: float | None = None,
        quality: str | None = None,
    ) -> ChatterboxTTSResult:
        """! @brief Generate speech synchronously on the worker-owned MLX thread."""
        model = self._load_model()

        # Chatterbox generation samples speech tokens. Resetting MLX's random
        # generator before each call makes the same text + same conditioning
        # reproducible and helps avoid random voice/prosody drift.
        mx.random.seed(self.SEED)
        voice_conds = self._ensure_voice_conditionals()
        mx.random.seed(self.SEED)

        # Chatterbox voice options for German
        voice_id = voice or "german_male"
        target_speed = speed or (1.3 if quality == "fast" else 1.0)
        target_lang = "en" if (lang or "").lower().startswith("en") else (lang or "de")

        chunks = self._split_for_tts(text)
        audio_arrays = []
        for chunk in chunks:
            audio_arrays.append(
                self._generate_audio(
                    model, chunk, voice_conds, voice_id, target_speed, target_lang
                )
            )

        # Concatenate with a short silence between chunks.
        silence_samples = int(0.22 * 24000)
        silence = np.zeros(silence_samples, dtype=np.float32)
        combined = []
        for i, audio in enumerate(audio_arrays):
            if i > 0:
                combined.append(silence)
            combined.append(audio)
        audio_np = np.concatenate(combined) if len(combined) > 1 else combined[0]

        # Convert to int16 safely.
        audio_np = np.clip(audio_np, -1.0, 1.0)
        audio_int16 = (audio_np * 32767).astype(np.int16)

        wav_io = io.BytesIO()
        with wave.open(wav_io, 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes(audio_int16.tobytes())

        audio_bytes = wav_io.getvalue()
        duration_sec = len(audio_np) / 24000

        return ChatterboxTTSResult(
            audio_bytes=audio_bytes,
            voice=f"{self.voice_name}-seed{self.SEED}-cfg{self.CFG_WEIGHT}-ex{self.EXAGGERATION}",
            duration_sec=duration_sec,
        )
