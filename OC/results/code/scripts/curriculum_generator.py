#!/usr/bin/env python3
"""
LocalLingo - Curriculum Structure Generator
============================================
Creates a structured curriculum for German A1-B1 learning based on
CEFR (Common European Framework of Reference) standards.

This curriculum is original content designed for LocalLingo,
organized to match standard German learning progressions.

Usage:
    python scripts/curriculum_generator.py
    python scripts/curriculum_generator.py --output data/lessons/curriculum.json
"""

import json
import argparse
from pathlib import Path
from datetime import datetime

# ============================================================
# CURRICULUM DEFINITION
# ============================================================

CURRICULUM = {
    "version": "1.0",
    "created": datetime.now().isoformat(),
    "source": "LocalLingo Original (CEFR-aligned)",
    "levels": {
        "A1": {
            "name": "Beginner",
            "description": "Basic German for everyday situations",
            "total_chapters": 19,
            "chapters": [
                {
                    "id": "a1-01",
                    "title": "Nouns & Verbs Basics",
                    "topics": [
                        "noun genders (der/die/das)",
                        "basic verbs",
                        "present tense intro",
                    ],
                    "vocabulary_themes": ["common objects", "daily actions"],
                    "grammar_focus": ["noun gender", "verb infinitives"],
                },
                {
                    "id": "a1-02",
                    "title": "Greetings & Introductions",
                    "topics": [
                        "formal/informal greetings",
                        "introducing yourself",
                        "asking names",
                    ],
                    "vocabulary_themes": ["greetings", "personal information"],
                    "grammar_focus": ["Sie vs du", "basic questions"],
                },
                {
                    "id": "a1-03",
                    "title": "Numbers & Counting",
                    "topics": ["numbers 1-100", "counting", "phone numbers"],
                    "vocabulary_themes": ["numbers", "age", "quantities"],
                    "grammar_focus": ["cardinal numbers", "ordinal numbers"],
                },
                {
                    "id": "a1-04",
                    "title": "The Verb 'sein' (to be)",
                    "topics": [
                        "conjugation of sein",
                        "describing states",
                        "nationality",
                    ],
                    "vocabulary_themes": ["countries", "nationalities", "professions"],
                    "grammar_focus": ["sein conjugation", "predicative adjectives"],
                },
                {
                    "id": "a1-05",
                    "title": "The Verb 'haben' (to have)",
                    "topics": ["conjugation of haben", "possessions", "family"],
                    "vocabulary_themes": ["family members", "possessions"],
                    "grammar_focus": ["haben conjugation", "accusative intro"],
                },
                {
                    "id": "a1-06",
                    "title": "Articles (Definite & Indefinite)",
                    "topics": ["der/die/das", "ein/eine", "kein/keine"],
                    "vocabulary_themes": ["classroom objects", "furniture"],
                    "grammar_focus": [
                        "definite articles",
                        "indefinite articles",
                        "negation",
                    ],
                },
                {
                    "id": "a1-07",
                    "title": "Present Tense Regular Verbs",
                    "topics": [
                        "verb conjugation patterns",
                        "regular verbs",
                        "sentence structure",
                    ],
                    "vocabulary_themes": ["daily activities", "hobbies"],
                    "grammar_focus": ["present tense endings", "verb stems"],
                },
                {
                    "id": "a1-08",
                    "title": "Present Tense Irregular Verbs",
                    "topics": ["stem-changing verbs", "common irregular verbs"],
                    "vocabulary_themes": ["reading", "sleeping", "eating"],
                    "grammar_focus": ["stem vowel changes", "irregular patterns"],
                },
                {
                    "id": "a1-09",
                    "title": "Accusative Case",
                    "topics": [
                        "direct objects",
                        "accusative articles",
                        "accusative pronouns",
                    ],
                    "vocabulary_themes": ["food & drinks", "shopping"],
                    "grammar_focus": ["accusative case", "den/einen"],
                },
                {
                    "id": "a1-10",
                    "title": "Dative Case",
                    "topics": [
                        "indirect objects",
                        "dative articles",
                        "dative pronouns",
                    ],
                    "vocabulary_themes": ["giving gifts", "helping others"],
                    "grammar_focus": ["dative case", "dem/einem/der/einer"],
                },
                {
                    "id": "a1-11",
                    "title": "Prepositions with Accusative",
                    "topics": ["durch, für, gegen, ohne, um", "direction"],
                    "vocabulary_themes": ["directions", "movement"],
                    "grammar_focus": ["accusative prepositions"],
                },
                {
                    "id": "a1-12",
                    "title": "Prepositions with Dative",
                    "topics": ["aus, bei, mit, nach, seit, von, zu", "location"],
                    "vocabulary_themes": ["places", "transportation"],
                    "grammar_focus": ["dative prepositions"],
                },
                {
                    "id": "a1-13",
                    "title": "Time & Daily Routine",
                    "topics": ["telling time", "days of week", "daily schedule"],
                    "vocabulary_themes": ["time expressions", "daily routine"],
                    "grammar_focus": ["time expressions", "separable verbs intro"],
                },
                {
                    "id": "a1-14",
                    "title": "Separable Verbs",
                    "topics": [
                        "separable prefixes",
                        "verb placement",
                        "common separable verbs",
                    ],
                    "vocabulary_themes": ["daily activities", "getting ready"],
                    "grammar_focus": ["separable verb structure", "prefix placement"],
                },
                {
                    "id": "a1-15",
                    "title": "Modal Verbs",
                    "topics": ["können, müssen, wollen, dürfen, sollen, mögen"],
                    "vocabulary_themes": ["abilities", "obligations", "wishes"],
                    "grammar_focus": ["modal verb conjugation", "infinitive at end"],
                },
                {
                    "id": "a1-16",
                    "title": "Negation",
                    "topics": [
                        "nicht vs kein",
                        "negative sentences",
                        "answering negatively",
                    ],
                    "vocabulary_themes": ["expressing disagreement"],
                    "grammar_focus": ["nicht placement", "kein usage"],
                },
                {
                    "id": "a1-17",
                    "title": "Questions",
                    "topics": ["yes/no questions", "W-questions", "question words"],
                    "vocabulary_themes": ["asking for information"],
                    "grammar_focus": [
                        "question formation",
                        "wer/was/wo/wann/warum/wie",
                    ],
                },
                {
                    "id": "a1-18",
                    "title": "Possessive Pronouns",
                    "topics": ["mein/dein/sein/ihr", "possessive agreements"],
                    "vocabulary_themes": ["belongings", "relationships"],
                    "grammar_focus": ["possessive pronouns", "case agreement"],
                },
                {
                    "id": "a1-19",
                    "title": "Conjunctions",
                    "topics": ["und, aber, oder, denn", "connecting sentences"],
                    "vocabulary_themes": ["expressing opinions", "making choices"],
                    "grammar_focus": ["coordinating conjunctions", "word order"],
                },
            ],
        },
        "A2": {
            "name": "Elementary",
            "description": "Expanding vocabulary and grammar for more complex situations",
            "total_chapters": 16,
            "chapters": [
                {
                    "id": "a2-01",
                    "title": "Future Tense (Futur I)",
                    "topics": ["werden + infinitive", "expressing future plans"],
                    "vocabulary_themes": ["plans", "predictions", "weather"],
                    "grammar_focus": ["Futur I formation", "werden conjugation"],
                },
                {
                    "id": "a2-02",
                    "title": "Perfect Tense (Perfekt)",
                    "topics": ["haben/sein + past participle", "regular participles"],
                    "vocabulary_themes": ["past activities", "experiences"],
                    "grammar_focus": ["Perfekt formation", "past participles"],
                },
                {
                    "id": "a2-03",
                    "title": "Perfect with Irregular Verbs",
                    "topics": ["irregular past participles", "sein vs haben"],
                    "vocabulary_themes": ["travel experiences", "life events"],
                    "grammar_focus": ["irregular participles", "auxiliary selection"],
                },
                {
                    "id": "a2-04",
                    "title": "Simple Past (Präteritum)",
                    "topics": ["narrative past", "sein/haben in Präteritum"],
                    "vocabulary_themes": ["storytelling", "news"],
                    "grammar_focus": ["Präteritum formation", "war/hatte"],
                },
                {
                    "id": "a2-05",
                    "title": "Reflexive Verbs",
                    "topics": ["reflexive pronouns", "reflexive verb usage"],
                    "vocabulary_themes": ["personal care", "emotions"],
                    "grammar_focus": [
                        "reflexive pronouns (mich/mir)",
                        "reflexive verb patterns",
                    ],
                },
                {
                    "id": "a2-06",
                    "title": "Two-Way Prepositions",
                    "topics": [
                        "an, auf, hinter, in, neben, über, unter, vor, zwischen"
                    ],
                    "vocabulary_themes": ["locations", "directions"],
                    "grammar_focus": ["Wechselpräpositionen", "accusative vs dative"],
                },
                {
                    "id": "a2-07",
                    "title": "Genitive Case",
                    "topics": [
                        "possession",
                        "genitive articles",
                        "genitive prepositions",
                    ],
                    "vocabulary_themes": ["ownership", "descriptions"],
                    "grammar_focus": ["genitive case", "des/der/eines/einer"],
                },
                {
                    "id": "a2-08",
                    "title": "Adjective Endings",
                    "topics": ["adjective declension", "attributive adjectives"],
                    "vocabulary_themes": ["describing people", "describing things"],
                    "grammar_focus": ["adjective endings after articles"],
                },
                {
                    "id": "a2-09",
                    "title": "Comparative & Superlative",
                    "topics": ["comparing things", "irregular comparatives"],
                    "vocabulary_themes": ["preferences", "rankings"],
                    "grammar_focus": ["comparative (-er)", "superlative (-sten)"],
                },
                {
                    "id": "a2-10",
                    "title": "Subordinate Clauses (weil, dass, wenn)",
                    "topics": [
                        "verb position in subordinate clauses",
                        "common conjunctions",
                    ],
                    "vocabulary_themes": [
                        "explaining reasons",
                        "expressing conditions",
                    ],
                    "grammar_focus": [
                        "subordinating conjunctions",
                        "verb-final position",
                    ],
                },
                {
                    "id": "a2-11",
                    "title": "Relative Clauses",
                    "topics": ["relative pronouns", "describing nouns with clauses"],
                    "vocabulary_themes": ["detailed descriptions"],
                    "grammar_focus": ["relative pronouns", "relative clause structure"],
                },
                {
                    "id": "a2-12",
                    "title": "Indirect Questions",
                    "topics": ["embedded questions", "ob-clauses"],
                    "vocabulary_themes": ["asking politely", "wondering"],
                    "grammar_focus": ["indirect question formation", "word order"],
                },
                {
                    "id": "a2-13",
                    "title": "Passive Voice (Introduction)",
                    "topics": ["werden + past participle", "passive in present"],
                    "vocabulary_themes": ["processes", "instructions"],
                    "grammar_focus": ["passive formation", "agent with von"],
                },
                {
                    "id": "a2-14",
                    "title": "Konjunktiv II (Conditional)",
                    "topics": ["würde + infinitive", "polite requests"],
                    "vocabulary_themes": ["wishes", "hypotheticals"],
                    "grammar_focus": ["Konjunktiv II formation", "würde-form"],
                },
                {
                    "id": "a2-15",
                    "title": "Verbs with Prepositions",
                    "topics": [
                        "fixed preposition combinations",
                        "prepositional objects",
                    ],
                    "vocabulary_themes": ["waiting for", "thinking about"],
                    "grammar_focus": [
                        "verb + preposition combos",
                        "wo(r)- and da(r)- compounds",
                    ],
                },
                {
                    "id": "a2-16",
                    "title": "Review & Consolidation",
                    "topics": ["comprehensive review", "mixed exercises"],
                    "vocabulary_themes": ["all previous themes"],
                    "grammar_focus": ["all A2 grammar points"],
                },
            ],
        },
        "B1": {
            "name": "Intermediate",
            "description": "Advanced grammar and complex sentence structures for fluent communication",
            "total_chapters": 13,
            "chapters": [
                {
                    "id": "b1-01",
                    "title": "German Passive",
                    "topics": [
                        "active vs passive",
                        "processual passive",
                        "statual passive",
                    ],
                    "vocabulary_themes": ["processes", "descriptions", "news"],
                    "grammar_focus": [
                        "Vorgangspassiv",
                        "Zustandspassiv",
                        "werden vs sein",
                    ],
                },
                {
                    "id": "b1-02",
                    "title": "Infinitive Sentences",
                    "topics": [
                        "zu + infinitive",
                        "infinitive clauses",
                        "um...zu constructions",
                    ],
                    "vocabulary_themes": ["goals", "purposes", "intentions"],
                    "grammar_focus": ["Infinitivsätze", "zu-Infinitiv placement"],
                },
                {
                    "id": "b1-03",
                    "title": "Participle Forms",
                    "topics": [
                        "Partizip I",
                        "Partizip II as adjective",
                        "extended attributes",
                    ],
                    "vocabulary_themes": ["descriptions", "formal writing"],
                    "grammar_focus": ["present participle", "past participle usage"],
                },
                {
                    "id": "b1-04",
                    "title": "Prepositional Supplements",
                    "topics": [
                        "verbs with fixed prepositions",
                        "da-compounds",
                        "wo-compounds",
                    ],
                    "vocabulary_themes": ["abstract concepts", "emotions"],
                    "grammar_focus": ["Präpositionalobjekte", "darauf/worauf etc."],
                },
                {
                    "id": "b1-05",
                    "title": "n-Declension",
                    "topics": ["weak masculine nouns", "n-declension patterns"],
                    "vocabulary_themes": ["people", "professions", "animals"],
                    "grammar_focus": [
                        "schwache Maskulina",
                        "den Studenten/dem Studenten",
                    ],
                },
                {
                    "id": "b1-06",
                    "title": "Subordinate Clauses II",
                    "topics": [
                        "conditional clauses",
                        "consecutive clauses",
                        "adversative clauses",
                    ],
                    "vocabulary_themes": ["conditions", "consequences", "contrasts"],
                    "grammar_focus": ["falls/wenn", "sodass", "obwohl/während"],
                },
                {
                    "id": "b1-07",
                    "title": "Indirect Questions (Advanced)",
                    "topics": ["embedded questions", "indirect speech", "reporting"],
                    "vocabulary_themes": ["reporting", "interviews", "journalism"],
                    "grammar_focus": ["ob-Sätze", "W-Fragen indirekt"],
                },
                {
                    "id": "b1-08",
                    "title": "Modalpartikel",
                    "topics": [
                        "doch, ja, mal, eben, halt, eigentlich",
                        "nuancing meaning",
                    ],
                    "vocabulary_themes": ["colloquial speech", "emphasis"],
                    "grammar_focus": ["modal particles usage", "tone and emphasis"],
                },
                {
                    "id": "b1-09",
                    "title": "Relative Clauses (Advanced)",
                    "topics": [
                        "relative clauses with prepositions",
                        "was/wo as relative pronouns",
                    ],
                    "vocabulary_themes": ["complex descriptions"],
                    "grammar_focus": ["mit dem/der", "alles, was...", "dort, wo..."],
                },
                {
                    "id": "b1-10",
                    "title": "Prepositional Supplements II",
                    "topics": [
                        "more verb-preposition combinations",
                        "adjectives with prepositions",
                    ],
                    "vocabulary_themes": ["opinions", "reactions"],
                    "grammar_focus": ["stolz auf", "interessiert an", "zufrieden mit"],
                },
                {
                    "id": "b1-11",
                    "title": "Infinitive Constructions",
                    "topics": ["statt...zu", "ohne...zu", "anstatt/ohne + Infinitiv"],
                    "vocabulary_themes": ["alternatives", "exceptions"],
                    "grammar_focus": [
                        "Infinitivkonstruktionen",
                        "replacement constructions",
                    ],
                },
                {
                    "id": "b1-12",
                    "title": "Subordinate Clauses III",
                    "topics": [
                        "concessive clauses",
                        "final clauses",
                        "obwohl vs trotzdem",
                    ],
                    "vocabulary_themes": ["concessions", "purposes"],
                    "grammar_focus": ["obwohl/obgleich", "damit/um...zu"],
                },
                {
                    "id": "b1-13",
                    "title": "Relative Clauses II (Advanced)",
                    "topics": [
                        "relative clauses with wer/was",
                        "generalizing relatives",
                    ],
                    "vocabulary_themes": ["proverbs", "generalizations"],
                    "grammar_focus": ["Wer...der", "Was...das"],
                },
            ],
        },
    },
    "vocabulary_themes": {
        "everyday_life": ["food & drinks", "clothing", "housing", "daily routine"],
        "social": ["family", "friends", "greetings", "communication"],
        "travel": ["transportation", "directions", "accommodation", "tourism"],
        "work": ["professions", "workplace", "schedules", "meetings"],
        "health": ["body parts", "doctor visits", "feelings", "sports"],
        "shopping": ["stores", "prices", "products", "payment"],
        "leisure": ["hobbies", "entertainment", "culture", "nature"],
    },
}

