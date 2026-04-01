#!/usr/bin/env python3
"""
LocalLingo - Voice Pipeline Demo
================================
This script demonstrates the complete voice pipeline:
  1. Speech-to-Text (Whisper simulation / real if available)
  2. LLM Response (via Ollama)
  3. Text-to-Speech (Piper simulation / real if available)

Run with: python src/voice_pipeline_demo.py
"""

import subprocess
import time
import json
import sys
from pathlib import Path

# ============================================================
# CONFIGURATION
# ============================================================
OLLAMA_MODEL = "mistral-nemo"  # Change to your preferred model
SYSTEM_PROMPT = """You are a friendly German language tutor. 
You teach German using the Pimsleur method - mixing German and English naturally.
Keep responses concise (2-3 sentences). Always be encouraging.
When the student makes a mistake, gently correct them."""

# ============================================================
# UTILITY FUNCTIONS
# ============================================================


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 50)
    print(f"  {text}")
    print("=" * 50)


def print_step(step_num, text):
    """Print a step indicator."""
    print(f"\n🔹 Step {step_num}: {text}")


def measure_time(func):
    """Decorator to measure function execution time."""

    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        return result, elapsed

    return wrapper


# ============================================================
# PIPELINE COMPONENTS
# ============================================================


@measure_time
def speech_to_text_simulation(audio_input=None):
    """
    Simulate speech-to-text using Whisper.
    In production, this would use faster-whisper or whisper.cpp

    For demo purposes, we simulate with a text prompt.
    """
    # Simulate Whisper processing time (typically 1-3 seconds)
    time.sleep(0.5)  # Simulated processing

    # In real implementation:
    # import whisper
    # model = whisper.load_model("medium")
    # result = model.transcribe(audio_file)
    # return result["text"]

    return audio_input or "Wie sagt man 'hello' auf Deutsch?"


@measure_time
def llm_generate_response(user_input):
    """
    Generate a response using Ollama.
    This is the real LLM call - not simulated.
    """
    try:
        # Build the prompt
        prompt = f"{SYSTEM_PROMPT}\n\nStudent: {user_input}\n\nTutor:"

        # Call Ollama via subprocess
        result = subprocess.run(
            ["ollama", "run", OLLAMA_MODEL, prompt],
            capture_output=True,
            text=True,
            timeout=60,
        )

        if result.returncode == 0:
            return result.stdout.strip()
        else:
            return f"Error: {result.stderr}"

    except subprocess.TimeoutExpired:
        return "Error: LLM response timed out"
    except FileNotFoundError:
        return "Error: Ollama not found. Please install Ollama first."


@measure_time
def text_to_speech_simulation(text):
    """
    Simulate text-to-speech using Piper.
    In production, this would use piper-tts.

    For demo purposes, we simulate with a delay.
    """
    # Simulate TTS processing time (typically 0.5-1 second)
    time.sleep(0.3)  # Simulated processing

    # In real implementation:
    # subprocess.run(["piper", "--model", "de_DE-thorsten-high",
    #                 "--output_file", "output.wav"], input=text)
    # subprocess.run(["afplay", "output.wav"])  # Mac audio playback

    return (
        f"[AUDIO OUTPUT]: {text[:100]}..."
        if len(text) > 100
        else f"[AUDIO OUTPUT]: {text}"
    )


# ============================================================
# MAIN PIPELINE
# ============================================================


