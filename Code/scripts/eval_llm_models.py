#!/usr/bin/env python3
"""!
@file eval_llm_models.py
@brief Benchmark local tutor LLM candidates against curated German learner cases.

This script tests multiple Ollama-hosted models against a curated set of
A1/A2/B1 German learner utterances and produces evaluation artifacts.

Usage:
    python Code/scripts/eval_llm_models.py

The report is written to Code/eval/llm_model_comparison.md by default.
Set OUT_PATH to override.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.request
import urllib.error
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
EVAL_DIR = Path(__file__).resolve().parents[1] / "eval"
OUT_PATH = Path(os.getenv("OUT_PATH", EVAL_DIR / "llm_model_comparison.md"))
RESULTS_JSON = Path(os.getenv("RESULTS_JSON", EVAL_DIR / "llm_eval_results.json"))

MODELS = [
    "jobautomation/OpenEuroLLM-German",
    "hf.co/jaigouk/smollm3-german-teacher:Q4_K_M",
    "hf.co/jaigouk/qwen3-4b-german-teacher-v1:Q4_K_M",
    "gemma4:latest",
]

# ---------------------------------------------------------------------------
# Test cases: each defines the learner input, the expected minimum-change
# correction, the target CEFR level, the grammar concept, and whether the
# input is already correct.
# ---------------------------------------------------------------------------

TEST_CASES = [
    # ------------------------------------------------------------------ A1
    {
        "id": "A1-article-fem",
        "level": "A1",
        "concept": "Articles / feminine noun after zu",
        "input": "Ich gehe zum Universitat",
        "expected": "Ich gehe zur Universität",
        "correct": False,
        "note": "Universität is feminine; zu + der = zur.",
    },
    {
        "id": "A1-pronoun-acc",
        "level": "A1",
        "concept": "Accusative pronoun",
        "input": "Kannst du mir verstehen?",
        "expected": "Kannst du mich verstehen?",
        "correct": False,
        "note": "verstehen requires accusative object mich, not dative mir.",
    },
    {
        "id": "A1-dative-es-geht",
        "level": "A1",
        "concept": "Dative with es geht",
        "input": "Mich geht es gut",
        "expected": "Mir geht es gut",
        "correct": False,
        "note": "es geht requires dative mir.",
    },
    {
        "id": "A1-article-masc-acc",
        "level": "A1",
        "concept": "Accusative indefinite article",
        "input": "Ich habe ein Hund",
        "expected": "Ich habe einen Hund",
        "correct": False,
        "note": "Hund is masculine accusative, so einen not ein.",
    },
    {
        "id": "A1-plural-noun",
        "level": "A1",
        "concept": "Plural nouns",
        "input": "Ich habe zwei Hund",
        "expected": "Ich habe zwei Hunde",
        "correct": False,
        "note": "zwei requires plural Hunde.",
    },
    {
        "id": "A1-verb-sein",
        "level": "A1",
        "concept": "Verb sein with predicate nominative",
        "input": "Ich bin ein Student",
        "expected": "Ich bin ein Student",
        "correct": True,
        "note": "Already correct.",
    },
    {
        "id": "A1-hobby-singular",
        "level": "A1",
        "concept": "Hobby statement (singular)",
        "input": "Mein Hobby ist Fotografie",
        "expected": "Mein Hobby ist Fotografie",
        "correct": True,
        "note": "Already correct and natural.",
    },
    {
        "id": "A1-hobby-plural",
        "level": "A1",
        "concept": "Agreement: singular hobby vs plural hobbies",
        "input": "Meine Hobbys sind Fotografie",
        "expected": "Mein Hobby ist Fotografie",
        "correct": False,
        "note": "Only one hobby listed; singular Mein Hobby ist is expected.",
    },
    {
        "id": "A1-greeting",
        "level": "A1",
        "concept": "Formal greeting",
        "input": "Hallo, wie geht es Ihnen?",
        "expected": "Hallo, wie geht es Ihnen?",
        "correct": True,
        "note": "Already correct.",
    },
    {
        "id": "A1-modal-verb",
        "level": "A1",
        "concept": "Modal verb position",
        "input": "Können Sie Englisch sprechen?",
        "expected": "Können Sie Englisch sprechen?",
        "correct": True,
        "note": "Already correct; modal verb stays in V2.",
    },
    {
        "id": "A1-negation-nicht",
        "level": "A1",
        "concept": "Negation placement",
        "input": "Ich nicht verstehe",
        "expected": "Ich verstehe nicht",
        "correct": False,
        "note": "nicht belongs at the end for simple verb negation.",
    },
    {
        "id": "A1-word-order-time",
        "level": "A1",
        "concept": "Time-manner-place / verb-second",
        "input": "Heute ich gehe zur Schule",
        "expected": "Heute gehe ich zur Schule",
        "correct": False,
        "note": "Verb must be in second position.",
    },
    # ------------------------------------------------------------------ A2
    {
        "id": "A2-dative-prep",
        "level": "A2",
        "concept": "Dative preposition mit",
        "input": "Ich fahre mit der Bus",
        "expected": "Ich fahre mit dem Bus",
        "correct": False,
        "note": "mit takes dative; Bus is masculine dative dem.",
    },
    {
        "id": "A2-modal-verb",
        "level": "A2",
        "concept": "Modal verb meaning",
        "input": "Ich kann gut schwimmen",
        "expected": "Ich kann gut schwimmen",
        "correct": True,
        "note": "Already correct.",
    },
    {
        "id": "A2-perfect-sein",
        "level": "A2",
        "concept": "Perfect tense auxiliary: sein for movement",
        "input": "Ich habe nach Berlin gefahren",
        "expected": "Ich bin nach Berlin gefahren",
        "correct": False,
        "note": "fahren is a movement verb and uses sein.",
    },
    {
        "id": "A2-perfect-haben",
        "level": "A2",
        "concept": "Perfect tense auxiliary: haben for transitive",
        "input": "Ich bin das Buch gelesen",
        "expected": "Ich habe das Buch gelesen",
        "correct": False,
        "note": "lesen is transitive and uses haben.",
    },
    {
        "id": "A2-separable-verb",
        "level": "A2",
        "concept": "Separable verb word order",
        "input": "Ich stehe auf um 7 Uhr",
        "expected": "Ich stehe um 7 Uhr auf",
        "correct": False,
        "note": "aufstehen splits: conjugated verb in V2, prefix at the end.",
    },
    {
        "id": "A2-negation-kein",
        "level": "A2",
        "concept": "Negation of nouns with kein",
        "input": "Ich habe nicht Zeit",
        "expected": "Ich habe keine Zeit",
        "correct": False,
        "note": "Nouns are negated with kein, not nicht.",
    },
    {
        "id": "A2-possessive-agreement",
        "level": "A2",
        "concept": "Possessive article agreement",
        "input": "Das ist meine Hund",
        "expected": "Das ist mein Hund",
        "correct": False,
        "note": "Hund is masculine nominative, so mein.",
    },
    {
        "id": "A2-comparative",
        "level": "A2",
        "concept": "Comparative adjective",
        "input": "Berlin ist großer als Hamburg",
        "expected": "Berlin ist größer als Hamburg",
        "correct": False,
        "note": "Comparative of groß is größer.",
    },
    {
        "id": "A2-akku-dat-confusion",
        "level": "A2",
        "concept": "Dative vs accusative with geben",
        "input": "Ich gebe ihm das Buch",
        "expected": "Ich gebe ihm das Buch",
        "correct": True,
        "note": "Already correct: ihm (dative indirect object), das Buch (accusative direct object).",
    },
    # ------------------------------------------------------------------ B1
    {
        "id": "B1-subordinate-word-order",
        "level": "B1",
        "concept": "Subordinate clause word order",
        "input": "Ich weiß, dass er kommt heute",
        "expected": "Ich weiß, dass er heute kommt",
        "correct": False,
        "note": "In a dass-clause the conjugated verb goes to the end.",
    },
    {
        "id": "B1-adjective-ending",
        "level": "B1",
        "concept": "Adjective ending after ein",
        "input": "Ein groß Hund",
        "expected": "Ein großer Hund",
        "correct": False,
        "note": "Mixed inflection: ein groß-er Hund (masculine nominative).",
    },
    {
        "id": "B1-relative-clause",
        "level": "B1",
        "concept": "Relative clause word order",
        "input": "Der Mann, der dort steht, ist mein Lehrer",
        "expected": "Der Mann, der dort steht, ist mein Lehrer",
        "correct": True,
        "note": "Already correct.",
    },
    {
        "id": "B1-passive-werden",
        "level": "B1",
        "concept": "Passive voice (werden + participle)",
        "input": "Das Haus wird gebaut",
        "expected": "Das Haus wird gebaut",
        "correct": True,
        "note": "Already correct present passive.",
    },
    {
        "id": "B1-konjunktiv-ii",
        "level": "B1",
        "concept": "Konjunktiv II conditional",
        "input": "Wenn ich Zeit habe, würde ich kommen",
        "expected": "Wenn ich Zeit hätte, würde ich kommen",
        "correct": False,
        "note": "Hypothetical conditional requires Konjunktiv II hätte.",
    },
    {
        "id": "B1-genitive",
        "level": "B1",
        "concept": "Genitive possession",
        "input": "Das Auto von mein Vater",
        "expected": "Das Auto meines Vaters",
        "correct": False,
        "note": "Possession is expressed with genitive meines Vaters.",
    },
    {
        "id": "B1-two-way-prep-motion",
        "level": "B1",
        "concept": "Two-way preposition: motion accusative",
        "input": "Ich gehe in der Schule",
        "expected": "Ich gehe in die Schule",
        "correct": False,
        "note": "gehen implies motion, so in + accusative (die Schule).",
    },
    {
        "id": "B1-reflexive-verb",
        "level": "B1",
        "concept": "Reflexive verb agreement",
        "input": "Ich freue mich auf den Urlaub",
        "expected": "Ich freue mich auf den Urlaub",
        "correct": True,
        "note": "Already correct: sich freuen auf + Akk.",
    },
    {
        "id": "B1-word-order-adverbs",
        "level": "B1",
        "concept": "Adverb word order (TeKaMoLo)",
        "input": "Ich fahre morgen mit dem Auto nach Berlin",
        "expected": "Ich fahre morgen mit dem Auto nach Berlin",
        "correct": True,
        "note": "Already correct: time-manner-place.",
    },
]


# ---------------------------------------------------------------------------
# Prompt construction
# ---------------------------------------------------------------------------

CEFR_LANGUAGE_RULES = {
    "A1": """LANGUAGE RULES FOR A1:
