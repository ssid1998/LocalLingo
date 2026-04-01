#!/usr/bin/env python3
"""
LocalLingo - Audio Transcription Script
=======================================
Transcribes audio files using Whisper for German language content.

This script processes audio files (MP3, WAV, M4A) and outputs
transcriptions in JSON format with timestamps.

Usage:
    python scripts/transcribe.py <audio_file>
    python scripts/transcribe.py --dir <directory>
    python scripts/transcribe.py --demo

Output Format:
    {
        "file": "lesson_01.mp3",
        "duration": 1234.5,
        "language": "de",
        "segments": [
            {
                "start": 0.0,
                "end": 2.5,
                "text": "Guten Tag!",
                "language": "de"
            },
            ...
        ]
    }
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# ============================================================
# CONFIGURATION
# ============================================================

# Whisper model to use (options: tiny, base, small, medium, large)
WHISPER_MODEL = "medium"

# Output directory for transcripts
OUTPUT_DIR = Path(__file__).parent.parent / "data" / "transcripts"

# Supported audio formats
SUPPORTED_FORMATS = [".mp3", ".wav", ".m4a", ".flac", ".ogg", ".webm"]

# ============================================================
# TRANSCRIPTION ENGINE
# ============================================================


class TranscriptionEngine:
    """Handles audio transcription using Whisper."""

    def __init__(self, model_name=WHISPER_MODEL):
        self.model_name = model_name
        self.model = None
        self._whisper_available = None

    def _check_whisper(self):
        """Check if Whisper is available."""
        if self._whisper_available is not None:
            return self._whisper_available

        try:
            import whisper

            self._whisper_available = True
            return True
        except ImportError:
            self._whisper_available = False
            return False

    def _load_model(self):
        """Load the Whisper model (lazy loading)."""
        if self.model is not None:
            return self.model

        if not self._check_whisper():
            raise ImportError(
                "Whisper not installed. Install with:\n"
                "  pip install openai-whisper\n"
                "Or use faster-whisper:\n"
                "  pip install faster-whisper"
            )

        import whisper

        print(f"📥 Loading Whisper model '{self.model_name}'...")
        self.model = whisper.load_model(self.model_name)
        print(f"✅ Model loaded")
        return self.model

    def transcribe(self, audio_path, language=None):
        """
        Transcribe an audio file.

        Args:
            audio_path: Path to the audio file
            language: Language code (e.g., 'de', 'en') or None for auto-detect

        Returns:
            dict: Transcription result with segments and metadata
        """
        audio_path = Path(audio_path)

        if not audio_path.exists():
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        if audio_path.suffix.lower() not in SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported audio format: {audio_path.suffix}\n"
                f"Supported formats: {SUPPORTED_FORMATS}"
            )

        model = self._load_model()

        print(f"🎵 Transcribing: {audio_path.name}")

        # Transcribe with Whisper
        options = {
            "verbose": False,
            "word_timestamps": True,
        }
        if language:
            options["language"] = language

        result = model.transcribe(str(audio_path), **options)

        # Format output
        output = {
            "file": audio_path.name,
            "path": str(audio_path.absolute()),
            "transcribed_at": datetime.now().isoformat(),
            "model": self.model_name,
            "language_detected": result.get("language", "unknown"),
            "duration": result.get("duration", 0),
            "text": result.get("text", "").strip(),
            "segments": [],
        }

        # Process segments
        for segment in result.get("segments", []):
            output["segments"].append(
                {
                    "id": segment.get("id"),
                    "start": round(segment.get("start", 0), 2),
                    "end": round(segment.get("end", 0), 2),
                    "text": segment.get("text", "").strip(),
                }
            )

        return output

    def transcribe_demo(self):
        """
        Run a demo transcription without actual audio.
        Useful for testing the script structure.
        """
        print("🎭 Running demo mode (no actual transcription)")

        # Simulated output
        demo_output = {
            "file": "demo_lesson.mp3",
            "path": "/path/to/demo_lesson.mp3",
            "transcribed_at": datetime.now().isoformat(),
            "model": self.model_name,
            "language_detected": "de",
            "duration": 125.5,
            "text": "Guten Tag! Wie geht es Ihnen? Mir geht es gut, danke. Ich lerne Deutsch.",
            "segments": [
                {"id": 0, "start": 0.0, "end": 1.5, "text": "Guten Tag!"},
                {"id": 1, "start": 2.0, "end": 4.0, "text": "Wie geht es Ihnen?"},
                {"id": 2, "start": 5.0, "end": 7.5, "text": "Mir geht es gut, danke."},
                {"id": 3, "start": 8.0, "end": 10.5, "text": "Ich lerne Deutsch."},
            ],
        }

        return demo_output


# ============================================================
# FILE UTILITIES
# ============================================================


def save_transcript(transcript, output_path=None):
    """Save transcript to JSON file."""
    if output_path is None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        filename = Path(transcript["file"]).stem + "_transcript.json"
        output_path = OUTPUT_DIR / filename

    output_path = Path(output_path)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(transcript, f, ensure_ascii=False, indent=2)

    print(f"💾 Saved transcript to: {output_path}")
    return output_path


def process_directory(directory, engine, language=None):
    """Process all audio files in a directory."""
    directory = Path(directory)

    if not directory.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    audio_files = []
    for fmt in SUPPORTED_FORMATS:
        audio_files.extend(directory.glob(f"*{fmt}"))

    if not audio_files:
        print(f"⚠️ No audio files found in {directory}")
        return []

    print(f"📁 Found {len(audio_files)} audio files")

    results = []
    for i, audio_file in enumerate(audio_files, 1):
        print(f"\n[{i}/{len(audio_files)}] Processing {audio_file.name}")
        try:
            transcript = engine.transcribe(audio_file, language)
            save_transcript(transcript)
            results.append(transcript)
        except Exception as e:
            print(f"❌ Error processing {audio_file.name}: {e}")

    return results


# ============================================================
# MAIN
# ============================================================


def main():
    parser = argparse.ArgumentParser(
        description="Transcribe audio files using Whisper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s lesson_01.mp3
  %(prog)s --dir data/raw/audio
  %(prog)s --demo
  %(prog)s lesson_01.mp3 --language de
        """,
    )

    parser.add_argument(
        "audio_file", nargs="?", help="Path to audio file to transcribe"
    )
    parser.add_argument(
        "--dir", "-d", help="Directory containing audio files to transcribe"
    )
    parser.add_argument(
        "--demo", action="store_true", help="Run demo mode (no actual transcription)"
    )
    parser.add_argument(
        "--model",
        "-m",
        default=WHISPER_MODEL,
        choices=["tiny", "base", "small", "medium", "large"],
        help=f"Whisper model size (default: {WHISPER_MODEL})",
    )
    parser.add_argument(
        "--language",
        "-l",
        help="Language code (e.g., 'de' for German, 'en' for English)",
    )
    parser.add_argument(
        "--output", "-o", help="Output file path (default: data/transcripts/)"
    )

    args = parser.parse_args()

    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║   LocalLingo - Audio Transcription                    ║
    ╚═══════════════════════════════════════════════════════╝
    """)

    engine = TranscriptionEngine(args.model)

    # Demo mode
    if args.demo:
        transcript = engine.transcribe_demo()
        save_transcript(transcript)
        print("\n📋 Demo transcript:")
        print(json.dumps(transcript, ensure_ascii=False, indent=2))
        return

    # Directory mode
    if args.dir:
        process_directory(args.dir, engine, args.language)
        return

    # Single file mode
    if args.audio_file:
        transcript = engine.transcribe(args.audio_file, args.language)
        output_path = args.output if args.output else None
        save_transcript(transcript, output_path)

        print("\n📋 Transcript preview:")
        print(f"   Language: {transcript['language_detected']}")
        print(f"   Duration: {transcript['duration']:.1f}s")
        print(f"   Segments: {len(transcript['segments'])}")
        print(f"\n   Full text:\n   {transcript['text'][:500]}...")
        return

    # No input provided
    parser.print_help()
    print("\n⚠️  Please provide an audio file, directory, or use --demo")


if __name__ == "__main__":
    main()