# ============================================================
# FUNCTIONS
# ============================================================


def generate_curriculum():
    """Generate the full curriculum structure."""
    return CURRICULUM


def save_curriculum(curriculum, output_path):
    """Save curriculum to JSON file."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(curriculum, f, ensure_ascii=False, indent=2)

    print(f"💾 Saved curriculum to: {output_path}")
    return output_path


def print_curriculum_summary(curriculum):
    """Print a summary of the curriculum."""
    print("\n" + "=" * 60)
    print("  LocalLingo German Curriculum Summary")
    print("=" * 60)

    for level_code, level_data in curriculum["levels"].items():
        print(f"\n📚 {level_code}: {level_data['name']}")
        print(f"   {level_data['description']}")
        print(f"   Chapters: {level_data['total_chapters']}")

        print("\n   Topics:")
        for chapter in level_data["chapters"]:
            print(f"   • {chapter['id']}: {chapter['title']}")


def generate_lesson_prompts(curriculum, level="A1"):
    """Generate teaching prompts for each lesson."""
    prompts = []

    level_data = curriculum["levels"].get(level)
    if not level_data:
        return prompts

    for chapter in level_data["chapters"]:
        prompt = {
            "chapter_id": chapter["id"],
            "title": chapter["title"],
            "system_prompt": f"""You are a friendly German tutor teaching {level} level German.