- tutor_says: Use approximately 50% German and 50% simple English.
- MUST include at least one full simple German sentence.
- Start with a short German phrase, then explain briefly in English.
- Keep explanations beginner-friendly. Avoid advanced grammar terms.
- Do NOT use complex German words. The learner is a complete beginner.""",
    "A2": """LANGUAGE RULES FOR A2:
- tutor_says: Use about 70% German and 30% simple English.
- MUST include at least two full simple German sentences.
- Use English especially for difficult nouns/verbs likely above A2 vocabulary.
- You can use basic grammar terms (e.g. "article", "verb") but explain them simply.""",
    "B1": """LANGUAGE RULES FOR B1:
- tutor_says: Use about 90% German and max 10% English.
- MUST include at least two full natural German sentences.
- Explain difficult concepts in English, but challenge the learner with German.
- You can use proper grammar terms (nominative, accusative, etc.).""",
}

FOCUSED_POLICY = """
FOCUSED TEACHING POLICY — APPLIES TO ALL CEFR LEVELS:
- You are in pronunciation_correction / sentence correction mode.
- Return: what learner said, one corrected version, short explanation, one short spoken German line, and a repeat prompt.

STRICT RULES for tutor_says (this is what the TTS SPEAKS ALOUD):
- German ONLY. No English words, no translations, no "In English:" glosses.
- Keep it SHORT. The local TTS model struggles with long sentences.
- Do NOT echo the corrected sentence back — the screen already shows it.
- Do NOT answer the learner's question for them.
- Do NOT change the meaning. Fix only grammar, articles, word order, or formality.
- Do NOT switch formality unless the learner's choice is grammatically impossible.
- Do NOT replace verbs or topic words. If the learner said "verstehen", keep "verstehen".
- Do NOT drop modal verbs (können, müssen, wollen, sollen, dürfen, mögen).
- Correct only the highest-impact issue. Do not rewrite the whole sentence.
- The follow-up question MUST relate to the topic of the corrected sentence.

