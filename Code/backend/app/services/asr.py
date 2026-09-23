"""!
@file asr.py
@brief Shared ASR result types for LocalLingo backend services.
"""

from dataclasses import dataclass


@dataclass
class ASRResult:
    """! @brief Normalized speech-recognition result passed through the backend."""
    transcript: str
    engine: str
    note: str
