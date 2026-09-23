"""!
@file schemas.py
@brief Pydantic request and response schemas for LocalLingo.

This module defines the typed contracts shared between the backend, frontend,
storage layer, and evaluation utilities.
"""

from datetime import datetime
from typing import Literal, Union

from pydantic import BaseModel, Field


CEFRLevel = Literal["A1", "A2", "B1"]
PracticeMode = Literal[
    "free_conversation",
    "vocabulary_practice",
    "pronunciation_correction",
]


class TutorRequest(BaseModel):
    """! @brief Input payload for a tutor turn request."""
    transcript: str = Field(default="", description="Learner transcript or manual fallback text")
    cefr_level: CEFRLevel = "A1"
    practice_mode: PracticeMode = "pronunciation_correction"


# ============================================================
# Per-mode output contracts
# ============================================================
# The frontend switches on `mode` to choose how to render the
# response. Each mode returns a different shape:
#
#   pronunciation_correction  -> CorrectionFeedback (rich correction package)
#   free_conversation          -> ConversationFeedback (light, conversational)
#   vocabulary_practice        -> VocabFeedback (minimal, one-line acknowledgement)
# ============================================================


class CorrectionFeedback(BaseModel):
    """! @brief Rich response contract for correction mode.

    The frontend speaks `tutor_says` only. `repeat_prompt` is shown in
    the correction card for the learner to repeat manually. The `_en`
    fields are English subtitles or UI translations, not separate TTS.
    """

    mode: Literal["pronunciation_correction"] = "pronunciation_correction"
    you_said: str
    correct_version: str
    explanation: str
    explanation_en: str = ""
    tutor_says: str
    tutor_says_en: str = ""
    repeat_prompt: str
    repeat_prompt_en: str = ""
    cefr_level: CEFRLevel
    mistake_type: str


class ConversationFeedback(BaseModel):
    """! @brief Lightweight response contract for conversation mode.

    Only `reply` is required. `follow_up` and `light_correction` are
    optional. The frontend speaks `reply`; it does not auto-repeat.
    The `_en` fields are English translations for the dim subtitle.
    """

    mode: Literal["free_conversation"] = "free_conversation"
    reply: str
    reply_en: str = ""
    follow_up: str = ""
    light_correction: str = ""
    light_correction_en: str = ""
    cefr_level: CEFRLevel


class VocabFeedback(BaseModel):
    """! @brief Minimal response contract for vocabulary mode.

    The frontend does not normally call /api/tutor in vocab mode; this
    shape is only used if a free-form turn is submitted. `tutor_says`
    is a one-line acknowledgement spoken aloud.
    """

    mode: Literal["vocabulary_practice"] = "vocabulary_practice"
    tutor_says: str
    cefr_level: CEFRLevel


TutorFeedback = Union[CorrectionFeedback, ConversationFeedback, VocabFeedback]


class RepeatAttempt(BaseModel):
    """! @brief Stored repeat-attempt record."""
    id: int
    session_id: int
    created_at: datetime
    repeat_transcript: str
    feedback_text: str
    is_correct: bool


class SessionRecord(BaseModel):
    """! @brief Stored tutoring-session record."""
    id: int
    created_at: datetime
    practice_mode: str
    cefr_level: str
    raw_transcript: str
    corrected_sentence: str
    explanation: str
    tutor_response: str
    repeat_prompt: str
    mistake_type: str


class LearningStats(BaseModel):
    """! @brief Aggregate learning-statistics payload."""
    total_sessions: int
    by_mode: dict
    average_cefr_level: str = "A1"
    last_session_at: str = ""


class ConversationTurn(BaseModel):
    """! @brief Stored conversation-turn record."""
    id: int
    session_id: int
    created_at: datetime
    speaker: str
    text: str


class TutorResponse(BaseModel):
    """! @brief API response wrapper for one tutor turn."""
    feedback: TutorFeedback
    session: SessionRecord
    runtime_note: str = ""


class RepeatRequest(BaseModel):
    """! @brief Input payload for a repeat-attempt check."""
    session_id: int
    repeat_transcript: str = ""


class RepeatResponse(BaseModel):
    """! @brief API response wrapper for one repeat-attempt check."""
    attempt: RepeatAttempt
    session: SessionRecord
    is_correct: bool
    feedback_text: str