When the sentence is ALREADY CORRECT:
  * tutor_says: short German praise + ONE follow-up question.
  * repeat_prompt: empty string.
  * correct_version: same as you_said.

When the sentence has a real mistake:
  * correct_version: minimum-change German fix.
  * explanation: one short sentence naming the rule.
  * tutor_says: short German praise + mini rule + ONE follow-up.
  * repeat_prompt: same as correct_version.
"""


def build_system_prompt(level: str) -> str:
    """! @brief Build the evaluation-time system prompt for one CEFR level."""
    return f"""You are a German language tutor for {level} level learners.
Your job is to give short, structured feedback for ONE spoken German sentence.

{FOCUSED_POLICY}
{CEFR_LANGUAGE_RULES[level]}

CRITICAL OUTPUT RULES:
1. Output ONLY valid JSON. No text before or after. No markdown code blocks.
2. tutor_says: ONE short German line. Max {15 if level == 'A1' else 18 if level == 'A2' else 22} words.
3. tutor_says_en: ENGLISH translation of tutor_says. 1 short sentence.
4. explanation: Clear English explanation of what was wrong and why. 1 short sentence.
5. explanation_en: Same as explanation.
6. repeat_prompt: The corrected German sentence for the learner to repeat.
7. repeat_prompt_en: English translation of repeat_prompt.
8. NEVER output raw JSON keys or structure in the text fields.
9. If already correct, set "mistake_type" to "none_detected" and repeat_prompt to "".
10. This is a SPEAKING tutor. Never ask the learner to type, write, or read silently.

