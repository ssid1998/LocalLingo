"""!
@file db.py
@brief SQLite persistence helpers for LocalLingo learning data.

This module owns schema creation and read/write access for sessions, repeat
attempts, conversation turns, and aggregated learning statistics.
"""

import sqlite3
from datetime import datetime
from pathlib import Path

from backend.app.schemas import (
    ConversationFeedback,
    CorrectionFeedback,
    SessionRecord,
    RepeatAttempt,
    TutorFeedback,
    VocabFeedback,
)


PROJECT_CODE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_CODE_DIR / "data"
DB_PATH = DATA_DIR / "progress.sqlite3"


def init_db() -> None:
    """! @brief Create the LocalLingo SQLite schema if it does not exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                learner_profile_id TEXT NOT NULL DEFAULT 'local-single-user',
                practice_mode TEXT NOT NULL,
                cefr_level TEXT NOT NULL,
                raw_transcript TEXT NOT NULL,
                corrected_sentence TEXT NOT NULL,
                explanation TEXT NOT NULL,
                tutor_response TEXT NOT NULL,
                repeat_prompt TEXT NOT NULL,
                mistake_type TEXT NOT NULL
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS repeat_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                repeat_transcript TEXT NOT NULL,
                feedback_text TEXT NOT NULL,
                is_correct INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_turns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                speaker TEXT NOT NULL,
                text TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            )
            """
        )
        conn.commit()


def _extract_session_fields(feedback: TutorFeedback) -> dict:
    """! @brief Map a per-mode feedback object onto the sessions-table schema.

    Per-mode contracts:
      - CorrectionFeedback: full rich row.
      - ConversationFeedback: only `reply` and `cefr_level` are guaranteed.
        The other columns are stored as empty strings so the schema stays
        stable.
      - VocabFeedback: minimal one-liner. Everything except `cefr_level` is empty.
    """
    if isinstance(feedback, ConversationFeedback):
        return {
            "cefr_level": feedback.cefr_level,
            "raw_transcript": "",
            "corrected_sentence": "",
            "explanation": feedback.light_correction,
            "tutor_response": feedback.reply,
            "repeat_prompt": feedback.follow_up,
            "mistake_type": "conversation",
        }
    if isinstance(feedback, VocabFeedback):
        return {
            "cefr_level": feedback.cefr_level,
            "raw_transcript": "",
            "corrected_sentence": "",
            "explanation": "",
            "tutor_response": feedback.tutor_says,
            "repeat_prompt": "",
            "mistake_type": "vocab_ack",
        }
    # CorrectionFeedback for pronunciation_correction.
    return {
        "cefr_level": feedback.cefr_level,
        "raw_transcript": feedback.you_said,
        "corrected_sentence": feedback.correct_version,
        "explanation": feedback.explanation,
        "tutor_response": feedback.tutor_says,
        "repeat_prompt": feedback.repeat_prompt,
        "mistake_type": feedback.mistake_type,
    }


def save_session(
    feedback: TutorFeedback,
    practice_mode: str,
    raw_transcript: str | None = None,
) -> SessionRecord:
    """! @brief Persist one tutor turn and return the stored session record."""
    init_db()
    created_at = datetime.now().isoformat(timespec="seconds")
    fields = _extract_session_fields(feedback)
    if raw_transcript is not None:
        fields["raw_transcript"] = raw_transcript
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            INSERT INTO sessions (
                created_at, practice_mode, cefr_level, raw_transcript,
                corrected_sentence, explanation, tutor_response, repeat_prompt, mistake_type
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                practice_mode,
                fields["cefr_level"],
                fields["raw_transcript"],
                fields["corrected_sentence"],
                fields["explanation"],
                fields["tutor_response"],
                fields["repeat_prompt"],
                fields["mistake_type"],
            ),
        )
        session_id = int(cursor.lastrowid)
        conn.commit()

    return SessionRecord(
        id=session_id,
        created_at=datetime.fromisoformat(created_at),
        practice_mode=practice_mode,
        cefr_level=fields["cefr_level"],
        raw_transcript=fields["raw_transcript"],
        corrected_sentence=fields["corrected_sentence"],
        explanation=fields["explanation"],
        tutor_response=fields["tutor_response"],
        repeat_prompt=fields["repeat_prompt"],
        mistake_type=fields["mistake_type"],
    )


