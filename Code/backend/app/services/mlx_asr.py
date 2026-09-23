"""!
@file mlx_asr.py
@brief MLX Whisper ASR service for the LocalLingo backend.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from backend.app.services.asr import ASRResult


@dataclass
class MLXWhisperASRService:
    """! @brief Bilingual German/English ASR wrapper built on MLX Whisper.

    Uses a multilingual Whisper model by default so A1 learners can speak
    either German or English. Set ASR_MODEL_PATH to override locally.
    Falls back to manual transcript if audio file is not provided.
    """

    model_path: str = os.getenv("ASR_MODEL_PATH", "mlx-community/whisper-large-v3-turbo")
    _model = None

    def __init__(self, model_path: str | None = None):
        """! @brief Initialize the service with an optional model-path override."""
        if model_path:
            self.model_path = model_path

    def _load_model(self):
        """! @brief Lazy-load and cache the MLX Whisper model instance."""
        if self._model is None:
            import mlx_whisper

            self._model = mlx_whisper.load_model(self.model_path)
        return self._model

    def transcribe_audio(self, audio_path: str | Path, language: str | None = None) -> ASRResult:
        """! @brief Transcribe one audio file with MLX Whisper.

        Args:
            audio_path: Path to the audio file (wav, mp3, etc.)

        Returns:
            ASRResult with transcript, engine name, and note.
        """
        try:
            import mlx_whisper

            kwargs = {
                "path_or_hf_repo": self.model_path,
                "task": "transcribe",
            }
            if language:
                kwargs["language"] = language
            result = mlx_whisper.transcribe(str(audio_path), **kwargs)
            transcript = result.get("text", "").strip()
            language = result.get("language") or "auto"

            return ASRResult(
                transcript=transcript,
                engine="mlx-whisper-bilingual",
                note=f"Transcribed with {self.model_path} (language={language})",
            )
        except Exception as e:
            return ASRResult(
                transcript="",
                engine="mlx-whisper-bilingual",
                note=f"ASR error: {e}",
            )

    def transcribe(self, manual_transcript: str | None = None) -> ASRResult:
        """! @brief Normalize typed text into the ASR result contract.

        Args:
            manual_transcript: Optional manual text for testing.

        Returns:
            ASRResult with manual transcript or placeholder.
        """
        if manual_transcript and manual_transcript.strip():
            return ASRResult(
                transcript=manual_transcript.strip(),
                engine="manual-transcript",
                note="Manual transcript used (ASR not called).",
            )

        return ASRResult(
            transcript="Ich gehe zum Universitat.",
            engine="placeholder-local-asr",
            note="Placeholder transcript. Send audio to /api/transcribe for real ASR.",
        )