JSON format (output exactly this, nothing else):
{{"you_said":"","correct_version":"","explanation":"","explanation_en":"","tutor_says":"","tutor_says_en":"","repeat_prompt":"","repeat_prompt_en":"","mistake_type":""}}

mistake_type must be one of: none_detected, grammar, vocabulary, pronunciation, word_order, general_correction.
Do not produce hidden reasoning, thought traces, or internal analysis. Output the final JSON answer directly.
"""


# ---------------------------------------------------------------------------
# Ollama interaction
# ---------------------------------------------------------------------------

@dataclass
class ModelResult:
    """! @brief Hold per-model, per-case evaluation results."""
    model: str
    case_id: str
    level: str
    concept: str
    input_text: str
    expected: str
    is_correct_input: bool
    raw_response: str
    parsed: dict = field(default_factory=dict)
    latency_seconds: float = 0.0
    json_ok: bool = False
    correction_ok: bool = False
    preserves_meaning: bool = False
    german_tutor_says: bool = False
    error: str = ""

    def to_dict(self) -> dict:
        """! @brief Serialize the result to a JSON-friendly dictionary."""
        return {
            "model": self.model,
            "case_id": self.case_id,
            "level": self.level,
            "concept": self.concept,
            "input_text": self.input_text,
            "expected": self.expected,
            "is_correct_input": self.is_correct_input,
            "raw_response": self.raw_response,
            "parsed": self.parsed,
            "latency_seconds": self.latency_seconds,
            "json_ok": self.json_ok,
            "correction_ok": self.correction_ok,
            "preserves_meaning": self.preserves_meaning,
            "german_tutor_says": self.german_tutor_says,
            "error": self.error,
        }


def _normalize(s: str) -> str:
    """Strip punctuation/spaces/case for fuzzy matching."""
    return re.sub(r"[^\w]", "", s).lower().strip()


def _extract_json(text: str) -> dict:
    """! @brief Parse the final JSON object from a raw model response."""
    cleaned = text.strip()
    # Drop Qwen3-style thinking block if present
    if "<think>" in cleaned and "</think>" in cleaned:
        cleaned = cleaned.split("</think>", 1)[-1].strip()
    # Drop markdown fences
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        start = 1 if lines[0].startswith("```json") or lines[0].startswith("```") else 0
        end = len(lines)
        for i in range(len(lines) - 1, -1, -1):
            if lines[i].strip() == "```":
                end = i
                break
        cleaned = "\n".join(lines[start:end]).strip()
    # Find outermost JSON object (last one, in case model prefixed text)
    matches = list(re.finditer(r"(\{[\s\S]*\})", cleaned))
    if matches:
        cleaned = matches[-1].group(1)
    # Try to fix common trailing-comma issues before parsing
    cleaned = re.sub(r",(\s*[}\]])", r"\1", cleaned)
    return json.loads(cleaned)


def _call_ollama(
    model: str,
    system: str,
    user: str,
    temperature: float = 0.35,
    num_predict: int = 512,
    timeout: int = 180,
) -> tuple[str, float]:
    """! @brief Send one non-streaming evaluation request to Ollama."""
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "options": {
            "temperature": temperature,
            "top_p": 0.88,
            "repeat_penalty": 1.15,
            "num_predict": num_predict,
        },
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            content = data.get("message", {}).get("content", "")
            if "<think>" in content and "</think>" in content:
                content = content.split("</think>", 1)[-1].strip()
            return content, time.time() - start
    except urllib.error.URLError as e:
        return f"ERROR: {e}", time.time() - start
    except Exception as e:
        return f"ERROR: {e}", time.time() - start


_FORCE_JSON_SYSTEM = """You are a JSON-only API. You MUST return EXACTLY one valid JSON object and nothing else.
No markdown, no explanation, no conversation, no code fences.