def save_repeat_attempt(session_id: int, repeat_transcript: str, feedback_text: str, is_correct: bool) -> RepeatAttempt:
    """! @brief Persist one repeat attempt for an existing session."""
    init_db()
    created_at = datetime.now().isoformat(timespec="seconds")
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            INSERT INTO repeat_attempts (
                session_id, created_at, repeat_transcript, feedback_text, is_correct
            ) VALUES (?, ?, ?, ?, ?)
            """,
            (
                session_id,
                created_at,
                repeat_transcript,
                feedback_text,
                1 if is_correct else 0,
            ),
        )
        attempt_id = int(cursor.lastrowid)
        conn.commit()

    return RepeatAttempt(
        id=attempt_id,
        session_id=session_id,
        created_at=datetime.fromisoformat(created_at),
        repeat_transcript=repeat_transcript,
        feedback_text=feedback_text,
        is_correct=is_correct,
    )


def get_session(session_id: int) -> SessionRecord | None:
    """! @brief Load one stored session by its primary key."""
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT * FROM sessions WHERE id = ?", (session_id,)
        ).fetchone()
        if not row:
            return None
        return SessionRecord(
            id=row[0],
            created_at=datetime.fromisoformat(row[1]),
            practice_mode=row[3],
            cefr_level=row[4],
            raw_transcript=row[5],
            corrected_sentence=row[6],
            explanation=row[7],
            tutor_response=row[8],
            repeat_prompt=row[9],
            mistake_type=row[10],
        )


def get_repeat_attempts(session_id: int) -> list[RepeatAttempt]:
    """! @brief Load stored repeat attempts for one session."""
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT * FROM repeat_attempts WHERE session_id = ? ORDER BY created_at DESC",
            (session_id,),
        ).fetchall()
        return [
            RepeatAttempt(
                id=row[0],
                session_id=row[1],
                created_at=datetime.fromisoformat(row[2]),
                repeat_transcript=row[3],
                feedback_text=row[4],
                is_correct=bool(row[5]),
            )
            for row in rows
        ]


def save_conversation_turn(session_id: int, speaker: str, text: str) -> None:
    """! @brief Persist one conversation-mode turn for a session."""
    init_db()
    created_at = datetime.now().isoformat(timespec="seconds")
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO conversation_turns (session_id, created_at, speaker, text)
            VALUES (?, ?, ?, ?)
            """,
            (session_id, created_at, speaker, text),
        )
        conn.commit()


def get_conversation_turns(session_id: int) -> list[dict]:
    """! @brief Load the ordered conversation turns for one session."""
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT * FROM conversation_turns WHERE session_id = ? ORDER BY created_at",
            (session_id,),
        ).fetchall()
        return [
            {
                "id": row[0],
                "session_id": row[1],
                "created_at": row[2],
                "speaker": row[3],
                "text": row[4],
            }
            for row in rows
        ]


def get_learning_history(limit: int = 50) -> list[SessionRecord]:
    """! @brief Return recent sessions in reverse chronological order."""
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT id, created_at, learner_profile_id, practice_mode, cefr_level,
                   raw_transcript, corrected_sentence, explanation, tutor_response,
                   repeat_prompt, mistake_type
            FROM sessions
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [
            SessionRecord(
                id=row[0],
                created_at=datetime.fromisoformat(row[1]),
                practice_mode=row[3],
                cefr_level=row[4],
                raw_transcript=row[5],
                corrected_sentence=row[6],
                explanation=row[7],
                tutor_response=row[8],
                repeat_prompt=row[9],
                mistake_type=row[10],
            )
            for row in rows
        ]


def get_learning_stats() -> dict:
    """! @brief Compute aggregate usage statistics from stored sessions."""
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        total_sessions = conn.execute("SELECT COUNT(*) FROM sessions").fetchone()[0]
        
        mode_counts = {}
        for row in conn.execute(
            "SELECT practice_mode, COUNT(*) FROM sessions GROUP BY practice_mode"
        ).fetchall():
            mode_counts[row[0]] = row[1]
        
        # Compute average CEFR level
        cefr_order = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5}
        cefr_rows = conn.execute(
            "SELECT cefr_level, COUNT(*) FROM sessions GROUP BY cefr_level"
        ).fetchall()
        weighted = sum(cefr_order.get(row[0], 1) * row[1] for row in cefr_rows)
        total = sum(row[1] for row in cefr_rows)
        avg_cefr_numeric = round(weighted / total) if total > 0 else 1
        avg_cefr = {v: k for k, v in cefr_order.items()}.get(avg_cefr_numeric, "A1")
        
        # Last session timestamp
        last = conn.execute(
            "SELECT created_at FROM sessions ORDER BY created_at DESC LIMIT 1"
        ).fetchone()
        
        return {
            "total_sessions": total_sessions,
            "by_mode": mode_counts,
            "average_cefr_level": avg_cefr,
            "last_session_at": last[0] if last else "",
        }
