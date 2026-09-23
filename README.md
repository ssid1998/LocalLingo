# LocalLingo - Local German Voice Tutor

![LocalLingo animated orb banner](./banner.gif)

LocalLingo is a local German voice tutor for A1 to B1 learners. The prototype combines speech input, structured correction feedback, vocabulary practice, spoken tutor responses, and local progress storage in one browser-based application.

The final runtime stack is:

| Layer | Runtime | Purpose |
| --- | --- | --- |
| ASR | MLX Whisper | Local speech-to-text transcription |
| LLM | OpenEuroLLM via Ollama | Conversation and structured correction feedback |
| TTS | Chatterbox | Local German tutor voice output |
| Storage | SQLite | Sessions, conversation turns, repeat attempts, and progress |
| UI | FastAPI plus static HTML/CSS/JavaScript | Local browser application |

The implementation is local-first after setup. Internet access may still be needed for package installation, model downloads, or literature/source research.

## Current Architecture

![LocalLingo Architecture](report/Images/Methodology/Architecture.png)

Frontend:

- static UI in `Code/frontend/` using HTML, CSS, and JavaScript
- voice/orb interaction, transcript display, tutor feedback, subtitles, and audio playback
- mode-specific views for Conversation, Correction, and Vocabulary

Backend:

- FastAPI app in `Code/backend/app/`
- service modules for ASR, LLM tutoring, TTS, dictionary lookup, and database persistence
- local SQLite database in `Code/data/progress.sqlite3`

## Product Modes

- **Conversation**: short German speaking practice with lightweight tutor guidance and follow-up prompts.
- **Correction**: structured correction feedback with learner sentence, corrected sentence, explanation, tutor reply, and repeat prompt.
- **Vocabulary**: local vocabulary practice using JSON resources for A1, A2, and B1 word sets.

## Run Locally

Clone the repository and enter the project folder:

```bash
git clone https://github.com/ssid1998/LocalLingo.git
cd LocalLingo
```

Then start the project:

### Start

```bash
./start.sh
```

### Stop

```bash
./stop.sh
```

After starting the backend, open the app in the browser at `http://localhost:8000`.

## Methodology

![KDD Methodology](report/Images/Methodology/KddOverview.png)

The project is documented with a KDD-style framing for the tutor workflow: learner input, preprocessing, prompt transformation, ASR/LLM/TTS inference, and evaluation/monitoring. This describes the implemented application pipeline and its documentation structure.

## Project Structure

```text
LocalLingo
│
├── README.md
├── start.sh
├── stop.sh
├── banner.gif
│
├── Code
│   ├── backend
│   │   └── app
│   │       ├── db.py
│   │       ├── main.py
│   │       ├── schemas.py
│   │       └── services
│   ├── data
│   │   ├── de_en_core_dict.json
│   │   └── vocab_a1_a2_b1_seed.json
│   ├── eval
│   │   ├── a1_a2_correction_eval_set.json
│   │   ├── llm_eval_results.json
│   │   └── run_a1_a2_eval.py
│   ├── frontend
│   │   ├── app.js
│   │   ├── index.html
│   │   └── styles.css
│   ├── models
│   │   └── tts
│   ├── scripts
│   │   ├── enrich_vocab_usage.py
│   │   ├── enrich_vocab_usage_en.py
│   │   └── eval_llm_models.py
│   └── requirements.txt
│
├── report
│   ├── LocalLingoReport.tex
│   ├── LocalLingoReport.pdf
│   ├── Contents
│   ├── General
│   ├── Images
│   └── tikz
│
├── Manual
│   ├── LocalLingoManual.tex
│   ├── LocalLingoManual.pdf
│   ├── Chapters
│   ├── Figures
│   └── General
│
├── Poster
│   ├── tikzposter.tex
│   ├── tikzposter.pdf
│   └── images
│
├── Presentations
│   ├── DemoPresentation
│   ├── LiteratureReview
│   └── assets
│
```

## Deliverables

- Report: `report/LocalLingoReport.pdf`
- Manual: `Manual/LocalLingoManual.pdf`
- Poster: `Poster/tikzposter.pdf`
- Demo presentation: `Presentations/DemoPresentation/LocalLingo_DemoPresentation.pdf`
- Literature review presentation: `Presentations/LiteratureReview/LiteratureReview.pdf`