def run_voice_pipeline(user_input=None):
    """
    Run the complete voice pipeline and measure latency.
    """
    print_header("LocalLingo Voice Pipeline Demo")
    print(f"Model: {OLLAMA_MODEL}")
    print(f"Mode: {'Interactive' if user_input is None else 'Demo'}")

    total_start = time.time()
    latency_report = {}

    # Step 1: Speech-to-Text
    print_step(1, "Speech-to-Text (Whisper)")
    if user_input:
        text_input = user_input
        stt_time = 0.0
        print(f'   Input: "{text_input}"')
        print(f"   Time: (skipped - direct text input)")
    else:
        text_input, stt_time = speech_to_text_simulation()
        print(f'   Transcribed: "{text_input}"')
        print(f"   Time: {stt_time:.2f}s")
    latency_report["stt"] = stt_time

    # Step 2: LLM Response
    print_step(2, "LLM Response Generation (Ollama)")
    print(f"   Generating response...")
    response, llm_time = llm_generate_response(text_input)
    print(
        f'   Response: "{response[:200]}..."'
        if len(response) > 200
        else f'   Response: "{response}"'
    )
    print(f"   Time: {llm_time:.2f}s")
    latency_report["llm"] = llm_time

    # Step 3: Text-to-Speech
    print_step(3, "Text-to-Speech (Piper)")
    audio_output, tts_time = text_to_speech_simulation(response)
    print(f"   {audio_output}")
    print(f"   Time: {tts_time:.2f}s")
    latency_report["tts"] = tts_time

    # Total Latency
    total_time = time.time() - total_start
    latency_report["total"] = total_time

    print_header("Latency Report")
    print(f"  Speech-to-Text:  {latency_report['stt']:.2f}s")
    print(f"  LLM Generation:  {latency_report['llm']:.2f}s")
    print(f"  Text-to-Speech:  {latency_report['tts']:.2f}s")
    print(f"  ─────────────────────────")
    print(f"  TOTAL LATENCY:   {latency_report['total']:.2f}s")

    # Verdict
    target = 5.0
    if latency_report["total"] < target:
        print(f"\n  ✅ SUCCESS: Under {target}s target!")
    else:
        print(f"\n  ⚠️  OVER TARGET: {latency_report['total']:.2f}s > {target}s")
        print(f"     Bottleneck: LLM Generation ({latency_report['llm']:.2f}s)")

    return latency_report


def interactive_mode():
    """
    Run in interactive mode - user types input.
    """
    print_header("LocalLingo Interactive Mode")
    print("Type your message in English or German.")
    print("Type 'quit' to exit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
            if user_input.lower() in ["quit", "exit", "q"]:
                print("\nAuf Wiedersehen! (Goodbye!)")
                break
            if not user_input:
                continue

            run_voice_pipeline(user_input)

        except KeyboardInterrupt:
            print("\n\nAuf Wiedersehen! (Goodbye!)")
            break


def demo_mode():
    """
    Run demo with pre-defined prompts.
    """
    demo_prompts = [
        "How do I say 'hello' in German?",
        "Ich habe ein Apfel gegessen. Is that correct?",
        "What's the difference between 'der' and 'die'?",
    ]

    print_header("LocalLingo Demo Mode")
    print(f"Running {len(demo_prompts)} demo prompts...\n")

    all_latencies = []

    for i, prompt in enumerate(demo_prompts, 1):
        print(f"\n{'─' * 50}")
        print(f'Demo {i}/{len(demo_prompts)}: "{prompt}"')
        print(f"{'─' * 50}")

        latency = run_voice_pipeline(prompt)
        all_latencies.append(latency["total"])

        if i < len(demo_prompts):
            print("\n[Press Enter for next demo or Ctrl+C to stop]")
            try:
                input()
            except KeyboardInterrupt:
                break

    # Summary
    print_header("Demo Summary")
    print(f"  Prompts tested: {len(all_latencies)}")
    print(f"  Average latency: {sum(all_latencies) / len(all_latencies):.2f}s")
    print(f"  Min latency: {min(all_latencies):.2f}s")
    print(f"  Max latency: {max(all_latencies):.2f}s")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║   🇩🇪  LocalLingo - German Language Tutor  🇩🇪        ║
    ║                                                       ║
    ║   Voice Pipeline Proof of Concept                     ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
    """)

    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_mode()
    else:
        # Quick single test
        print("Running quick latency test...\n")
        run_voice_pipeline("How do I say 'thank you' in German?")

        print("\n" + "─" * 50)
        print("Options:")
        print("  - Run './start.sh' for interactive mode")
        print("  - Run 'python src/voice_pipeline_demo.py --demo' for full demo")
        print("─" * 50)