Current lesson: {chapter["title"]}
Topics to cover: {", ".join(chapter["topics"])}
Vocabulary focus: {", ".join(chapter["vocabulary_themes"])}
Grammar focus: {", ".join(chapter["grammar_focus"])}

Teaching style:
- Mix German and English naturally (Pimsleur method)
- Start with simple examples, then build complexity
- Encourage repetition and practice
- Give gentle corrections when the student makes mistakes
- Keep responses concise (2-3 sentences when practicing)
""",
            "intro_prompt": f"Today we'll learn about {chapter['title']}. {chapter['topics'][0].capitalize()} is an important part of German!",
            "practice_prompts": [
                f"Let's practice {topic}. Can you try?"
                for topic in chapter["topics"][:2]
            ],
        }
        prompts.append(prompt)

    return prompts


# ============================================================
# MAIN
# ============================================================


def main():
    parser = argparse.ArgumentParser(
        description="Generate LocalLingo German curriculum"
    )
    parser.add_argument(
        "--output",
        "-o",
        default="data/lessons/curriculum.json",
        help="Output file path",
    )
    parser.add_argument(
        "--prompts", action="store_true", help="Also generate teaching prompts"
    )

    args = parser.parse_args()

    print("""
    ╔═══════════════════════════════════════════════════════╗
    ║   LocalLingo - Curriculum Generator                   ║
    ╚═══════════════════════════════════════════════════════╝
    """)

    # Generate curriculum
    curriculum = generate_curriculum()

    # Print summary
    print_curriculum_summary(curriculum)

    # Save to file
    script_dir = Path(__file__).parent.parent
    output_path = script_dir / args.output
    save_curriculum(curriculum, output_path)

    # Generate prompts if requested
    if args.prompts:
        prompts_a1 = generate_lesson_prompts(curriculum, "A1")
        prompts_a2 = generate_lesson_prompts(curriculum, "A2")
        prompts_b1 = generate_lesson_prompts(curriculum, "B1")

        prompts_output = {"A1": prompts_a1, "A2": prompts_a2, "B1": prompts_b1}

        prompts_path = output_path.parent / "lesson_prompts.json"
        save_curriculum(prompts_output, prompts_path)

    print("\n✅ Curriculum generation complete!")
    print(f"\n   A1 Chapters: {len(curriculum['levels']['A1']['chapters'])}")
    print(f"   A2 Chapters: {len(curriculum['levels']['A2']['chapters'])}")
    print(f"   B1 Chapters: {len(curriculum['levels']['B1']['chapters'])}")
    total = (
        len(curriculum["levels"]["A1"]["chapters"])
        + len(curriculum["levels"]["A2"]["chapters"])
        + len(curriculum["levels"]["B1"]["chapters"])
    )
    print(f"   Total: {total} chapters")


if __name__ == "__main__":
    main()
