"""!
@file llm_tutor.py
@brief Local LLM tutoring service for structured German-learning feedback.

Builds mode-specific prompts, calls the configured local LLM runtime,
post-processes JSON output, and returns validated tutor feedback objects.
"""

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from collections import deque
from pathlib import Path

from backend.app.schemas import (
    CEFRLevel,
    ConversationFeedback,
    CorrectionFeedback,
    PracticeMode,
    TutorFeedback,
    VocabFeedback,
)


@dataclass
class LlamaCppTutorService:
    """! @brief Generate structured tutor feedback for the active LocalLingo mode."""

    model_path: str = os.getenv(
        "LLM_MODEL_PATH",
        str(Path(__file__).resolve().parents[3] / "models" / "llm" / "qwen2.5-7b-instruct-q4_k_m.gguf"),
    )
    n_ctx: int = 2048  # Reduced from 8192 for speed (still plenty for tutor prompts)
    n_threads: int | None = None
    temperature: float = 0.35
    top_p: float = 0.88
    repeat_penalty: float = 1.15
    max_tokens: int = 512
    use_ollama: bool = os.getenv("USE_OLLAMA", "1") == "1"
    ollama_model: str = os.getenv("OLLAMA_MODEL", "jobautomation/OpenEuroLLM-German")
    ollama_url: str = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
    _llm = None
    _memory = None
    _encouragement_idx: int = 0

    def __post_init__(self):
        """! @brief Initialize runtime-dependent defaults after dataclass setup."""
        if self.n_threads is None:
            import os
            # Cap threads to avoid GGML repack crash on Apple Silicon
            self.n_threads = min(os.cpu_count() or 4, 8)
        if self._memory is None:
            # Lightweight rolling context for conversational continuity
            self._memory = deque(maxlen=6)
        self._encouragement_idx = 0

    def _load_model(self):
        """Lazy-load the llama.cpp model."""
        if self.use_ollama:
            return None
        if self._llm is None:
            from llama_cpp import Llama

            model_file = Path(self.model_path)
            if not model_file.exists():
                raise FileNotFoundError(
                    f"GGUF model not found at {self.model_path}. "
                    "Please download a Qwen2.5-7B-Instruct GGUF file first."
                )

            self._llm = Llama(
                model_path=str(model_file),
                n_ctx=self.n_ctx,
                n_threads=self.n_threads,
                verbose=False,
                # Keep conservative batch for stability/latency on Apple Silicon
                n_batch=256,
            )
        return self._llm

    def _generate_with_ollama(self, prompt: str, temperature: float | None = None) -> str:
        """! @brief Send one chat request to the configured Ollama endpoint."""
        system_content = ""
        user_content = prompt
        if prompt.startswith("System:\n") and "\n\nUser:\n" in prompt and "\n\nAssistant:\n" in prompt:
            after_system = prompt[len("System:\n"):]
            system_content, remainder = after_system.split("\n\nUser:\n", 1)
            user_content = remainder.split("\n\nAssistant:\n", 1)[0]

        payload = {
            "model": self.ollama_model,
            "messages": [
                {"role": "system", "content": system_content},
                {"role": "user", "content": user_content},
            ],
            "stream": False,
            "options": {
                "temperature": temperature if temperature is not None else self.temperature,
                "top_p": self.top_p,
                "repeat_penalty": self.repeat_penalty,
                "num_predict": self.max_tokens,
            },
        }
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.ollama_url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                message = data.get("message") or {}
                content = message.get("content", "") or ""
                if content.strip():
                    return content
                # Gemma 4 can spend all tokens in its hidden thinking channel and
                # leave content empty. Preserve that trace so the downstream parser
                # can recover the intended structured fields instead of falling back
                # to a generic single-sentence prompt.
                return message.get("thinking", "") or ""
        except urllib.error.URLError as e:
            raise RuntimeError(f"Ollama request failed: {e}")

    def _generate_json_with_ollama(self, prompt: str) -> str:
        """Generate and retry once with a stricter JSON-only prompt if parsing fails."""
        raw = self._generate_with_ollama(prompt)
        if self._has_required_json_fields(raw, self._expected_fields_from_prompt(prompt)):
            return raw

        # Extract original system/user content for the retry. Keep the tutor
        # task instructions; only add stricter JSON formatting constraints.
        system_content = ""
        user_content = prompt
        if prompt.startswith("System:\n") and "\n\nUser:\n" in prompt and "\n\nAssistant:\n" in prompt:
            after_system = prompt[len("System:\n"):]
            system_content, remainder = after_system.split("\n\nUser:\n", 1)
            user_content = remainder.split("\n\nAssistant:\n", 1)[0]

        strict_system = (
            system_content
            + "\n\n"
            "You are a JSON-only API. Return EXACTLY one valid JSON object and nothing else. "
            "No markdown, no explanation, no conversation, no code fences."
        )
        retry_prompt = (
            user_content
            + "\n\nREMEMBER: Return ONLY the JSON object. No text before or after. No markdown code blocks."
        )
        return self._generate_with_ollama(
            self._wrap_prompt(strict_system, retry_prompt), temperature=0.1
        )

    def _has_required_json_fields(self, raw_response: str, fields: list[str]) -> bool:
        """Return True only when the response contains parseable JSON with required keys."""
        cleaned = raw_response.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            end_idx = len(lines)
            for i in range(len(lines) - 1, -1, -1):
                if lines[i].strip() == "```":
                    end_idx = i
                    break
            cleaned = "\n".join(lines[1:end_idx]).strip()

        candidates = [cleaned]
        json_match = re.search(r"(\{[\s\S]*\})", cleaned)
        if json_match:
            candidates.append(json_match.group(1))

        for candidate in candidates:
            try:
                parsed = json.loads(candidate)
            except json.JSONDecodeError:
                continue
            if isinstance(parsed, dict) and all(field in parsed for field in fields):
                return True
        return False

    def _expected_fields_from_prompt(self, prompt: str) -> list[str]:
        """Infer expected JSON fields from the prompt content for parse validation."""
        if "correct_version" in prompt or "pronunciation_correction" in prompt:
            return ["you_said", "correct_version", "explanation", "tutor_says", "repeat_prompt", "mistake_type"]
        if "free_conversation" in prompt or '"reply"' in prompt:
            return ["reply", "follow_up", "light_correction"]
        if "vocabulary_practice" in prompt or ('"tutor_says"' in prompt and '"correct_version"' not in prompt):
            return ["tutor_says"]
        return ["you_said", "correct_version", "explanation", "tutor_says", "repeat_prompt", "mistake_type"]

    def _model_family(self) -> str:
        """! @brief Infer the prompt-wrapper family from the active model name."""
        if self.use_ollama:
            name = self.ollama_model.lower()
        else:
            name = Path(self.model_path).name.lower()
        if "qwen" in name:
            return "qwen"
        if "gemma" in name:
            return "gemma"
        if "llama" in name:
            return "llama"
        if "mistral" in name:
            return "mistral"
        return "generic"

    def _cefr_language_rules(self, cefr_level: CEFRLevel) -> str:
        """Return the per-CEFR language mixing / complexity rules."""
        if cefr_level == "A1":
            return """LANGUAGE RULES FOR A1:
- tutor_says: Use approximately 50% German and 50% simple English.
- MUST include at least one full simple German sentence (not just one German word).
- Start with a short German phrase, then explain briefly in English.
- Keep explanations beginner-friendly. Avoid advanced grammar terms like "nominative", "accusative", "dative".
- Do NOT use complex German words. The learner is a complete beginner.
- Example: "Sehr gut! Wir sagen: 'Ich gehe zur Universität.' Good try—'Universität' is feminine, so we use 'zur'."
"""
        if cefr_level == "A2":
            return """LANGUAGE RULES FOR A2:
- tutor_says: Use about 70% German and 30% simple English.
- MUST include at least two full simple German sentences.
- Use English especially for difficult nouns/verbs that are likely above A2 vocabulary.
- For those difficult words, give a short English gloss in the same response.
- You can use basic grammar terms (e.g., "article", "verb") but explain them simply.
- Example: "Gut! Wir sagen: 'zur Universität', weil 'Universität' feminin ist. In English: 'zur' means 'to the' for feminine nouns. Bitte sprich den Satz noch einmal laut."
"""
        # B1
        return """LANGUAGE RULES FOR B1:
- tutor_says: Use about 90% German and max 10% English.
- MUST include at least two full natural German sentences.
- Explain difficult concepts in English, but challenge the learner with German.
- You can use proper grammar terms (nominative, accusative, etc.).
- Example: "Sehr gut! Du hast fast richtig gemacht. 'Universität' ist feminin, deshalb brauchen wir 'zur' (zu + der). Das ist der Dativ."
"""

    def _correction_focused_policy(self) -> str:
        """Focused teaching policy used for Correction mode (all CEFR levels)."""
        return """

FOCUSED TEACHING POLICY — APPLIES TO ALL CEFR LEVELS:
- You are in pronunciation_correction / sentence correction mode.
- The learner wants you to be their German tutor and sentence-correction expert.
- Carefully examine the sentence for grammar, word order, case, article, verb choice, and natural phrasing.
- If the sentence is incorrect, clearly identify what is incorrect and provide the best corrected version.
- If there are multiple possible corrections, choose the most common beginner-friendly option.
- Return: what learner said, one corrected version, short explanation, one short spoken German line, and a repeat prompt.

STRICT RULES for tutor_says (this is what the TTS SPEAKS ALOUD):
- A1 may code-switch naturally with one short English support phrase for difficult grammar.
- A1 must NOT say a full German sentence and then a full English translation of the same sentence.
- A2/B1 should be German-only except for a tiny English gloss when necessary.
- Do not use "In English:" labels inside tutor_says; speak naturally.
- Keep it SHORT. The local TTS model struggles with long sentences.
- Do NOT echo the corrected sentence back — the screen already shows it.
- Do NOT answer the learner's question for them. If they ask "Wie geht es Ihnen?" reply with "Und dir?" — never "Mir geht es gut."
- Do NOT change the meaning. Fix only grammar, articles, word order, or formality.
- Do NOT switch formality unless the learner's choice is grammatically impossible. If they use "Sie/Ihnen", keep it formal. If they use "du/dir", keep it informal.
- Do NOT replace verbs or topic words. If the learner said "verstehen", keep "verstehen". If they said "mir" where "mich" is needed, change only the pronoun.
- Do NOT drop modal verbs (können, müssen, wollen, sollen, dürfen, mögen). "Können Sie Englisch sprechen?" is correct; do not remove "können".
- Correct only the highest-impact issue. Do not rewrite the whole sentence.
- Do NOT mark broken case/article/capitalization errors as none_detected.
- Do NOT mark mixed-up introduction structures like "ich habe ... bin" as none_detected.
- Do NOT mark "Ich bin sehr gut" as none_detected when the learner means "I am doing very well".
- The follow-up question MUST relate to the topic of the corrected sentence. Do NOT add random greetings like "Wie geht es Ihnen heute?" or "Wie heißen Sie?".

When the sentence is ALREADY CORRECT (mistake_type = "none_detected"):
  * tutor_says: short praise + ONE related follow-up question or next phrase. A1 may include brief English support. Max 18 words.
  * repeat_prompt: empty string.
  * correct_version: same as you_said.

When the sentence has a real mistake:
  * correct_version: minimum-change German fix. Do NOT invent a different sentence.
  * explanation: one short sentence naming the rule.
  * tutor_says: short praise + mini rule + ONE follow-up. A1 may include brief English support.
  * repeat_prompt: same as correct_version.

Avoid long grammar lectures. Teach one concept per turn. Keep every prompt voice-first.
"""

    def _build_correction_prompt(
        self,
        transcript: str,
        cefr_level: CEFRLevel,
        memory_block: str,
    ) -> str:
        """Strict, short prompt for Sentence Correction mode.

        The only thing the local TTS speaks is `tutor_says`, so it must be
        short and natural. English translations also live in the `_en`
        subtitle fields.
        """
        system_prompt = f"""You are a careful German tutor for a {cefr_level} learner.
The learner will give you one sentence they think may be correct.

Your job:
- Decide if the German sentence is correct or incorrect.
- If incorrect, give the best common correction and explain the grammar concept.
- If correct, say it is correct and do not invent a correction.
- Be strict about German grammar: word order, verb choice, case, articles, pronouns, capitalization, and natural beginner phrasing.
- Examples of incorrect sentences: "Hallo, ich habe Siddhant bin", "Ich bin sehr gut", "Kannst du mir hören?".

Important correction examples:
- "Hallo, ich habe Siddhant bin" -> "Hallo, ich bin Siddhant." because introductions use "ich bin", not "ich habe".
- "Ich bin sehr gut." -> "Mir geht es sehr gut." when answering how you are / how you feel.
- "Kannst du mir hören?" -> "Kannst du mich hören?" because "hören" takes an accusative object.
- "Kannst du mir verstehen?" -> "Kannst du mich verstehen?" because "verstehen" takes an accusative object.

Return ONLY one valid JSON object. No Markdown. No code fences.
Required JSON keys:
you_said, correct_version, explanation, explanation_en, tutor_says, tutor_says_en, repeat_prompt, repeat_prompt_en, mistake_type.

Rules:
- mistake_type must be one of: none_detected, grammar, vocabulary, pronunciation, word_order, general_correction.
- For mistakes: repeat_prompt must equal correct_version.
- For correct sentences: mistake_type is none_detected and repeat_prompt is empty.
- tutor_says is spoken aloud: keep it short. For A1, brief English support is allowed.
"""
        user_message = f"""Correct this learner sentence:
"{transcript}"

Respond only with JSON like this shape:
{{"you_said":"{transcript}","correct_version":"...","explanation":"...","explanation_en":"...","tutor_says":"...","tutor_says_en":"...","repeat_prompt":"...","repeat_prompt_en":"...","mistake_type":"grammar"}}"""
        return self._wrap_prompt(system_prompt, user_message)

        focused_block = self._correction_focused_policy()
        if cefr_level == "A1":
            spoken_rule = "ONE short code-switched line. Use simple English only for the hard grammar word, not as a translation. Max 18 words."
            correct_example_tutor = "Fast richtig! Universität is feminine, also sagen wir zur Universität."
            pronoun_example_tutor = "Fast richtig! Verstehen needs mich, nicht mir."
            greeting_example_tutor = "Sehr gut! Und Ihnen?"
        else:
            spoken_rule = f"ONE short German line. Max {18 if cefr_level == 'A2' else 22} words. German only — no English words, no translations, no 'In English:'."
            correct_example_tutor = "Fast richtig! Wir sagen: 'Ich gehe zur Universität.' Kannst du das wiederholen?"
            pronoun_example_tutor = "Fast richtig! Wir sagen: 'Kannst du mich verstehen?' Bitte wiederhole."
            greeting_example_tutor = "Sehr gut! Und Ihnen?"

        system_prompt = f"""You are a German language tutor for {cefr_level} level learners.
Your job is to give short, structured feedback for ONE spoken German sentence.

{focused_block}
CRITICAL OUTPUT RULES:
1. Output ONLY valid JSON. No text before or after. No markdown code blocks.
2. tutor_says: {spoken_rule} It is SPOKEN ALOUD by the TTS.
3. tutor_says_en: ENGLISH translation of `tutor_says`. Shown as a dim subtitle line only; it is NOT spoken aloud.
4. explanation: Clear English explanation of what was wrong and why. 1 short sentence.
5. explanation_en: Same as explanation (or slightly expanded). Optional.
6. repeat_prompt: The corrected German sentence for the learner to repeat.
7. repeat_prompt_en: ENGLISH translation of repeat_prompt. 1 sentence.
8. NEVER output raw JSON keys or structure in the text fields.
9. If the sentence is already correct, set "mistake_type" to "none_detected", tutor_says is short praise + one related German follow-up, and repeat_prompt is empty.
10. This is a SPEAKING tutor. Never ask the learner to type, write, spell on keyboard, or read silently.

EXAMPLES OF GOOD RESPONSES:

Example 1 (correction needed, article):
Input: "Ich gehe zum Universitat"
Output: {{"you_said":"Ich gehe zum Universitat","correct_version":"Ich gehe zur Universität","explanation":"'Universität' is feminine, so we use 'zur' instead of 'zum'.","explanation_en":"'Universität' is feminine, so we use 'zur' instead of 'zum'.","tutor_says":"{correct_example_tutor}","tutor_says_en":"Almost right! We say: 'I go to the university.' Can you repeat that?","repeat_prompt":"Ich gehe zur Universität.","repeat_prompt_en":"I go to the university.","mistake_type":"grammar"}}

Example 2 (correction needed, pronoun case):
Input: "Kannst du mir verstehen?"
Output: {{"you_said":"Kannst du mir verstehen?","correct_version":"Kannst du mich verstehen?","explanation":"'verstehen' needs the accusative object 'mich', not the dative 'mir'.","explanation_en":"'verstehen' needs the accusative object 'mich', not the dative 'mir'.","tutor_says":"{pronoun_example_tutor}","tutor_says_en":"Almost right! We say: 'Can you understand me?' Please repeat.","repeat_prompt":"Kannst du mich verstehen?","repeat_prompt_en":"Can you understand me?","mistake_type":"grammar"}}

Example 2b (correction needed, introduction):
Input: "Hallo, ich habe Siddhant bin"
Output: {{"you_said":"Hallo, ich habe Siddhant bin","correct_version":"Hallo, ich bin Siddhant.","explanation":"For introductions, use 'ich bin' before the name. 'Haben' is for possession, not identity.","explanation_en":"For introductions, use 'ich bin' before the name. 'Haben' is for possession, not identity.","tutor_says":"Fast richtig! For names, say ich bin.","tutor_says_en":"Almost right! For names, say ich bin.","repeat_prompt":"Hallo, ich bin Siddhant.","repeat_prompt_en":"Hello, I am Siddhant.","mistake_type":"grammar"}}

Example 2c (correction needed, feeling):
Input: "Ich bin sehr gut."
Output: {{"you_said":"Ich bin sehr gut.","correct_version":"Mir geht es sehr gut.","explanation":"To answer how you are doing, use 'Mir geht es ...', not 'Ich bin ...'.","explanation_en":"To answer how you are doing, use 'Mir geht es ...', not 'Ich bin ...'.","tutor_says":"Fast richtig! For feelings, say mir geht es.","tutor_says_en":"Almost right! For feelings, say mir geht es.","repeat_prompt":"Mir geht es sehr gut.","repeat_prompt_en":"I am doing very well.","mistake_type":"grammar"}}

Example 3 (already correct, formal greeting):
Input: "Hallo, wie geht es Ihnen?"
Output: {{"you_said":"Hallo, wie geht es Ihnen?","correct_version":"Hallo, wie geht es Ihnen?","explanation":"Perfect! This sentence is correct.","explanation_en":"Perfect! This sentence is correct.","tutor_says":"{greeting_example_tutor}","tutor_says_en":"Very good! And you?","repeat_prompt":"","repeat_prompt_en":"","mistake_type":"none_detected"}}

Example 4 (already correct):
Input: "Ich bin ein Student"
Output: {{"you_said":"Ich bin ein Student","correct_version":"Ich bin ein Student.","explanation":"Perfect! This sentence is correct.","explanation_en":"Perfect! This sentence is correct.","tutor_says":"Sehr gut! Erzähl mir mehr.","tutor_says_en":"Very good! Tell me more.","repeat_prompt":"","repeat_prompt_en":"","mistake_type":"none_detected"}}

Example 5 (already correct, modal verb):
Input: "Können Sie Englisch sprechen?"
Output: {{"you_said":"Können Sie Englisch sprechen?","correct_version":"Können Sie Englisch sprechen?","explanation":"Perfect! Modal verb 'können' is used correctly here.","explanation_en":"Perfect! Modal verb 'können' is used correctly here.","tutor_says":"Sehr gut! Können Sie auch Französisch?","tutor_says_en":"Very good! Can you also speak French?","repeat_prompt":"","repeat_prompt_en":"","mistake_type":"none_detected"}}

JSON format (output exactly this, nothing else):
{{"you_said":"","correct_version":"","explanation":"","explanation_en":"","tutor_says":"","tutor_says_en":"","repeat_prompt":"","repeat_prompt_en":"","mistake_type":""}}

mistake_type must be one of: none_detected, grammar, vocabulary, pronunciation, word_order, general_correction
11. Do not produce hidden reasoning, thought traces, tool plans, or internal analysis. Output the final JSON answer directly.
"""
        user_message = self._build_user_message(transcript, memory_block)
        return self._wrap_prompt(system_prompt, user_message)

    def _build_conversation_prompt(
        self,
        transcript: str,
        cefr_level: CEFRLevel,
        memory_block: str,
    ) -> str:
        """Light, conversational prompt for free conversation.

        Only `reply` is required. `follow_up` and `light_correction` are
        optional and used opportunistically when the learner makes a
        small mistake. No correction package is required.
        """
        if cefr_level == "A1":
            mix = "Use natural code-switching in reply. If the learner speaks English, answer the actual question partly in simple English and partly in German. Do not append generic disclaimers like 'I can help in simple English too'. Do not say a full German sentence followed by its full English translation. Keep it short."
        elif cefr_level == "A2":
            mix = "Use ~70% German and 30% simple English. Keep sentences short."
        else:
            mix = "Use ~90% German and 10% English when needed. Keep it natural and conversational."

        system_prompt = f"""You are a friendly German conversation partner for a {cefr_level} learner.
Your job is to keep the conversation going naturally. {mix}

CRITICAL OUTPUT RULES:
1. Output ONLY valid JSON. No text before or after. No markdown code blocks.
2. reply: 1-3 sentences. The next thing the tutor says in the conversation. For A1 this may be bilingual and spoken aloud.
3. reply_en: ENGLISH translation of `reply` (1-3 sentences). The learner sees this as a dim subtitle line; it is NOT spoken aloud.
4. follow_up: OPTIONAL. A short question in German that nudges the conversation forward.
5. light_correction: OPTIONAL. Only when the learner made a small mistake. Better phrasing only.
6. light_correction_en: ENGLISH translation of light_correction, or empty.
7. NEVER output raw JSON keys or structure in the text fields.
8. Do NOT manufacture corrections. If the learner's German is fine, just chat.
9. This is a SPEAKING tutor. Never ask the learner to type, write, spell on keyboard, or read silently.
10. Prefer spoken practice prompts like: "Sag mir...", "Erzähl mir...", "Und du?".
11. No hidden reasoning / thought traces / tool plans. Output the final JSON answer directly.

EXAMPLES OF GOOD RESPONSES:

Example 1 (small mistake):
Input: "Ich bin Anna, ich bin 25 jahren."
Output: {{"reply":"Schön, Anna! Du bist also fünfundzwanzig. Was machst du gern in deiner Freizeit?","reply_en":"Nice, Anna! So you're twenty-five. What do you like to do in your free time?","follow_up":"","light_correction":"ich bin 25 Jahre alt","light_correction_en":"I am 25 years old"}}

Example 2 (no mistake):
Input: "Ich lerne gerade Deutsch und es macht Spaß."
Output: {{"reply":"Das freut mich! Was gefällt dir am Deutschlernen am meisten?","reply_en":"That makes me happy! What do you like most about learning German?","follow_up":"","light_correction":"","light_correction_en":""}}

Example 3 (learner writes in English):
Input: "I don't know how to say it"
Output: {{"reply":"Kein Problem! Try this phrase: Ich möchte Kaffee. Was möchtest du sagen?","reply_en":"No problem! Try this phrase: I would like coffee. What do you want to say?","follow_up":"Was möchtest du sagen?","light_correction":"","light_correction_en":""}}

Example 4 (learner asks for English):
Input: "Please speak in English."
Output: {{"reply":"Sure. Let’s keep it simple: Ich verstehe. What do you want to practice?","reply_en":"Sure. Let’s keep it simple: I understand. What do you want to practice?","follow_up":"What do you want to practice?","light_correction":"","light_correction_en":""}}

Example 5 (learner asks who you are):
Input: "Who are you?"
Output: {{"reply":"I am your German tutor. Ich heiße Klaus. Und du?","reply_en":"I am your German tutor. My name is Klaus. And you?","follow_up":"Und du?","light_correction":"","light_correction_en":""}}

JSON format (output exactly this, nothing else):
{{"reply":"","reply_en":"","follow_up":"","light_correction":"","light_correction_en":""}}
"""
        user_message = self._build_user_message(transcript, memory_block)
        return self._wrap_prompt(system_prompt, user_message)

    def _build_vocab_prompt(
        self,
        transcript: str,
        cefr_level: CEFRLevel,
        memory_block: str,
    ) -> str:
        """Minimal prompt for Vocabulary mode.

        Returns a one-line acknowledgement via `tutor_says`. The vocab
        trainer UI in the frontend doesn't normally call this path;
        this is only invoked if a free-form sentence is submitted in
        vocabulary mode.
        """
        system_prompt = f"""You are a German vocabulary coach for a {cefr_level} learner.
The learner just typed or said something while practising vocabulary.

CRITICAL OUTPUT RULES:
1. Output ONLY valid JSON. No text before or after. No markdown code blocks.
2. tutor_says: ONE short German sentence. Either praise (e.g. "Sehr gut!") or a tiny tip (e.g. "Versuch: Ich lerne Deutsch."). Max 15 words.
3. NEVER output raw JSON keys or structure in the text fields.
4. No hidden reasoning / thought traces / tool plans.

JSON format (output exactly this, nothing else):
{{"tutor_says":""}}
"""
        user_message = self._build_user_message(transcript, memory_block)
        return self._wrap_prompt(system_prompt, user_message)

    def _build_user_message(self, transcript: str, memory_block: str) -> str:
        """Common user message body: short memory window + the new utterance."""
        return f"""Recent conversation (keep continuity, don't repeat):
{memory_block if memory_block else "(none)"}

Learner said: "{transcript}"

Respond with ONLY a JSON object. No other text before or after."""

    def _wrap_prompt(self, system_prompt: str, user_message: str) -> str:
        """Wrap system+user in the model's expected chat template."""
        if self._model_family() == "qwen":
            return (
                f"<|im_start|>system\n{system_prompt}<|im_end|>\n"
                f"<|im_start|>user\n{user_message}<|im_end|>\n"
                f"<|im_start|>assistant\n"
            )
        # Generic instruction wrapper for Gemma/Llama/Mistral families
        return (
            f"System:\n{system_prompt}\n\n"
            f"User:\n{user_message}\n\n"
            f"Assistant:\n"
        )

    def _memory_block(self) -> str:
        """Return the last 4 learner/tutor turns as a single string."""
        memory_lines = []
        for turn in list(self._memory)[-4:]:
            memory_lines.append(f"Learner: {turn['learner']}")
            memory_lines.append(f"Tutor: {turn['tutor']}")
        return "\n".join(memory_lines)

    def _build_prompt(
        self,
        transcript: str,
        cefr_level: CEFRLevel,
        practice_mode: PracticeMode,
    ) -> str:
        """Dispatch to the per-mode prompt builder."""
        memory_block = self._memory_block()
        if practice_mode == "free_conversation":
            return self._build_conversation_prompt(transcript, cefr_level, memory_block)
        if practice_mode == "pronunciation_correction":
            return self._build_correction_prompt(transcript, cefr_level, memory_block)
        if practice_mode == "vocabulary_practice":
            return self._build_vocab_prompt(transcript, cefr_level, memory_block)
        return self._build_correction_prompt(transcript, cefr_level, memory_block)

    def _parse_response(self, raw_response: str, fields: list[str] | None = None) -> dict:
        """Parse the LLM response, extracting JSON if wrapped in markdown.

        `fields` is the list of expected JSON keys. Defaults to the
        correction-mode schema. The Gemma-4 hidden-thinking recovery
        step also uses this list to look for `field: "value"` lines.
        """
        if fields is None:
            fields = ["you_said", "correct_version", "explanation", "tutor_says", "repeat_prompt", "mistake_type"]

        # Clean up common LLM artifacts
        cleaned = raw_response.strip()

        # Remove markdown code blocks
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            # Find first line after ```json or ```
            start_idx = 1
            if lines[0].startswith("```json") or lines[0].startswith("```"):
                start_idx = 1
            # Find closing ```
            end_idx = len(lines)
            for i in range(len(lines) - 1, -1, -1):
                if lines[i].strip() == "```":
                    end_idx = i
                    break
            cleaned = "\n".join(lines[start_idx:end_idx]).strip()

        # Try to find the outermost JSON object
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

        # Try regex to extract JSON object (handle nested braces)
        json_match = re.search(r"(\{[\s\S]*\})", cleaned)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass

        # Last resort: try to find individual fields
        result = {}
        for field in fields:
            pattern = rf'"{field}"\s*:\s*"([^"]*)"'
            match = re.search(pattern, cleaned)
            if match:
                result[field] = match.group(1)

        # Gemma 4 hidden thinking often lists intended output fields like:
        # * `tutor_says`: Sehr gut! ...
        # * `mistake_type`: `none_detected`
        if not result:
            for field in fields:
                quote_match = re.search(rf'`{field}`\s*:\s*"([^"]*)"', cleaned)
                if quote_match:
                    result[field] = quote_match.group(1).strip()
                    continue
                backtick_match = re.search(rf'`{field}`\s*:\s*`([^`]*)`', cleaned)
                if backtick_match:
                    result[field] = backtick_match.group(1).strip()
                    continue
                line_match = re.search(rf'`{field}`\s*:\s*([^\n]+)', cleaned)
                if line_match:
                    value = line_match.group(1).strip().strip('*').strip()
                    value = value.strip('"').strip()
                    if value:
                        result[field] = value

        if result:
            return result

        # Ultimate fallback: dump the raw text into the most likely
        # field for this mode.
        primary = "tutor_says" if "tutor_says" in fields else fields[0] if fields else "tutor_says"
        fallback = {f: "" for f in fields}
        fallback[primary] = cleaned[:200]
        return fallback

    def _dedupe_sentences(self, text: str) -> str:
        """! @brief Remove repeated sentences from a generated text segment."""
        parts = re.split(r"(?<=[.!?])\s+", text.strip())
        seen = set()
        out = []
        for p in parts:
            key = re.sub(r"\s+", " ", p.strip().lower())
            if not key or key in seen:
                continue
            seen.add(key)
            out.append(p.strip())
        return " ".join(out).strip()

    def _trim_words(self, text: str, max_words: int) -> str:
        """! @brief Cap a text segment to a maximum word count."""
        words = text.strip().split()
        if len(words) <= max_words:
            return text.strip()
        trimmed = " ".join(words[:max_words]).rstrip(" ,;:")
        if not re.search(r"[.!?]$", trimmed):
            trimmed += "."
        return trimmed

    def _clean_for_tts(self, text: str, allow_english: bool = False) -> str:
        """Clean tutor_says before TTS.

        A1 is intentionally bilingual, so short English support is allowed.
        A2/B1 remain German-first and strip English-looking glosses.
        """
        if not text:
            return text

        cleaned = text.strip()

        if allow_english:
            cleaned = re.sub(r"\b(In English|On English|Im Englischen)\s*:\s*", "", cleaned, flags=re.IGNORECASE)
            return cleaned.strip()

        # 1. Strip "In English: ..." suffix (anything after the marker).
        cleaned = re.sub(
            r"\s*[\(]?\s*(In English|On English|Im Englischen)[:\s].*$",
            "",
            cleaned,
            flags=re.IGNORECASE | re.DOTALL,
        ).strip()

        # 2. Strip trailing parenthetical block that starts with "English".
        cleaned = re.sub(r"\s*\([^)]*[Ee]nglish[^)]*\)\s*\.?", "", cleaned).strip()

        # 3. Drop sentences that look English-only.
        en_lead = {
            "the", "you", "your", "we", "we're", "they", "it", "this", "that",
            "i", "i'm", "i'll", "i'd", "is", "are", "was", "were", "but",
            "so", "and", "or", "if", "can", "could", "should", "would",
            "do", "does", "did", "have", "has", "had", "good", "very", "really",
            "let", "let's", "now", "well", "actually", "please", "try",
        }
        de_markers = {
            "ich", "du", "er", "sie", "es", "wir", "ihr", "der", "die", "das",
            "ein", "eine", "und", "oder", "aber", "nicht", "bitte", "danke",
            "gut", "ja", "nein", "mit", "zur", "zum", "auf", "in", "an", "bei",
            "ist", "sind", "bin", "bist", "habe", "hast", "hat", "kann", "kannst",
            "verstehen", "sagen", "wiederholen", "machen", "gehen", "kommen",
        }
        sentences = re.split(r"(?<=[.!?])\s+", cleaned)
        out = []
        for sent in sentences:
            s = sent.strip()
            if not s:
                continue
            first = re.match(r"^[\(\[\"']*([A-Za-z]+)", s)
            has_umlaut = bool(re.search(r"[äöüß]", s, re.IGNORECASE))
            tokens = re.findall(r"\b[A-Za-zäöüß]+\b", s.lower())
            de_count = sum(1 for t in tokens if t in de_markers)
            is_english_only = (
                first
                and first.group(1).lower() in en_lead
                and not has_umlaut
                and de_count < 2
            )
            if is_english_only:
                continue
            out.append(s)

        result = " ".join(out).strip()
        return result if result else "Tut mir leid, ich habe das nicht verstanden."

    def _has_full_german_sentence(self, text: str) -> bool:
        """! @brief Heuristically detect whether text contains a full German sentence."""
        # Heuristic: contains 3+ common German tokens and sentence punctuation
        tokens = re.findall(r"\b[\wÄÖÜäöüß]+\b", text.lower())
        de_words = {
            "ich", "du", "wir", "ihr", "sie", "der", "die", "das", "ein", "eine",
            "bin", "bist", "ist", "sind", "habe", "hast", "hat", "gehen", "sage",
            "sagen", "heute", "zur", "zum", "mit", "und", "nicht", "bitte", "gut"
        }
        de_count = sum(1 for t in tokens if t in de_words)
        has_end = bool(re.search(r"[.!?]", text))
        return de_count >= 3 and has_end

    def _english_ratio(self, text: str) -> float:
        """! @brief Estimate how much of a text looks English."""
        words = re.findall(r"\b[a-zA-Z']+\b", text.lower())
        if not words:
            return 0.0
        en_markers = {
            "the", "is", "are", "you", "your", "good", "try", "remember", "in", "we", "say",
            "this", "that", "can", "please", "again", "word", "sentence", "because", "for"
        }
        en_count = sum(1 for w in words if w in en_markers)
        return en_count / max(1, len(words))

    def _normalize_opening_phrase(self, tutor_says: str) -> str:
        """Avoid repetitive identical German openings every turn."""
        options = [
            "Gut versucht",
            "Schön gemacht",
            "Sehr gut",
            "Guter Versuch",
            "Das ist fast richtig",
        ]
        if not tutor_says:
            return tutor_says

        repetitive_prefixes = [
            "gut gemacht",
            "gut versucht",
            "sehr gut",
            "schön gemacht",
        ]
        lower = tutor_says.strip().lower()
        if any(lower.startswith(p) for p in repetitive_prefixes):
            replacement = options[self._encouragement_idx % len(options)]
            self._encouragement_idx += 1
            # Replace opening clause up to first punctuation if possible
            replaced = re.sub(r"^[^.!?]*", replacement, tutor_says, count=1).strip()
            return replaced
        return tutor_says

    def _apply_correction_policy(
        self,
        parsed: dict,
        transcript: str,
        cefr_level: CEFRLevel,
    ) -> dict:
        """! @brief Normalize and constrain correction-mode output for runtime use."""
        # Stable fields
        parsed["you_said"] = (parsed.get("you_said") or transcript).strip()
        parsed["correct_version"] = (parsed.get("correct_version") or transcript).strip()
        parsed["explanation"] = (parsed.get("explanation") or "").strip()
        parsed["tutor_says"] = (parsed.get("tutor_says") or "").strip()
        parsed["repeat_prompt"] = (parsed.get("repeat_prompt") or "").strip()
        parsed["mistake_type"] = (parsed.get("mistake_type") or "general_correction").strip()
        # English mirrors for the dim subtitle line
        parsed["explanation_en"] = (parsed.get("explanation_en") or "").strip()
        parsed["tutor_says_en"] = (parsed.get("tutor_says_en") or "").strip()
        parsed["repeat_prompt_en"] = (parsed.get("repeat_prompt_en") or "").strip()

        # Anti-repetition cleanup (German-only; mistake-implying English
        # openings are no longer generated, so we rotate German praise).
        parsed["explanation"] = self._dedupe_sentences(parsed["explanation"])
        parsed["tutor_says"] = self._dedupe_sentences(parsed["tutor_says"])
        if parsed["mistake_type"] != "none_detected":
            parsed["tutor_says"] = self._normalize_opening_phrase(parsed["tutor_says"])
        if parsed.get("tutor_says_en"):
            parsed["tutor_says_en"] = self._dedupe_sentences(parsed["tutor_says_en"])

        # Post-hoc correction: if the LLM produced the same sentence as
        # input (modulo punctuation/capitalisation), treat it as correct.
        def _norm(s: str) -> str:
            return re.sub(r"[^\w]", "", s).lower().strip()

        # Preserve the learner's chosen formality if the LLM only swapped
        # formal/informal pronouns and the original was already grammatical.
        lower_said = parsed["you_said"].lower()
        lower_correct = parsed["correct_version"].lower()
        if parsed["mistake_type"] != "none_detected":
            formality_swaps = [("ihnen", "dir"), ("sie", "du")]
            only_formality_change = False
            for a, b in formality_swaps:
                # Check both directions: a -> b or b -> a
                if (a in lower_said and b in lower_correct) or (b in lower_said and a in lower_correct):
                    test_said_a = lower_said.replace(a, b)
                    test_said_b = lower_said.replace(b, a)
                    if _norm(test_said_a) == _norm(parsed["correct_version"]) or _norm(test_said_b) == _norm(parsed["correct_version"]):
                        only_formality_change = True
                        parsed["correct_version"] = parsed["you_said"]
                        break
            if only_formality_change:
                parsed["mistake_type"] = "none_detected"
                parsed["explanation"] = "Perfect! This sentence is correct."
                parsed["repeat_prompt"] = ""
                parsed["tutor_says"] = "Sehr gut!"

        # Preserve modal verbs. If the learner used a modal (können, müssen,
        # wollen, sollen, dürfen, mögen) and the LLM dropped it, restore the
        # original sentence so we do not change meaning or formality.
        if parsed["mistake_type"] != "none_detected":
            modal_verbs = ["können", "kannst", "kann", "können", "müssen", "mußt", "musst", "muß", "muss", "wollen", "willst", "will", "sollen", "sollst", "soll", "dürfen", "darfst", "darf", "mögen", "magst", "mag"]
            said_lower = parsed["you_said"].lower()
            correct_lower = parsed["correct_version"].lower()
            if any(m in said_lower for m in modal_verbs) and not any(m in correct_lower for m in modal_verbs):
                # Only restore if the remaining words are otherwise unchanged.
                stripped_correct = re.sub(r"\b(können|kannst|kann|müssen|mußt|musst|muß|muss|wollen|willst|will|sollen|sollst|soll|dürfen|darfst|darf|mögen|magst|mag)\b", "", correct_lower).strip()
                stripped_said = re.sub(r"\b(können|kannst|kann|müssen|mußt|musst|muß|muss|wollen|willst|will|sollen|sollst|soll|dürfen|darfst|darf|mögen|magst|mag)\b", "", said_lower).strip()
                if _norm(stripped_correct) == _norm(stripped_said):
                    parsed["mistake_type"] = "none_detected"
                    parsed["correct_version"] = parsed["you_said"]
                    parsed["explanation"] = "Perfect! This sentence is correct."
                    parsed["repeat_prompt"] = ""
                    parsed["tutor_says"] = "Sehr gut!"

        # Special-case common greetings so the tutor doesn't answer its own
        # "Wie geht es?" question but instead turns it back to the learner.
        lower_transcript = parsed["you_said"].lower()
        if parsed["mistake_type"] == "none_detected" and re.search(r"\bwie\s+geht", lower_transcript):
            # Match the learner's formality: dir/du for informal, Ihnen for formal.
            if "ihnen" in lower_transcript:
                parsed["tutor_says"] = "Sehr gut! Und Ihnen?"
            else:
                parsed["tutor_says"] = "Sehr gut! Und dir?"
        elif parsed["mistake_type"] == "none_detected" and parsed["tutor_says"].strip().lower() in {"sehr gut", "sehr gut!"}:
            if re.search(r"\b(deutsch\s+gelernt|gelernt)\b", lower_transcript):
                parsed["tutor_says"] = "Sehr gut! Was lernst du morgen?"
            else:
                parsed["tutor_says"] = "Sehr gut! Sag noch einen Satz."

        # CEFR-length control. tutor_says is the only thing the TTS speaks,
        # so keep it very short and German-only. Hard caps are intentionally
        # lower than the prompt word counts to leave headroom for the LLM.
        if parsed["mistake_type"] == "none_detected":
            parsed["tutor_says"] = self._clean_for_tts(parsed["tutor_says"] or "Sehr gut!", allow_english=cefr_level == "A1")
            parsed["tutor_says"] = self._trim_words(parsed["tutor_says"], 18 if cefr_level == "A1" else 15)
            parsed["repeat_prompt"] = ""
            parsed["correct_version"] = parsed.get("you_said") or transcript
        elif cefr_level == "A1":
            parsed["tutor_says"] = self._clean_for_tts(parsed["tutor_says"], allow_english=True)
            parsed["tutor_says"] = self._trim_words(parsed["tutor_says"], 18)
        elif cefr_level == "A2":
            parsed["tutor_says"] = self._clean_for_tts(parsed["tutor_says"])
            parsed["tutor_says"] = self._trim_words(parsed["tutor_says"], 18)
        else:  # B1
            parsed["tutor_says"] = self._clean_for_tts(parsed["tutor_says"])
            parsed["tutor_says"] = self._trim_words(parsed["tutor_says"], 22)

        # Reject off-topic follow-up questions (e.g. random greetings) and
        # replace with a relevant repeat prompt.
        if parsed["mistake_type"] != "none_detected":
            off_topic = re.search(r"\b(wie geht es (Ihnen|dir)|wie hei(ß|ss)en Sie|woher kommen Sie|was machst du beruflich)\b", parsed["tutor_says"], re.IGNORECASE)
            if off_topic:
                parsed["tutor_says"] = re.sub(r"\s*[^.!?]*" + re.escape(off_topic.group(0)) + r"[^.!?]*", "", parsed["tutor_says"]).strip()

        # Ensure one short German follow-up question if missing.
        # Keep it German so the TTS never has to speak English.
        if parsed["mistake_type"] != "none_detected" and "?" not in parsed["tutor_says"]:
            follow_up = "Kannst du das wiederholen?"
            base = parsed["tutor_says"].strip()
            separator = " " if re.search(r"[.!?]$", base) else ". "
            parsed["tutor_says"] = (base + separator + follow_up).strip()
            parsed["tutor_says"] = self._trim_words(parsed["tutor_says"], 18 if cefr_level == "A1" else 22)

        # Ensure repeat_prompt is present for actual mistakes
        if parsed["mistake_type"] != "none_detected" and not parsed["repeat_prompt"]:
            parsed["repeat_prompt"] = parsed["correct_version"]
            if not parsed["repeat_prompt_en"]:
                parsed["repeat_prompt_en"] = "(translation unavailable)"

        return parsed

    def _apply_conversation_policy(
        self,
        parsed: dict,
        transcript: str,
        cefr_level: CEFRLevel,
    ) -> dict:
        """! @brief Normalize conversation-mode output for short spoken replies."""
        # Stable fields
        parsed["reply"] = (parsed.get("reply") or "").strip()
        parsed["reply_en"] = (parsed.get("reply_en") or "").strip()
        parsed["follow_up"] = (parsed.get("follow_up") or "").strip()
        parsed["light_correction"] = (parsed.get("light_correction") or "").strip()
        parsed["light_correction_en"] = (parsed.get("light_correction_en") or "").strip()

        # Dedupe just in case
        parsed["reply"] = self._dedupe_sentences(parsed["reply"])
        if parsed.get("reply_en"):
            parsed["reply_en"] = self._dedupe_sentences(parsed["reply_en"])
        parsed["light_correction"] = self._dedupe_sentences(parsed["light_correction"])

        if cefr_level == "A1":
            transcript_en = self._english_ratio(transcript) >= 0.25
            reply_en = self._english_ratio(parsed["reply"]) >= 0.15
            if transcript_en and not reply_en:
                if not re.match(r"^(sure|yes|okay|ok|no problem)\b", parsed["reply"], re.IGNORECASE):
                    parsed["reply"] = ("Sure. " + parsed["reply"].lstrip()).strip()

        # Light CEFR length cap. Conversation should feel snappy, not a lecture.
        cap = {"A1": 35, "A2": 50, "B1": 60}.get(cefr_level, 50)
        parsed["reply"] = self._trim_words(parsed["reply"], cap)
        if parsed.get("reply_en"):
            parsed["reply_en"] = self._trim_words(parsed["reply_en"], cap)

        return parsed

    def _apply_vocab_policy(
        self,
        parsed: dict,
        transcript: str,
        cefr_level: CEFRLevel,
    ) -> dict:
        """! @brief Normalize vocabulary-mode output to one short tutor line."""
        parsed["tutor_says"] = (parsed.get("tutor_says") or "").strip()
        parsed["tutor_says"] = self._dedupe_sentences(parsed["tutor_says"])
        # Vocab acknowledgements are always one short line.
        parsed["tutor_says"] = self._trim_words(parsed["tutor_says"], 15)
        return parsed

    def _apply_dialogue_policy(
        self,
        parsed: dict,
        transcript: str,
        cefr_level: CEFRLevel,
        practice_mode: PracticeMode,
    ) -> dict:
        """Dispatch to the per-mode dialogue policy."""
        if practice_mode == "free_conversation":
            return self._apply_conversation_policy(parsed, transcript, cefr_level)
        if practice_mode == "vocabulary_practice":
            return self._apply_vocab_policy(parsed, transcript, cefr_level)
        if practice_mode == "pronunciation_correction":
            return self._apply_correction_policy(parsed, transcript, cefr_level)
        return self._apply_correction_policy(parsed, transcript, cefr_level)

    def _expected_fields(self, practice_mode: PracticeMode) -> list[str]:
        """! @brief Return the expected JSON keys for the active practice mode."""
        if practice_mode == "free_conversation":
            return ["reply", "follow_up", "light_correction"]
        if practice_mode == "vocabulary_practice":
            return ["tutor_says"]
        if practice_mode == "pronunciation_correction":
            return ["you_said", "correct_version", "explanation", "tutor_says", "repeat_prompt", "mistake_type"]
        return ["you_said", "correct_version", "explanation", "tutor_says", "repeat_prompt", "mistake_type"]

    def _build_correction_feedback(
        self,
        transcript: str,
        cefr_level: CEFRLevel,
        practice_mode: PracticeMode,
    ) -> CorrectionFeedback:
        """! @brief Run correction-mode inference and build a validated response."""
        prompt = self._build_prompt(transcript, cefr_level, practice_mode)
        if self.use_ollama:
            raw_text = self._generate_json_with_ollama(prompt)
        else:
            llm = self._load_model()
            stop_tokens = ["<|im_end|>"]
            if self._model_family() != "qwen":
                stop_tokens = ["\nUser:", "\nSystem:"]
            output = llm(
                prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                top_p=self.top_p,
                repeat_penalty=self.repeat_penalty,
                stop=stop_tokens,
            )
            raw_text = output["choices"][0]["text"]

        parsed = self._parse_response(raw_text, self._expected_fields(practice_mode))
        parsed = self._apply_correction_policy(parsed, transcript, cefr_level)

        # Update memory with the spoken line
        spoken = parsed.get("tutor_says", "")
        self._memory.append({"learner": transcript, "tutor": spoken})

        return CorrectionFeedback(
            you_said=parsed.get("you_said", transcript),
            correct_version=parsed.get("correct_version", transcript),
            explanation=parsed.get("explanation", ""),
            explanation_en=parsed.get("explanation_en", ""),
            tutor_says=spoken or "Tut mir leid, ich habe das nicht verstanden.",
            tutor_says_en=parsed.get("tutor_says_en", ""),
            repeat_prompt=parsed.get("repeat_prompt", ""),
            repeat_prompt_en=parsed.get("repeat_prompt_en", ""),
            cefr_level=cefr_level,
            mistake_type=parsed.get("mistake_type", "general_correction"),
        )

    def _build_conversation_feedback(
        self,
        transcript: str,
        cefr_level: CEFRLevel,
    ) -> ConversationFeedback:
        """! @brief Run conversation-mode inference and build a validated response."""
        prompt = self._build_conversation_prompt(
            transcript, cefr_level, self._memory_block()
        )
        if self.use_ollama:
            raw_text = self._generate_json_with_ollama(prompt)
        else:
            llm = self._load_model()
            stop_tokens = ["<|im_end|>"]
            if self._model_family() != "qwen":
                stop_tokens = ["\nUser:", "\nSystem:"]
            output = llm(
                prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                top_p=self.top_p,
                repeat_penalty=self.repeat_penalty,
                stop=stop_tokens,
            )
            raw_text = output["choices"][0]["text"]

        parsed = self._parse_response(raw_text, ["reply", "reply_en", "follow_up", "light_correction", "light_correction_en"])
        parsed = self._apply_conversation_policy(parsed, transcript, cefr_level)

        spoken = parsed.get("reply", "")
        self._memory.append({"learner": transcript, "tutor": spoken})

        return ConversationFeedback(
            reply=spoken or "Tut mir leid, ich habe das nicht verstanden.",
            reply_en=parsed.get("reply_en", ""),
            follow_up=parsed.get("follow_up", ""),
            light_correction=parsed.get("light_correction", ""),
            light_correction_en=parsed.get("light_correction_en", ""),
            cefr_level=cefr_level,
        )

    def _build_vocab_feedback(
        self,
        transcript: str,
        cefr_level: CEFRLevel,
    ) -> VocabFeedback:
        """! @brief Run vocabulary-mode inference and build a validated response."""
        prompt = self._build_vocab_prompt(transcript, cefr_level, self._memory_block())
        if self.use_ollama:
            raw_text = self._generate_json_with_ollama(prompt)
        else:
            llm = self._load_model()
            stop_tokens = ["<|im_end|>"]
            if self._model_family() != "qwen":
                stop_tokens = ["\nUser:", "\nSystem:"]
            output = llm(
                prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                top_p=self.top_p,
                repeat_penalty=self.repeat_penalty,
                stop=stop_tokens,
            )
            raw_text = output["choices"][0]["text"]

        parsed = self._parse_response(raw_text, ["tutor_says"])
        parsed = self._apply_vocab_policy(parsed, transcript, cefr_level)

        spoken = parsed.get("tutor_says", "")
        self._memory.append({"learner": transcript, "tutor": spoken})

        return VocabFeedback(
            tutor_says=spoken or "Gut gemacht!",
            cefr_level=cefr_level,
        )

    def generate_feedback(
        self,
        transcript: str,
        cefr_level: CEFRLevel,
        practice_mode: PracticeMode,
    ) -> TutorFeedback:
        """Generate tutor feedback using the local LLM.

        Dispatches to a per-mode builder. Each mode returns a different
        Pydantic model:
          - free_conversation       -> ConversationFeedback (light)
          - pronunciation_correction -> CorrectionFeedback (rich)
          - vocabulary_practice     -> VocabFeedback (minimal)
        """
        try:
            if practice_mode == "free_conversation":
                return self._build_conversation_feedback(transcript, cefr_level)
            if practice_mode == "vocabulary_practice":
                return self._build_vocab_feedback(transcript, cefr_level)
            return self._build_correction_feedback(transcript, cefr_level, practice_mode)
        except FileNotFoundError:
            # Model not downloaded - return a friendly correction-shaped error.
            return CorrectionFeedback(
                you_said=transcript,
                correct_version=transcript,
                explanation="Model not found. Please download a GGUF model.",
                tutor_says="Bitte laden Sie zuerst das GGUF-Modell herunter.",
                repeat_prompt="",
                cefr_level=cefr_level,
                mistake_type="none_detected",
            )
        except Exception as e:
            # General error - return a correction-shaped error so the
            # frontend always has a string to speak. The mode field
            # tells the frontend which mode the error belongs to.
            if practice_mode == "free_conversation":
                return ConversationFeedback(
                    reply="Entschuldigung, es gab einen Fehler. Versuchen Sie es noch einmal.",
                    follow_up="",
                    light_correction="",
                    cefr_level=cefr_level,
                )
            if practice_mode == "vocabulary_practice":
                return VocabFeedback(
                    tutor_says="Entschuldigung, es gab einen Fehler. Versuchen Sie es noch einmal.",
                    cefr_level=cefr_level,
                )
            return CorrectionFeedback(
                you_said=transcript,
                correct_version=transcript,
                explanation=f"LLM error: {e}",
                tutor_says="Entschuldigung, es gab einen Fehler. Versuchen Sie es noch einmal.",
                repeat_prompt="",
                cefr_level=cefr_level,
                mistake_type="none_detected",
            )

    @property
    def runtime_note(self) -> str:
        """! @brief Return a short description of the currently active LLM runtime."""
        if self.use_ollama:
            return f"Running Ollama model '{self.ollama_model}' via {self.ollama_url}"
        model_file = Path(self.model_path)
        if model_file.exists():
            return f"Running llama.cpp with {self.model_path}"
        return f"Model not found at {self.model_path}. Download a Qwen2.5-7B-Instruct GGUF file."
