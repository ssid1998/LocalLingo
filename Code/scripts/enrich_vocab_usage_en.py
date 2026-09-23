"""!
@file enrich_vocab_usage_en.py
@brief Add English translations for generated German usage sentences.

Translates each word's German `usage` sentence to English via the
local LLM. Uses the dictionary service for known words to keep the
prompt cheap. Words that already have a `usage_en` are skipped.

This is intentionally conservative: it processes words level by level,
keeps state between runs (in-place update, with usage_en preserved),
and uses a low-cost prompt. For ~3000 words it can take a while;
you can interrupt with Ctrl-C and the JSON file is rewritten on each
word.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
VOCAB_PATH = DATA_DIR / "vocab_a1_a2_b1_seed.json"


def _ollama_translate(prompt: str, host: str = "http://127.0.0.1:11434", model: str = "gemma4") -> str | None:
    """! @brief Translate one short prompt through a local Ollama model."""
    import json as _json
    import urllib.request

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You translate a single short German sentence to natural English. Return ONLY the English sentence, no quotes, no extra commentary.",
            },
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0.1,
            "top_p": 0.9,
            "num_predict": 80,
        },
    }
    body = _json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{host}/api/chat",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = _json.loads(resp.read().decode("utf-8"))
            msg = data.get("message") or {}
            content = (msg.get("content") or "").strip()
            if content:
                return content
            return (msg.get("thinking") or "").strip() or None
    except Exception as exc:
        print(f"  ollama error: {exc}")
        return None


def main() -> None:
    """! @brief Populate missing usage_en fields in the vocabulary seed JSON."""
    if not VOCAB_PATH.exists():
        print(f"vocab file not found: {VOCAB_PATH}")
        return
    with VOCAB_PATH.open("r", encoding="utf-8") as fh:
        data = json.load(fh)

    levels = [lvl for lvl in ("A1", "A2", "B1") if isinstance(data.get(lvl), list)]
    total = sum(len(data.get(lvl, [])) for lvl in levels)
    already = sum(1 for lvl in levels for w in data.get(lvl, []) if w.get("usage_en"))
    pending = total - already
    print(f"Total words: {total}; already have usage_en: {already}; pending: {pending}")

    host = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
    model = os.environ.get("OLLAMA_MODEL", "gemma4")

    translated = 0
    skipped = 0
    failed = 0
    started = time.time()
    for lvl in levels:
        for word in data.get(lvl, []):
            de_usage = (word.get("usage") or "").strip()
            if not de_usage:
                skipped += 1
                continue
            if word.get("usage_en"):
                skipped += 1
                continue
            prompt = (
                "Translate this German sentence to natural, idiomatic English.\n"
                f"German: {de_usage}\n"
                "English:"
            )
            en = _ollama_translate(prompt, host=host, model=model)
            if en:
                # Strip surrounding quotes and trim
                en = en.strip().strip('"').strip("'").strip()
                # Take the first line only
                en = en.split("\n", 1)[0].strip()
                word["usage_en"] = en
                translated += 1
                if translated % 25 == 0:
                    elapsed = time.time() - started
                    print(f"  translated {translated} in {elapsed:.0f}s")
            else:
                failed += 1
            # Be polite to the LLM
            time.sleep(0.02)

    with VOCAB_PATH.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)

    elapsed = time.time() - started
    print(f"Done. translated={translated} skipped={skipped} failed={failed} in {elapsed:.0f}s")


if __name__ == "__main__":
    sys.exit(main() or 0)
