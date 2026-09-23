# LocalLingo Mode UI Blueprint

## Purpose

This document translates the confirmed mode decisions into concrete UI behavior.

---

## Shared UI Architecture

## Default idle layout

- orb centered
- minimal controls visible
- mode selector visible
- CEFR selector visible

## Active session layout

When a mode interaction begins:

- orb shifts to the left
- right-side panel opens
- all learner recognized text appears on the right
- all tutor replies, corrections, and prompts appear on the right
- audio playback icons appear inside the same panel where relevant

## Shared right-side panel rules

- session-only history
- scrollable panel
- voice-first input, text-visible output
- distinct user vs tutor visual styling

---

## Mode 1 — Free Conversation

## Layout

- left: orb
- right: chat timeline

## Right panel contents

- user speech transcript bubbles
- tutor reply bubbles
- optional light correction bubble beneath or after tutor turn
- audio replay icons for tutor messages

## Interaction behavior

- natural ongoing thread
- moderate correction
- tutor follow-up question keeps conversation moving

---

## Mode 2 — Sentence Correction

## Layout

- left: orb
- right: structured correction thread

## Right panel contents

- user English-intent transcript bubble
- user German-attempt transcript bubble
- tutor correction bubble
- corrected sentence bubble/card within same panel
- explanation bubble
- repeat prompt playback/retry area

## Interaction behavior

- one sentence at a time
- always ends with repeat/retry

---

## Mode 3 — Vocabulary Practice

## Layout

- left: orb
- right: flashcard + conversation/task area

## Right panel contents

- target word card
- CEFR level
- topic / chapter
- part of speech
- key forms
- usage note
- example sentence
- learner speaking task prompt
- tutor feedback thread

## Interaction behavior

- learner uses target word aloud
- tutor corrects usage and offers stronger example

---

## Mode 4 — Roleplay

## Layout

- left: orb
- right: scenario chat panel

## Right panel contents

- scenario title
- context summary
- active character name
- character/tutor message bubbles
- learner speech bubbles
- correction bubble when tutor interrupts
- audio replay icons

## Voice behavior

- in-character messages use character voices
- tutor corrections/explanations use tutor voice

## Initial scenario list

- restaurant
- shopping
- train station
- doctor
- university
- apartment viewing
- job interview
- café
- airport

---

## Mode 5 — Grammar Mode

## Layout

- left: orb
- right: grammar learning workspace

## Entry flow

1. learner opens Grammar Mode
2. learner is asked what they want to study
3. learner selects level
4. learner selects grammar topic
5. WasDas content for that topic opens on the right

## Right panel contents

- study choice UI
- level selector
- grammar topic selector
- short concept summary
- example sentences
- WasDas embedded/open panel
- learner response thread
- tutor correction and retry thread

## Interaction behavior

- one concept at a time
- guided practice
- retry after correction

---

## Recommended screen-state transitions

## Idle → active

- learner selects mode
- learner starts speaking or confirms study choice
- orb shifts left
- right panel animates in

## Active → turn processing

- ASR transcript appears in user bubble/card
- tutor response placeholder may appear
- tutor reply and audio then appear

## Active → session end

- keep session history until mode exit or reset
- orb can return to center once session is cleared

---

## Implementation note

The right-side panel should be treated as a reusable container with mode-specific subviews:

- `conversation-view`
- `correction-view`
- `vocab-view`
- `roleplay-view`
- `grammar-view`
