"""!
@file enrich_vocab_usage.py
@brief Generate German usage sentences for the vocabulary seed file.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VOCAB_PATH = ROOT / "data" / "vocab_a1_a2_b1_seed.json"


def clean_headword(value: str) -> str:
    """! @brief Normalize the German headword text stored in the seed file."""
    return re.sub(r"\s+", " ", value.replace("|", "")).strip()


def bare_noun(value: str) -> str:
    """! @brief Remove leading article markers from a noun headword."""
    return re.sub(r"^(der/die|der|die|das)\s+", "", value).strip()


def meaning(value: str) -> str:
    """! @brief Normalize an English meaning string for rule matching."""
    return re.sub(r"\([^)]*\)", "", value or "").lower().strip()


def article(value: str) -> str:
    """! @brief Extract the leading German article from a noun headword."""
    match = re.match(r"^(der/die|der|die|das)\s+", value)
    return match.group(1) if match else ""


def noun_usage(word: dict) -> str:
    """! @brief Generate a short German example sentence for a noun row."""
    de = clean_headword(word["de"])
    noun = bare_noun(de)
    en = meaning(word.get("en", ""))
    theme = meaning(word.get("theme", ""))
    art = article(de)

    if "station" in en or "bahnhof" in de.lower():
        return f"Wir treffen uns am {noun}."
    if "hotel" in en:
        return f"Wir übernachten in einem {noun}."
    if any(key in en for key in ["ticket", "card", "passport", "document", "receipt"]):
        return f"Ich brauche {de} für die Reise."
    if any(key in en for key in ["bread", "sandwich", "noodle", "sausage", "food", "meal", "cake", "coffee", "tea", "water"]):
        return f"Zum Frühstück gibt es {noun}."
    if any(key in en for key in ["doctor", "medicine", "pharmacy", "hospital", "illness", "pain", "cold", "flu"]):
        return f"Bei Beschwerden gehe ich zur Apotheke oder zum Arzt."
    if any(key in en for key in ["teacher", "pupil", "student", "course", "lesson", "school", "subject", "lecture"]):
        return f"Im Kurs sprechen wir über {noun}."
    if any(key in en for key in ["job", "work", "office", "colleague", "profession", "training", "apprenticeship"]):
        return f"Bei der Arbeit ist {de} wichtig."
    if "traffic problem" in en or "verkehrsproblem" in de.lower():
        return "In der Stadt gibt es heute ein Verkehrsproblem."
    if any(key in en for key in ["apartment", "room", "kitchen", "bathroom", "house", "furniture"]):
        return f"In meiner Wohnung gibt es {de}."
    if any(key in en for key in ["bus", "train", "car", "traffic", "transport", "journey", "trip", "travel", "flight"]):
        return f"Auf der Reise ist {de} wichtig."
    if any(key in en for key in ["city", "street", "place", "entrance", "market", "park"]):
        return f"In der Stadt sehe ich {de}."
    if any(key in en for key in ["friend", "family", "person", "name", "woman", "man", "child"]):
        return f"Ich spreche mit {art or 'der'} {noun}."
    if any(key in en for key in ["problem", "question", "answer", "idea", "decision", "plan"]):
        return f"Wir sprechen heute über {de}."
    if "food" in theme:
        return f"Ich bestelle {de} im Restaurant."
    if "travel" in theme or "mobility" in theme:
        return f"Auf der Reise brauche ich {de}."
    if "work" in theme:
        return f"Bei der Arbeit ist {de} wichtig."
    return f"Wir sprechen über {de}."


def verb_usage(word: dict) -> str:
    """! @brief Generate a short German example sentence for a verb row."""
    de = clean_headword(word["de"])
    en = meaning(word.get("en", ""))

    explicit = {
        "arbeiten": "Ich arbeite heute bis fünf Uhr.",
        "lernen": "Ich lerne jeden Abend Deutsch.",
        "gehen": "Ich gehe morgen zum Bahnhof.",
        "sprechen": "Ich spreche ein bisschen Deutsch.",
        "hören": "Ich höre die neue Nachricht.",
        "lesen": "Ich lese einen kurzen Text.",
        "spielen": "Die Kinder spielen im Park.",
        "kommen": "Ich komme aus Indien.",
        "wohnen": "Ich wohne in einer kleinen Wohnung.",
        "reagieren": "Ich reagiere schnell auf deine Nachricht.",
        "prüfen": "Die Lehrerin prüft die Antworten der Schüler.",
        "prufen": "Die Lehrerin prüft die Antworten der Schüler.",
        "übernachten": "Wir übernachten heute in einem kleinen Hotel.",
        "ubernachten": "Wir übernachten heute in einem kleinen Hotel.",
        "bereuen": "Ich bereue meine Entscheidung von gestern.",
        "unterscheiden": "Ich unterscheide zwischen formeller und informeller Sprache.",
    }
    if de in explicit:
        return explicit[de]

    if "stay overnight" in en or "overnight" in en:
        return "Wir übernachten heute in einem Hotel."
    if "check" in en or "test" in en or "examine" in en:
        return "Ich prüfe die Antwort noch einmal."
    if "react" in en:
        return "Ich reagiere ruhig auf die Nachricht."
    if "register" in en or "sign up" in en:
        return "Ich melde mich für den Kurs an."
    if "cancel" in en:
        return "Ich muss den Termin absagen."
    if "choose" in en or "select" in en:
        return "Bitte wählen Sie eine Antwort aus."
    if "suggest" in en:
        return "Ich schlage einen Spaziergang vor."
    if "participate" in en:
        return "Ich nehme am Gespräch teil."
    if "rent" in en:
        return "Wir mieten ein Fahrrad für das Wochenende."
    if "marry" in en:
        return "Sie heiraten im Sommer."
    if "renovate" in en:
        return "Wir renovieren die Küche im April."
    if "organise" in en or "organize" in en:
        return "Sie organisiert ein Treffen mit Freunden."
    if "relax" in en:
        return "Nach der Arbeit entspanne ich mich auf dem Sofa."
    if "camp" in en:
        return "Im Sommer zelten wir am See."
    if "build" in en:
        return "Wir bauen das Zelt vor dem Regen auf."
    if "carry" in en:
        return "Ich trage den Koffer zum Auto."
    if "compare" in en:
        return "Wir vergleichen zwei Angebote."
    if "inherit" in en:
        return "Sie erbt das alte Haus von ihrer Tante."
    if "whisper" in en:
        return "Bitte flüstere im Kino leise."
    if "transport" in en:
        return "Die Firma transportiert die Möbel in die neue Wohnung."
    if "help" in en:
        return "Kannst du mir bitte helfen?"
    if "finish" in en or "complete" in en:
        return "Ich beende die Aufgabe vor dem Abendessen."
    if "call" in en:
        return "Ich rufe dich heute Abend an."
    if "listen" in en:
        return "Die Kinder hören der Geschichte zu."
    if "inform" in en:
        return "Ich informiere mich über den neuen Kurs."
    if "decide" in en:
        return "Wir entscheiden heute, welchen Zug wir nehmen."
    if "regret" in en:
        return "Ich bereue meine Entscheidung von gestern."
    if "distinguish" in en or "differentiate" in en:
        return "Ich unterscheide zwischen zwei Möglichkeiten."
    if "drive up" in en or "increase" in en:
        return "Die hohe Nachfrage treibt die Preise nach oben."
    if "work" in en:
        return "Ich arbeite heute im Büro."
    if "learn" in en:
        return "Ich lerne jeden Tag ein neues Wort."
    if "live" in en:
        return "Wir wohnen seit einem Jahr zusammen."
    if "go" in en:
        return "Ich gehe morgen zum Bahnhof."
    return "Das Verb beschreibt eine konkrete Handlung im Alltag."


def adjective_usage(word: dict) -> str:
    """! @brief Generate a short German example sentence for an adjective row."""
    de = clean_headword(word["de"])
    en = meaning(word.get("en", ""))
    if "reliable" in en:
        return "Mein Kollege ist zuverlässig und kommt immer pünktlich."
    if "important" in en:
        return "Diese Information ist wichtig für mich."
    if "pleasant" in en:
        return "Das Gespräch war sehr angenehm."
    if "dangerous" in en or "poisonous" in en:
        return "Dieser Pilz ist giftig."
    if "relaxing" in en:
        return "Der Urlaub ist sehr entspannend."
    return f"Das ist {de}."


def usage_for(word: dict) -> str:
    """! @brief Dispatch usage generation based on the part of speech."""
    pos = word.get("pos", "")
    if pos == "noun":
        return noun_usage(word)
    if pos == "verb":
        return verb_usage(word)
    return adjective_usage(word)


def main() -> None:
    """! @brief Rewrite the vocabulary seed file with generated usage sentences."""
    data = json.loads(VOCAB_PATH.read_text(encoding="utf-8"))
    for rows in data.values():
        for word in rows:
            word["de"] = clean_headword(word["de"])
            word["usage"] = usage_for(word)
    VOCAB_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
