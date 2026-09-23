"""!
@file dictionary.py
@brief Local German-to-English lookup service for subtitle word clicks.

Layers:
  1. Process-local in-memory cache (fast for repeated clicks).
  2. Core JSON dict (`Code/data/de_en_core_dict.json`) for common words.
  3. Vocab JSON (`Code/data/vocab_a1_a2_b1_seed.json`) for vocab words.
  4. LLM fallback for misses (cached for next time).
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Optional

DATA_DIR = Path(__file__).resolve().parents[3] / "data"
CORE_DICT_PATH = DATA_DIR / "de_en_core_dict.json"
VOCAB_PATH = DATA_DIR / "vocab_a1_a2_b1_seed.json"

# Module-level singletons loaded once on first import.
_CORE_DICT: dict | None = None
_VOCAB_DICT: dict | None = None
_CACHE: dict[str, dict] = {}
_MAX_CACHE = 4096

# Common German suffixes to strip when looking up an inflected form.
# Order matters: longer/more specific first.
_SUFFIX_FALLBACKS = [
    # noun/adjective endings
    "innen", "esten", "sten", "sten", "eten", "eten",
    "ende", "enden", "ender", "endes", "endem", "end",
    "ische", "ischen", "ischer", "isches", "ischem", "ischem",
    "e", "en", "em", "er", "es", "n", "ne", "nen", "ner", "nes", "nem",
    "s", "se",
    # verb past-participle / -er
    "t", "te", "ten", "test", "tet",
]


def _normalize(word: str) -> str:
    """! @brief Normalize a lookup token for cache and dictionary access."""
    return word.strip().lower()


def _load_core_dict() -> dict:
    """! @brief Load and cache the core local dictionary JSON."""
    global _CORE_DICT
    if _CORE_DICT is not None:
        return _CORE_DICT
    if not CORE_DICT_PATH.exists():
        _CORE_DICT = {}
        return _CORE_DICT
    try:
        with CORE_DICT_PATH.open("r", encoding="utf-8") as fh:
            raw = json.load(fh)
    except Exception:
        _CORE_DICT = {}
        return _CORE_DICT
    _CORE_DICT = {k: v for k, v in raw.items() if not k.startswith("_")}
    return _CORE_DICT


def _load_vocab_dict() -> dict:
    """! @brief Build and cache a flat German-to-English lookup from the vocab JSON.

    The vocab JSON stores German words as keys like "Haus" or
    "sich interessieren". The English field is on each row.
    """
    global _VOCAB_DICT
    if _VOCAB_DICT is not None:
        return _VOCAB_DICT
    if not VOCAB_PATH.exists():
        _VOCAB_DICT = {}
        return _VOCAB_DICT
    try:
        with VOCAB_PATH.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except Exception:
        _VOCAB_DICT = {}
        return _VOCAB_DICT
    out: dict[str, dict] = {}
    for level in ("A1", "A2", "B1"):
        rows = data.get(level, []) if isinstance(data, dict) else []
        if not isinstance(rows, list):
            continue
        for row in rows:
            de = (row.get("de") or "").strip()
            en = (row.get("en") or "").strip()
            if not de or not en:
                continue
            lemma = de.split(" ", 1)[0].strip()
            # Strip leading "sich " reflexive
            entry = {
                "en": en,
                "pos": (row.get("pos") or "").strip() or None,
                "article": (row.get("article") or "").strip() or None,
                "plural": (row.get("plural") or "").strip() or None,
                "level": level,
            }
            # Map both the lemma and the full surface form so that
            # clicking "Freunden" still hits "Freund".
            for key in {lemma, de}:
                key_norm = _normalize(key)
                if key_norm and key_norm not in out:
                    out[key_norm] = entry
    _VOCAB_DICT = out
    return _VOCAB_DICT


def _try_strip_suffix(word: str) -> list[str]:
    """! @brief Return candidate stems by stripping common German suffixes."""
    candidates: list[str] = []
    seen = {word}
    for suf in _SUFFIX_FALLBACKS:
        if word.endswith(suf) and len(word) > len(suf) + 2:
            stem = word[: -len(suf)]
            if stem and stem not in seen:
                seen.add(stem)
                candidates.append(stem)
    return candidates


def _build_form_index(core: dict, vocab: dict) -> dict[str, str]:
    """! @brief Build a surface-form index for entries that declare inflected forms.

    Used so that "spielt" (a surface form of the verb "spielen") does NOT
    accidentally match the noun "Spiel" via the stem-strip fallback. If an
    entry declares "forms": {"spielt": "spielen"}, we resolve it directly.
    """
    index: dict[str, str] = {}
    for src in (core, vocab):
        for lemma, entry in src.items():
            forms = entry.get("forms") if isinstance(entry, dict) else None
            if not forms:
                continue
            for surface in forms.keys():
                index[surface] = lemma
    return index


def lookup(word: str) -> Optional[dict]:
    """! @brief Resolve one German word from local resources only."""
    key = _normalize(word)
    if not key:
        return None
    if key in _CACHE:
        return _CACHE[key]
    core = _load_core_dict()
    vocab = _load_vocab_dict()
    form_index = _build_form_index(core, vocab)

    # 0. Direct surface-form match (verbs etc. that declared `forms`).
    # This is the most accurate path: "spielt" -> "spielen" rather than "Spiel".
    if key in form_index:
        lemma = form_index[key]
        for src in (core, vocab):
            if lemma in src:
                entry = dict(src[lemma])
                entry["surface"] = word
                return _remember(key, entry)

    # 1. Exact / titlecase / as-is match in core or vocab.
    candidates = [key, key.capitalize(), word.strip()]
    seen: set[str] = set()
    for cand in candidates:
        if cand and cand not in seen:
            seen.add(cand)
            if cand in core:
                return _remember(key, dict(core[cand]))
            if cand in vocab:
                return _remember(key, dict(vocab[cand]))

    # 2. Suffix stripping -> stem match. Skip if the lemma we hit is
    # also a noun/verb lemma; prefer the form index above.
    for stem in _try_strip_suffix(key):
        for cand in (stem, stem.capitalize()):
            if cand in seen:
                continue
            seen.add(cand)
            if cand in core:
                entry = dict(core[cand])
                entry["surface"] = word
                return _remember(key, entry)
            if cand in vocab:
                entry = dict(vocab[cand])
                entry["surface"] = word
                return _remember(key, entry)

    # 3. Miss
    return None


def _remember(key: str, entry: dict) -> dict:
    """! @brief Cache and return a resolved dictionary entry."""
    if len(_CACHE) >= _MAX_CACHE:
        # drop arbitrary oldest entry
        _CACHE.pop(next(iter(_CACHE)), None)
    _CACHE[key] = entry
    return entry


def cache_set(word: str, entry: dict) -> None:
    """! @brief Cache an LLM-resolved dictionary entry for future lookups."""
    key = _normalize(word)
    if not key or not entry:
        return
    _remember(key, entry)


def has_local_entry(word: str) -> bool:
    """! @brief Return whether a word resolves from local resources."""
    return lookup(word) is not None


def explain_no_entry_response() -> dict:
    """! @brief Return the standard miss payload for unresolved words."""
    return {
        "en": "(no translation found)",
        "pos": None,
        "article": None,
        "plural": None,
        "source": "none",
    }
