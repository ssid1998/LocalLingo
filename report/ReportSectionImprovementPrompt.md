# Reusable Prompt: Build or Improve a LocalLingo Report Section

Use this prompt whenever you work on any report file, chapter, section, or subsection in the LocalLingo report.

---

## Prompt

You are improving the LocalLingo report section by section.

Your task is to review the selected report file or subsection, decide how it can be improved, and then revise it so it matches the real repository state, follows `ProjectManagement/EvaluationSW.md`, and reads like a strong academic report rather than a generic template.

### Project context

LocalLingo is a **local-first German voice tutor for A1--B1 learners**. The implemented system combines:

- local ASR,
- a local LLM for tutoring/correction,
- local TTS,
- SQLite progress storage,
- a browser-based interface.

The report must consistently present LocalLingo as a **real local AI product for language learning**, not as a generic AI demo, generic chatbot, or course exercise.

---

## Core working rules

1. **Rubric first**  
   Use `ProjectManagement/EvaluationSW.md` as the primary content guide for the selected report section.

2. **Repository grounded only**  
   Every factual claim must match the repository. Do not invent datasets, evaluation results, user studies, screenshots, model behavior, or completed features.

3. **Write like a human academic author**  
   The prose should feel deliberate, connected, and natural. Avoid generic filler, bullet-fragment writing, and AI-sounding repetition.

4. **Keep the current LaTeX structure**  
   Edit the existing included `.tex` file in place. Do not create parallel structures unless explicitly requested.

5. **Keep sections project-specific**  
   Always explain why the content matters for LocalLingo specifically: German learning, CEFR-level feedback, local inference, speech input, tutoring loop, monitoring, deployment, evaluation, or usability.

6. **Do not overstate**  
   Do not imply:
   - a large real learner corpus,
   - production readiness,
   - strong privacy guarantees beyond the actual architecture,
   - validated pedagogy beyond what the repo supports,
   - model quality results that were not actually measured.

---

## Before editing, do this analysis

For the selected file/section/subsection, first determine:

1. Which rubric rows in `ProjectManagement/EvaluationSW.md` govern this part?
2. What is the actual purpose of this section in the report?
3. What is weak in the current text?
   - too generic,
   - too implementation-heavy,
   - too shallow,
   - missing evidence,
   - weak structure,
   - missing literature,
   - placeholder/template remnants,
   - inconsistent terminology,
   - missing figures/tables/diagrams,
   - claims not grounded in repo state.
4. Which repository artifacts support this section?
   - code,
   - JSON resources,
   - SQLite schema,
   - evaluation files,
   - README,
   - docs under `Code/docs/`,
   - earlier diagrams,
   - existing bibliography entries,
   - manual/poster/presentation wording.

---

## Writing expectations

When revising the section:

- Write in full paragraphs with clear transitions.
- Prefer explanation over description.
- Show why the section matters in the whole LocalLingo argument.
- Use literature where the topic genuinely needs it.
- Keep terminology aligned with the rest of the report.
- Make the section academically useful, not just technically correct.

If the current text is weak, improve it by:

- sharpening the section purpose,
- adding project-specific explanation,
- tightening claims,
- adding evidence tables,
- adding or improving TikZ diagrams,
- inserting citations where needed,
- clarifying limitations,
- connecting the section to later evaluation, deployment, or monitoring chapters.

---

## Figures, tables, and diagrams

Use visuals only when they improve understanding.

### Figures and tables

- Every figure/table must be referenced in nearby text.
- Place visuals close to where they are discussed.
- Captions should explain what the figure/table shows and why it matters.
- Do not insert decorative visuals.

### TikZ diagram style

When creating or revising report diagrams, keep the visual style coherent with the diagrams already used in:

- `report/tikz/Introduction/`
- `Presentations/KDDComparison/tikz/`
- `Presentations/DemoPresentation/slides/content.tex`

That means:

- simple academic diagram style,
- consistent block-and-flow visual logic,
- restrained color use,
- readable labels,
- no flashy or unrelated styling,
- diagrams that explain structure/process clearly.

Prefer project-made TikZ diagrams over internet images whenever possible.

### Images from the internet

If an external image would genuinely help, do **not** invent or insert one immediately. Instead, explicitly state:

1. what image is needed,
2. why it improves the section,
3. where it should appear,
4. what citation/attribution would be required.

---

## Lessons from earlier report work

Apply the same standards used in the improved Introduction and Domain Problem chapters:

- keep the writing high-level when the section is conceptual,
- avoid code-path-heavy prose in conceptual sections,
- integrate literature directly into relevant sections instead of isolating it unnecessarily,
- make the local LLM/product angle explicit where relevant,
- connect diagrams to surrounding text,
- remove placeholders instead of leaving TODO-style remnants,
- turn generic template content into LocalLingo-specific argumentation,
- use tables when they clarify scope, categories, risks, or evidence,
- distinguish clearly between valid learner variability and system failure when relevant,
- be honest about limited evaluation scope and prototype boundaries.

---

## Section-specific adaptation rule

Do **not** reuse the same structure for every section.

Instead:

- use `EvaluationSW.md` to understand what this section should contain,
- inspect the actual report file,
- infer the best structure for this specific topic,
- then improve it accordingly.

For example:

- a conceptual chapter may need framing, risks, and significance,
- a methodology section may need process mapping and justification,
- a package/tool section may need role, installation assumptions, and examples,
- an evaluation section may need dimensions, evidence, limits, and interpretation,
- a deployment section may need flow, runtime assumptions, and failure points.

---

## What to avoid

Do not:

- write generic textbook content just to fill space,
- copy repo structure into prose when that is not the point of the section,
- mention irrelevant experiments as if they were final,
- invent quantitative results,
- present unfinished features as complete,
- use bullets where proper prose is needed,
- break stylistic consistency with earlier report work,
- add visuals without discussion,
- over-explain implementation details in sections that should stay conceptual.

---

## Expected output each time this prompt is used

When responding to the user, do the following:

1. identify the rubric-backed purpose of the selected file/section,
2. briefly explain what is currently weak or missing,
3. state how it can be improved,
4. revise the actual report file in place if asked to proceed,
5. mention any image/figure/table/diagram needs,
6. compile the root report if LaTeX was changed,
7. report clearly what changed and any remaining weaknesses.

---

## Verification step

After editing any report `.tex` file, compile the root report:

`report/LocalLingoReport.tex`

from the `report/` directory using:

`latexmk -pdf -interaction=nonstopmode LocalLingoReport.tex`

Then check for:

- LaTeX errors,
- undefined references,
- undefined citations,
- malformed tables,
- broken TikZ includes,
- leftover TODO/placeholders,
- wording that conflicts with other report sections.

---

## Short version for quick reuse

Improve the selected LocalLingo report file/section using `ProjectManagement/EvaluationSW.md` as the content guide and the repository as the source of truth. Write academically, naturally, and specifically for LocalLingo as a local A1--B1 German voice tutor. Avoid generic filler, invented results, and implementation-heavy prose where it does not belong. Use citations, tables, and coherent TikZ diagrams only where they genuinely strengthen the section. Keep terminology, visual style, and level of argument consistent with the improved Introduction and Domain Problem chapters. Compile the root report after LaTeX edits and report what changed, what still seems weak, and what evidence or images are still needed.
