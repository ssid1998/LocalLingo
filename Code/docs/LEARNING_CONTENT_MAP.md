# LocalLingo Learning Content Map

## Purpose

This document defines which data/content families feed which modes.

---

## CEFR scope

- A1
- A2
- B1

---

## Mode → content mapping

## Free Conversation

Uses:

- CEFR level
- session history
- optional future topic/chapter theme

## Sentence Correction

Uses:

- learner English-intent transcript
- learner German-attempt transcript
- CEFR level
- correction policy

## Vocabulary Practice

Uses:

- A1/A2/B1 word lists
- chapter/topic groupings
- lexical metadata per entry

Recommended metadata fields:

- lemma
- translation
- part_of_speech
- CEFR level
- topic/chapter
- article (for nouns)
- plural (for nouns)
- infinitive (for verbs)
- present forms where needed
- perfect form where needed
- pronoun type / case notes where needed
- example sentence
- usage note

## Roleplay

Uses:

- scenario library
- scenario descriptions
- character definitions
- voice-reference mapping
- CEFR scenario difficulty

## Grammar Mode

Uses:

- WasDas-based grammar concept list
- CEFR mapping A1/A2/B1
- local summaries of concepts
- examples per concept
- exercise prompt templates per concept

---

## Vocabulary organization recommendation

Structure by level and topic/chapter:

```text
A1
  greetings
  family
  food
  shopping

A2
  travel
  university
  apartment
  health

B1
  work
  appointments
  public services
  opinions
```

---

## Roleplay scenario library

Initial set:

- restaurant
- shopping
- train station
- doctor
- university
- apartment viewing
- job interview
- café
- airport

Recommended metadata per scenario:

- scenario_id
- title
- CEFR level(s)
- learner_goal
- character_name
- character_role
- opening_line
- key vocabulary
- success criteria
- voice_reference_id

---

## Grammar topic library

Source direction:

- WasDas A1/A2/B1 concepts

Recommended metadata per concept:

- grammar_topic_id
- CEFR level
- title
- short summary
- key rule
- example sentences
- typical learner mistakes
- retry prompt template
- WasDas URL

---

## Voice reference library

For roleplay and tutor differentiation, maintain a local mapping:

```text
Code/models/tts/chatterbox/refs/
  tutor_default.wav
  waiter.wav
  cashier.wav
  doctor.wav
  professor.wav
  landlord.wav
```

Recommended metadata per voice:

- voice_id
- role
- source
- gender/style notes
- scenario usage
- license/reuse note