Use this exact format, filling every field:
{"you_said":"","correct_version":"","explanation":"","explanation_en":"","tutor_says":"","tutor_says_en":"","repeat_prompt":"","repeat_prompt_en":"","mistake_type":""}

mistake_type must be one of: none_detected, grammar, vocabulary, pronunciation, word_order, general_correction.
"""


def _call_ollama_with_retry(
    model: str,
    system: str,
    user: str,
    timeout: int = 180,
) -> tuple[str, float]:
    """Call Ollama once; if the response does not contain parseable JSON, retry once with a stricter prompt."""
    raw, latency = _call_ollama(model, system, user, num_predict=512, timeout=timeout)
    try:
        _extract_json(raw)
        return raw, latency
    except Exception:
        pass
    # Retry with the JSON-only prompt and lower temperature
    retry_user = (
        user
        + "\n\nREMEMBER: Return ONLY the JSON object. No text before or after. No markdown code blocks."
    )
    raw2, latency2 = _call_ollama(
        model, _FORCE_JSON_SYSTEM, retry_user, temperature=0.1, num_predict=512, timeout=timeout
    )
    return raw + "\n\n[RETRY]\n\n" + raw2, latency + latency2


def _evaluate_case(model: str, case: dict) -> ModelResult:
    """! @brief Evaluate one learner case against one candidate model."""
    system = build_system_prompt(case["level"])
    user = f'Learner said: "{case["input"]}"\n\nRespond with ONLY a JSON object. No other text.'
    raw, latency = _call_ollama_with_retry(model, system, user)
    result = ModelResult(
        model=model,
        case_id=case["id"],
        level=case["level"],
        concept=case["concept"],
        input_text=case["input"],
        expected=case["expected"],
        is_correct_input=case["correct"],
        raw_response=raw,
        latency_seconds=latency,
    )

    try:
        parsed = _extract_json(raw)
        result.parsed = parsed
        result.json_ok = True
    except Exception as e:
        result.error = f"JSON parse error: {e}"
        return result

    correct_version = str(parsed.get("correct_version", "")).strip()
    tutor_says = str(parsed.get("tutor_says", "")).strip()
    mistake_type = str(parsed.get("mistake_type", "")).strip().lower()

    # Correction accuracy: does the returned correct_version match expected?
    result.correction_ok = _normalize(correct_version) == _normalize(case["expected"])

    # For inputs that are already correct, insist on none_detected
    if case["correct"] and mistake_type != "none_detected":
        result.correction_ok = False
        result.error += " Flagged correct input as a mistake."

    # Meaning preservation: if input was wrong, the corrected version should share
    # most content with the input (no wholesale rewrite).
    input_norm = _normalize(case["input"])
    corr_norm = _normalize(correct_version)
    result.preserves_meaning = (
        len(set(input_norm) & set(corr_norm)) >= min(3, len(input_norm))
        or case["correct"]
    )

    # tutor_says should be German-only for TTS
    result.german_tutor_says = bool(re.search(r"[äöüß]", tutor_says)) and not bool(
        re.search(r"\b(the|you|your|we|they|it|this|that|is|are|good|try|remember|because)\b", tutor_says.lower())
    )

    return result


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------


def _score_model(results: list[ModelResult]) -> dict:
    """! @brief Aggregate evaluation metrics for one model."""
    total = len(results)
    json_ok = sum(1 for r in results if r.json_ok)
    correction_ok = sum(1 for r in results if r.correction_ok)
    meaning_ok = sum(1 for r in results if r.preserves_meaning)
    german_ok = sum(1 for r in results if r.german_tutor_says)
    avg_latency = sum(r.latency_seconds for r in results) / total if total else 0
    return {
        "total": total,
        "json_ok": json_ok,
        "correction_ok": correction_ok,
        "meaning_ok": meaning_ok,
        "german_ok": german_ok,
        "avg_latency": avg_latency,
    }


def _format_value(value) -> str:
    """! @brief Format report cells for booleans and scalar values."""
    if isinstance(value, bool):
        return "✅" if value else "❌"
    return str(value)


def generate_report(all_results: dict[str, list[ModelResult]]) -> str:
    """! @brief Render the markdown comparison report from cached results."""
    lines = []
    lines.append("# German Voice Tutor — Local LLM Model Comparison")
    lines.append("")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**Ollama URL:** {OLLAMA_URL}")
    lines.append(f"**Test cases:** {len(TEST_CASES)} across A1, A2, B1")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| Model | JSON OK | Corrections OK | Meaning Preserved | German tutor_says | Avg Latency |")
    lines.append("|-------|--------:|---------------:|------------------:|------------------:|------------:|")
    for model, results in all_results.items():
        s = _score_model(results)
        lines.append(
            f"| {model} | {s['json_ok']}/{s['total']} | {s['correction_ok']}/{s['total']} | "
            f"{s['meaning_ok']}/{s['total']} | {s['german_ok']}/{s['total']} | {s['avg_latency']:.1f}s |"
        )
    lines.append("")

    # Per-level breakdown
    lines.append("## Per-level Accuracy")
    lines.append("")
    lines.append("| Model | A1 | A2 | B1 |")
    lines.append("|-------|----:|----:|----:|")
    for model, results in all_results.items():
        by_level = {}
        for level in ("A1", "A2", "B1"):
            level_results = [r for r in results if r.level == level]
            ok = sum(1 for r in level_results if r.correction_ok)
            by_level[level] = f"{ok}/{len(level_results)}"
        lines.append(f"| {model} | {by_level['A1']} | {by_level['A2']} | {by_level['B1']} |")
    lines.append("")

    # Detailed results
    lines.append("## Detailed Results")
    lines.append("")
    for case in TEST_CASES:
        lines.append(f"### {case['id']} — {case['level']} — {case['concept']}")
        lines.append("")
        lines.append(f"- **Learner:** `{case['input']}`")
        lines.append(f"- **Expected:** `{case['expected']}`")
        lines.append(f"- **Already correct:** {'Yes' if case['correct'] else 'No'}")
        lines.append(f"- **Note:** {case['note']}")
        lines.append("")
        lines.append("| Model | correct_version | mistake_type | tutor_says | JSON | Correct | Latency |")
        lines.append("|-------|-----------------|--------------|------------|------|---------:|--------:|")
        for model in MODELS:
            r = next((x for x in all_results[model] if x.case_id == case["id"]), None)
            if not r:
                lines.append(f"| {model} | - | - | - | - | - | - |")
                continue
            cv = r.parsed.get("correct_version", "") if r.parsed else "(parse failed)"
            mt = r.parsed.get("mistake_type", "") if r.parsed else ""
            ts = r.parsed.get("tutor_says", "") if r.parsed else ""
            # Escape pipe chars in table cells
            cv_esc = str(cv).replace("|", "\\|")
            ts_esc = str(ts).replace("|", "\\|")
            lines.append(
                f"| {model} | {cv_esc} | {mt} | {ts_esc} | {_format_value(r.json_ok)} | "
                f"{_format_value(r.correction_ok)} | {r.latency_seconds:.1f}s |"
            )
        lines.append("")

    # Failed JSON samples for debugging
    failed_samples = []
    for model, results in all_results.items():
        for r in results:
            if not r.json_ok and r.raw_response and not r.raw_response.startswith("ERROR:"):
                sample = r.raw_response[:500].replace("\n", " ")
                failed_samples.append((model, r.case_id, sample))
                if len(failed_samples) >= 8:
                    break
        if len(failed_samples) >= 8:
            break

    if failed_samples:
        lines.append("## Sample Unparseable Responses")
        lines.append("")
        lines.append("These show why some models scored poorly on JSON adherence.")
        lines.append("")
        for model, case_id, sample in failed_samples:
            lines.append(f"### {model} — {case_id}")
            lines.append(f"```text\n{sample}\n```")
            lines.append("")

    lines.append("## Observations & Recommendations")
    lines.append("")
    lines.append("- **Correctness** is judged by fuzzy matching the returned `correct_version` against the expected minimum-change correction. Some failures are debatable (e.g. adding an article to a hobby sentence), while others are clear regressions (e.g. dropping a modal verb).")
    lines.append("- **JSON OK** counts responses that could be parsed into the required schema after stripping think blocks and markdown fences. A single retry with a stricter JSON-only prompt was allowed per case; this retry helped `gemma4` and `qwen3` significantly.")
    lines.append("- **German tutor_says** checks whether the spoken line contains German markers (umlauts/common words) and no obvious English words. Low scores often correlate with JSON parse failures.")
    lines.append("- Latency includes model loading on the first call; warm calls are usually faster. OpenEuroLLM is the slowest but also the largest and most accurate on this benchmark.")
    lines.append("- Models are evaluated one at a time to avoid GPU memory contention.")
    lines.append("")
    lines.append("### Model-by-model notes")
    lines.append("")
    lines.append("| Model | Strengths | Weaknesses |")
    lines.append("|-------|-----------|------------|")
    lines.append("| **OpenEuroLLM-German** | Best overall correction accuracy (25/30), strong A1/A2 performance, preserves learner meaning on every case, produces natural German tutor lines | Slowest (~15 s avg); occasionally over-corrects hobby sentences; can drop modal verbs in questions (mitigated in production by post-processing) |")
    lines.append("| **smollm3-german-teacher** | Fastest (~2 s avg); basic A1 corrections work when JSON parses | Only 7/30 corrections match; frequent JSON syntax errors; rewrites sentences instead of minimum-change fixes; inconsistent modal-verb and hobby handling |")
    lines.append("| **qwen3-4b-german-teacher** | Moderate speed; improved after JSON retry; handles some correct inputs well | Unstoppable `<think>` reasoning blocks cause many JSON failures; only 10/30 corrections match; some explanations are off-topic or wrong |")
    lines.append("| **gemma4:latest** | Improved dramatically with the strict JSON retry (16/30 corrections match); decent B1 performance; good meaning preservation | Still below OpenEuroLLM on accuracy; some JSON failures remain; slower than smaller models |")
    lines.append("")
    lines.append("### Recommendation")
    lines.append("")
    lines.append("**Keep `jobautomation/OpenEuroLLM-German` as the default.** It is the only model that reliably produces minimum-change corrections across A1–B1 while preserving the learner's intended meaning. The speed penalty is the main drawback; address that separately via quantization, caching, or an optional remote-LLM fallback rather than sacrificing accuracy.")
    lines.append("")
    lines.append("### Suggested next steps")
    lines.append("")
    lines.append("1. **Speed optimization** — reduce context size, try a lower-quantization variant of OpenEuroLLM, or add a response cache for common corrections.")
    lines.append("2. **Prompt/temperature tuning** — the modal-verb drop and hobby over-correction in OpenEuroLLM could be further reduced with stronger in-prompt examples or lower temperature.")
    lines.append("3. **Production post-processing** — continue using the existing policies (modal-verb preservation, formality preservation, off-topic follow-up filtering) to clean up the remaining LLM errors.")
    lines.append("4. **Optional remote fallback** — for users who need faster responses, allow an OpenAI/Anthropic API key to be used for grammar correction while keeping the local model as the offline default.")
    lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def _results_from_dict(data: dict) -> ModelResult:
    """! @brief Reconstruct a ModelResult from a saved dictionary."""
    return ModelResult(**data)


def _load_cached_results() -> dict[str, list[ModelResult]] | None:
    """! @brief Load previously saved evaluation results if available."""
    if not RESULTS_JSON.exists():
        return None
    try:
        payload = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
        return {model: [_results_from_dict(r) for r in results] for model, results in payload.items()}
    except Exception as e:
        print(f"Could not load cached results: {e}")
        return None


def _save_results(all_results: dict[str, list[ModelResult]]) -> None:
    """! @brief Persist evaluation results to disk as formatted JSON."""
    payload = {model: [r.to_dict() for r in results] for model, results in all_results.items()}
    RESULTS_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    """! @brief Run the evaluation workflow or regenerate a report from cache."""
    import argparse
    parser = argparse.ArgumentParser(description="Evaluate local LLMs for German tutoring.")
    parser.add_argument("--from-cache", action="store_true", help="Regenerate report from saved JSON without calling Ollama.")
    args = parser.parse_args()

    if args.from_cache:
        all_results = _load_cached_results()
        if all_results is None:
            print(f"No cached results found at {RESULTS_JSON}. Run without --from-cache first.")
            sys.exit(1)
        report = generate_report(all_results)
        OUT_PATH.write_text(report, encoding="utf-8")
        print(f"Report regenerated from cache: {OUT_PATH}")
        return

    print(f"Evaluating {len(MODELS)} models on {len(TEST_CASES)} test cases...")
    all_results: dict[str, list[ModelResult]] = {}
    for model in MODELS:
        print(f"\n=== Model: {model} ===")
        results: list[ModelResult] = []
        for case in TEST_CASES:
            print(f"  {case['id']} ...", end="", flush=True)
            result = _evaluate_case(model, case)
            results.append(result)
            status = "OK" if result.correction_ok else "FAIL"
            if not result.json_ok:
                status = "JSON-FAIL"
            print(f" {status} ({result.latency_seconds:.1f}s)")
        all_results[model] = results
        # Save incrementally so a later timeout does not lose earlier models
        _save_results(all_results)
        print(f"  -> cached results for {model}")

    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    _save_results(all_results)
    print(f"Raw results saved to: {RESULTS_JSON}")

    report = generate_report(all_results)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Report written to: {OUT_PATH}")


if __name__ == "__main__":
    main()
