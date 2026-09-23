/**
 * @file app.js
 * @brief Frontend controller for the LocalLingo browser interface.
 *
 * Manages recording, pipeline-state display, subtitle interaction,
 * vocabulary mode, conversation history, and browser-side TTS playback.
 */

// ========================================
// DOM Elements
// ========================================
const assistantStatus = document.querySelector("#assistantStatus");
const recordingStatus = document.querySelector("#recordingStatus");
const settingsToggle = document.querySelector("#settingsToggle");
const themeToggle = document.querySelector("#themeToggle");
const pipelineToggle = document.querySelector("#pipelineToggle");
const settingsPanel = document.querySelector("#settingsPanel");
const cefrLevel = document.querySelector("#cefrLevel");
const practiceMode = document.querySelector("#practiceMode");
const transcriptInput = document.querySelector("#transcript");
const submitTextBtn = document.querySelector("#submitTextBtn");
const mainContent = document.querySelector(".main-content");
const pipelineStatus = document.querySelector("#pipelineStatus");
const pipelineBar = document.querySelector("#pipelineBar");
const pipelineStageText = document.querySelector("#pipelineStageText");
const pipelineTotalTime = document.querySelector("#pipelineTotalTime");
const stepASR = document.querySelector("#stepASR");
const stepLLM = document.querySelector("#stepLLM");
const stepTTS = document.querySelector("#stepTTS");
const pipelineDevInline = document.querySelector("#pipelineDevInline");
const pipelineDevSelect = document.querySelector("#pipelineDevSelect");
const devApplyBtn = document.querySelector("#devApplyBtn");
const devRestartBtn = document.querySelector("#devRestartBtn");
const modeWorkspace = document.querySelector("#modeWorkspace");
const workspaceTitle = document.querySelector("#workspaceTitle");
const workspaceSubtitle = document.querySelector("#workspaceSubtitle");
const grammarTopicMeta = document.querySelector("#grammarTopicMeta");
const chatHistory = document.querySelector("#chatHistory");

// Subtitle element
const subtitle = document.querySelector("#subtitle");
const subtitleEn = document.querySelector("#subtitleEn");
const wordPopover = document.querySelector("#wordPopover");
let subtitleTimeout = null;
let typewriterInterval = null;
let currentAudio = null;
const ttsBlobCache = new Map();
let lastSubtitleContext = ""; // full subtitle text used for click-on-word context
let translationCache = new Map(); // word -> {en, pos, ...}
let activePopoverWord = null;   // currently-shown popover token

// =========================================================
// Subtitle + click-on-word translation
// =========================================================

/**
 * @brief Split subtitle text into whitespace and token runs.
 * @param {string} text Subtitle text to tokenize.
 * @returns {string[]} Ordered tokens for subtitle rendering.
 */
function tokeniseForSubtitle(text) {
  if (!text) return [];
  // Split on whitespace boundaries, keep the whitespace as a token
  const tokens = [];
  const re = /(\s+|[^\s]+)/g;
  let m;
  while ((m = re.exec(text)) !== null) {
    tokens.push(m[0]);
  }
  return tokens;
}

/**
 * @brief Remove wrapping punctuation from a subtitle token.
 * @param {string} token Raw subtitle token.
 * @returns {string} Clean token for word lookup.
 */
function stripTrailingPunct(token) {
  return token.replace(/^[(\["'„“»«]+|[)\]"'“”»».,!?;:]+$/g, "");
}

/**
 * @brief Convert subtitle text into clickable word-span HTML.
 * @param {string} text Subtitle text.
 * @returns {string} HTML string for the subtitle layer.
 */
function buildSubtitleHTML(text) {
  const tokens = tokeniseForSubtitle(text);
  return tokens.map((tok) => {
    if (/^\s+$/.test(tok)) return tok;
    const clean = stripTrailingPunct(tok);
    if (!clean) return escapeHtml(tok);
    return `<span class="word" data-word="${escapeAttr(clean)}" tabindex="0" role="button" aria-label="Translate ${escapeAttr(clean)}">${escapeHtml(tok)}</span>`;
  }).join("");
}

/**
 * @brief Render the active subtitle and optional English helper line.
 * @param {string} text Spoken subtitle text.
 * @param {string} enText Optional English helper subtitle.
 */
function setSubtitle(text, enText) {
  if (!subtitle) return;
  subtitle.innerHTML = buildSubtitleHTML(text || "");
  subtitle.classList.add("visible", "has-words");
  subtitle.classList.remove("typewriter");
  lastSubtitleContext = text || "";

  if (subtitleEn) {
    if (enText && enText.trim()) {
      subtitleEn.textContent = enText;
      subtitleEn.classList.add("visible");
    } else {
      subtitleEn.textContent = "";
      subtitleEn.classList.remove("visible");
    }
  }
}

function appendSubtitleWord(limit) {
  if (!subtitle) return;
  const spans = subtitle.querySelectorAll("span.word");
  if (!spans.length) return;
  // Mark first `limit` spans as active (typewriter reveal).
  for (let i = 0; i < spans.length; i++) {
    if (i < limit) spans[i].classList.add("active");
    else spans[i].classList.remove("active");
  }
}

function markAllSubtitleWordsActive() {
  if (!subtitle) return;
  subtitle.querySelectorAll("span.word").forEach((s) => s.classList.add("active"));
}

function showSubtitleEn(text) {
  if (!subtitleEn) return;
  if (text && text.trim()) {
    subtitleEn.textContent = text;
    subtitleEn.classList.add("visible");
  } else {
    subtitleEn.textContent = "";
    subtitleEn.classList.remove("visible");
  }
}

/**
 * @brief Clear the visible subtitle state and translation popover.
 */
function clearSubtitles() {
  if (subtitle) {
    subtitle.textContent = "";
    subtitle.classList.remove("visible", "typewriter", "has-words");
  }
  if (subtitleEn) {
    subtitleEn.textContent = "";
    subtitleEn.classList.remove("visible");
  }
  lastSubtitleContext = "";
  hideWordPopover();
}

async function fetchWordTranslation(word, context) {
  const key = word.toLowerCase();
  if (translationCache.has(key)) return translationCache.get(key);
  const form = new FormData();
  form.append("word", word);
  if (context) form.append("context", context);
  form.append("cefr_level", cefrLevel.value || "A1");
  const resp = await fetch("/api/translate", { method: "POST", body: form });
  if (!resp.ok) return { en: "(translation failed)", source: "error" };
  const data = await resp.json();
  translationCache.set(key, data);
  return data;
}

/**
 * @brief Show the word-translation popover near the clicked subtitle token.
 * @param {Element} anchor Clicked subtitle element.
 * @param {Object} payload Translation payload from the backend.
 * @param {string} rawWord Visible word form from the subtitle.
 */
function showWordPopover(anchor, payload, rawWord) {
  if (!wordPopover) return;
  activePopoverWord = rawWord;
  const en = (payload && payload.en) || "(no translation)";
  const pos = payload && payload.pos;
  const article = payload && payload.article;
  const plural = payload && payload.plural;
  const source = payload && payload.source;
  const html = `
    <div class="word-popover-word">${escapeHtml(rawWord)}</div>
    <div class="word-popover-en">${escapeHtml(en)}</div>
    ${pos ? `<div class="word-popover-pos">${escapeHtml(pos)}</div>` : ""}
    ${article ? `<div class="word-popover-article">${escapeHtml(article)}</div>` : ""}
    ${plural ? `<div class="word-popover-plural">${escapeHtml(plural)}</div>` : ""}
    <button class="word-popover-replay" type="button" aria-label="Replay pronunciation">${speakerIcon}</button>
    <div class="word-popover-source">${source === "llm" ? "via AI" : source === "error" ? "lookup failed" : ""}</div>
  `;
  wordPopover.innerHTML = html;
  wordPopover.style.display = "flex";

  // Position the popover near the anchor word.
  const rect = anchor.getBoundingClientRect();
  const popRect = wordPopover.getBoundingClientRect();
  const top = rect.bottom + window.scrollY + 8;
  let left = rect.left + window.scrollX - 16;
  // Keep on-screen
  const maxLeft = window.innerWidth - popRect.width - 12;
  if (left > maxLeft) left = Math.max(12, maxLeft);
  if (left < 12) left = 12;
  wordPopover.style.top = `${top}px`;
  wordPopover.style.left = `${left}px`;

  // Replay button: speak just this word
  const replay = wordPopover.querySelector(".word-popover-replay");
  if (replay) {
    replay.addEventListener("click", (e) => {
      e.stopPropagation();
      speak(rawWord, { quality: "fast" });
    });
  }
}

/**
 * @brief Hide the active word-translation popover.
 */
function hideWordPopover() {
  if (wordPopover) {
    wordPopover.style.display = "none";
    wordPopover.innerHTML = "";
  }
  activePopoverWord = null;
}

// Click-on-word handler. Delegated on the subtitle.
if (subtitle) {
  subtitle.addEventListener("click", async (event) => {
    const target = event.target.closest("span.word");
    if (!target) return;
    const word = target.getAttribute("data-word") || target.textContent;
    if (!word) return;
    const payload = await fetchWordTranslation(word, lastSubtitleContext);
    showWordPopover(target, payload, word);
  });
  subtitle.addEventListener("keydown", async (event) => {
    if (event.key !== "Enter" && event.key !== " ") return;
    const target = event.target.closest("span.word");
    if (!target) return;
    event.preventDefault();
    const word = target.getAttribute("data-word") || target.textContent;
    if (!word) return;
    const payload = await fetchWordTranslation(word, lastSubtitleContext);
    showWordPopover(target, payload, word);
  });
}

// Click anywhere else closes the popover.
document.addEventListener("click", (event) => {
  if (!wordPopover || wordPopover.style.display === "none") return;
  if (wordPopover.contains(event.target)) return;
  if (event.target.closest && event.target.closest("span.word")) return;
  hideWordPopover();
});

// ========================================
// State
// ========================================
let mediaRecorder;
let chunks = [];
let isRecording = false;
let currentSessionId = null;
let currentState = "idle";
let speechRecognition = null;
const ENABLE_LIVE_BROWSER_ASR_PREVIEW = true;
const TTS_PLAYBACK_RATE = 1.0;
const FORCE_SINGLE_PASS_GERMAN_TTS = true;
let ttsStageActive = false;
let timingClosedAtPlaybackStart = false;
let devConfigCache = null;
let activeDevTarget = null;
let pipelineDevHideTimer = null;
let cancelRecording = false;
let allInFlightCancelled = false;
let activeTutorController = null;
const activeTtsControllers = new Set();
let activeVocabController = null;
let vocabTrainerWords = [];
let vocabAnswerPool = [];
let vocabQuestion = null;
let vocabScore = { correct: 0, total: 0 };
let vocabHistory = [];
let vocabHistoryIndex = -1;
let vocabUsageVisible = false;
let vocabSelectedTheme = "";
let chatTurns = [];

const PIPELINE = {
  idle: { progress: 0, label: "Idle", active: null, done: [] },
  asr: { progress: 33, label: "ASR: transcribing", active: "ASR", done: [] },
  llm: { progress: 66, label: "LLM: generating", active: "LLM", done: ["ASR"] },
  tts: { progress: 95, label: "TTS: speaking", active: "TTS", done: ["ASR", "LLM"] },
  complete: { progress: 100, label: "Done", active: null, done: ["ASR", "LLM", "TTS"] },
};

const pipelineTiming = {
  runActive: false,
  activeStage: null,
  totalStart: null,
  totalSec: null,
  asrStart: null,
  asrSec: null,
  llmStart: null,
  llmSec: null,
  ttsStart: null,
  ttsSec: null,
  timer: null,
};

function fmtSec(value) {
  if (value == null || Number.isNaN(value)) return "--";
  return `${value.toFixed(1)}s`;
}

/**
 * @brief Refresh pipeline step labels with the latest timings.
 */
function updateStepLabels() {
  const now = performance.now();
  const asrLive = (pipelineTiming.asrStart != null && pipelineTiming.asrSec == null)
    ? (now - pipelineTiming.asrStart) / 1000
    : pipelineTiming.asrSec;
  const llmLive = (pipelineTiming.llmStart != null && pipelineTiming.llmSec == null)
    ? (now - pipelineTiming.llmStart) / 1000
    : pipelineTiming.llmSec;
  const ttsLive = (pipelineTiming.ttsStart != null && pipelineTiming.ttsSec == null)
    ? (now - pipelineTiming.ttsStart) / 1000
    : pipelineTiming.ttsSec;
  const totalLive = (pipelineTiming.totalStart != null && pipelineTiming.totalSec == null)
    ? (now - pipelineTiming.totalStart) / 1000
    : pipelineTiming.totalSec;

  stepASR.textContent = `ASR: ${fmtSec(asrLive)}`;
  stepLLM.textContent = `LLM: ${fmtSec(llmLive)}`;
  stepTTS.textContent = `TTS: ${fmtSec(ttsLive)}`;
  pipelineTotalTime.textContent = fmtSec(totalLive);
}

function stopPipelineTimer() {
  if (pipelineTiming.timer) {
    clearInterval(pipelineTiming.timer);
    pipelineTiming.timer = null;
  }
}

/**
 * @brief Start timing the current tutor pipeline run.
 */
function startPipelineTimer() {
  stopPipelineTimer();
  pipelineTiming.timer = setInterval(() => {
    updateStepLabels();
  }, 100);
}

/**
 * @brief Reset pipeline timing and stage state to the idle baseline.
 */
function resetPipelineTiming() {
  stopPipelineTimer();
  pipelineTiming.runActive = false;
  pipelineTiming.activeStage = null;
  pipelineTiming.totalStart = null;
  pipelineTiming.totalSec = null;
  pipelineTiming.asrStart = null;
  pipelineTiming.asrSec = null;
  pipelineTiming.llmStart = null;
  pipelineTiming.llmSec = null;
  pipelineTiming.ttsStart = null;
  pipelineTiming.ttsSec = null;
  updateStepLabels();
}

function beginPipelineRun() {
  resetPipelineTiming();
  pipelineTiming.runActive = true;
  pipelineTiming.totalStart = performance.now();
  timingClosedAtPlaybackStart = false;
  startPipelineTimer();
}

function endActiveStageIfAny(now = performance.now()) {
  const s = pipelineTiming.activeStage;
  if (!s) return;
  if (s === "asr" && pipelineTiming.asrStart != null && pipelineTiming.asrSec == null) {
    pipelineTiming.asrSec = (now - pipelineTiming.asrStart) / 1000;
  }
  if (s === "llm" && pipelineTiming.llmStart != null && pipelineTiming.llmSec == null) {
    pipelineTiming.llmSec = (now - pipelineTiming.llmStart) / 1000;
  }
  if (s === "tts" && pipelineTiming.ttsStart != null && pipelineTiming.ttsSec == null) {
    pipelineTiming.ttsSec = (now - pipelineTiming.ttsStart) / 1000;
  }
}

function markStageStart(stage) {
  const now = performance.now();
  if (!pipelineTiming.runActive) {
    beginPipelineRun();
  }

  endActiveStageIfAny(now);

  if (stage === "asr") {
    pipelineTiming.asrStart = now;
    pipelineTiming.asrSec = null;
  }
  if (stage === "llm") {
    pipelineTiming.llmStart = now;
    pipelineTiming.llmSec = null;
  }
  if (stage === "tts") {
    pipelineTiming.ttsStart = now;
    pipelineTiming.ttsSec = null;
  }
  pipelineTiming.activeStage = stage;
  startPipelineTimer();
  updateStepLabels();
}

function markPipelineComplete() {
  const now = performance.now();
  endActiveStageIfAny(now);
  pipelineTiming.activeStage = null;
  if (pipelineTiming.totalStart != null && pipelineTiming.totalSec == null) {
    pipelineTiming.totalSec = (now - pipelineTiming.totalStart) / 1000;
  }
  pipelineTiming.runActive = false;
  stopPipelineTimer();
  updateStepLabels();
}

function markPipelineAborted() {
  pipelineTiming.runActive = false;
  pipelineTiming.activeStage = null;
  stopPipelineTimer();
}

/**
 * @brief Mark the next pipeline stage as active.
 * @param {string} stage Logical stage identifier.
 */
function setPipelineStage(stage) {
  const cfg = PIPELINE[stage] || PIPELINE.idle;
  pipelineBar.style.width = `${cfg.progress}%`;
  pipelineStageText.textContent = cfg.label;

  [stepASR, stepLLM, stepTTS].forEach((el) => {
    el.classList.remove("active", "done");
  });

  cfg.done.forEach((d) => {
    if (d === "ASR") stepASR.classList.add("done");
    if (d === "LLM") stepLLM.classList.add("done");
    if (d === "TTS") stepTTS.classList.add("done");
  });

  if (cfg.active === "ASR") stepASR.classList.add("active");
  if (cfg.active === "LLM") stepLLM.classList.add("active");
  if (cfg.active === "TTS") stepTTS.classList.add("active");
}

function initPipelineVisibility() {
  const enabled = localStorage.getItem("german-tutor-pipeline-visible") === "1";
  pipelineStatus.style.display = enabled ? "flex" : "none";
  pipelineToggle.textContent = enabled ? "⏱" : "⏲";
}

pipelineToggle.addEventListener("click", () => {
  const isVisible = pipelineStatus.style.display !== "none";
  const next = !isVisible;
  pipelineStatus.style.display = next ? "flex" : "none";
  localStorage.setItem("german-tutor-pipeline-visible", next ? "1" : "0");
  pipelineToggle.textContent = next ? "⏱" : "⏲";
});

// ========================================
// Theme Toggle
// ========================================
/**
 * @brief Apply the saved light or dark theme on startup.
 */
function initTheme() {
  const saved = localStorage.getItem("german-tutor-theme");
  if (saved === "light") {
    document.documentElement.setAttribute("data-theme", "light");
    themeToggle.textContent = "☾";
  } else {
    document.documentElement.setAttribute("data-theme", "dark");
    themeToggle.textContent = "☀";
  }
}

themeToggle.addEventListener("click", () => {
  const isLight = document.documentElement.getAttribute("data-theme") === "light";
  if (isLight) {
    document.documentElement.setAttribute("data-theme", "dark");
    localStorage.setItem("german-tutor-theme", "dark");
    themeToggle.textContent = "☀";
  } else {
    document.documentElement.setAttribute("data-theme", "light");
    localStorage.setItem("german-tutor-theme", "light");
    themeToggle.textContent = "☾";
  }
});

// Start theme
initTheme();

// ========================================
// CSS Orb State Management
// ========================================
const assistantOrb = document.querySelector("#assistantOrb");

function setOrbState(state) {
  assistantOrb.classList.remove("recording", "processing", "speaking");
  if (state === "listening") {
    assistantOrb.classList.add("recording");
  } else if (state === "thinking") {
    assistantOrb.classList.add("processing");
  } else if (state === "speaking") {
    assistantOrb.classList.add("speaking");
  }
}

// ========================================
// State Management
// ========================================
/**
 * @brief Update the assistant avatar status and message text.
 * @param {string} state Visual assistant state.
 * @param {string} message Optional status message.
 */
function setAssistantState(state, message = "") {
  currentState = state;
  setOrbState(state);

  switch (state) {
    case "idle":
      assistantStatus.textContent = message || "Tap to speak";
      break;
    case "listening":
      assistantStatus.textContent = message || "Listening...";
      break;
    case "thinking":
      assistantStatus.textContent = message || "Thinking...";
      break;
    case "speaking":
      assistantStatus.textContent = message || "Speaking...";
      break;
  }
}

// ========================================
// Event Listeners
// ========================================
assistantOrb.addEventListener("click", toggleRecording);
settingsToggle.addEventListener("click", () => {
  settingsPanel.style.display = settingsPanel.style.display === "none" ? "block" : "none";
});
practiceMode.addEventListener("change", handleModeChange);
cefrLevel.addEventListener("change", () => {
  cancelAllInFlight();
  if (practiceMode.value === "vocabulary_practice") {
    loadVocabularyTrainer(true);
    setAssistantState("idle", "Vocabulary practice");
  } else {
    setAssistantState("idle", "Tap to speak");
  }
});
submitTextBtn.addEventListener("click", async () => {
  const text = transcriptInput.value.trim();
  if (!text) return;
  // The click itself gives us the user-gesture context needed for TTS
  // playback. Do not speak the typed text back (that doubles TTS time);
  // just submit it to the tutor.
  beginPipelineRun();
  submitTurn(text);
});

/**
 * @brief React to practice-mode changes in the workspace.
 */
function handleModeChange() {
  cancelAllInFlight();
  // Clear any previous chat history (per-mode state).
  chatTurns = [];
  renderChatHistory();
  const mode = practiceMode.value;
  updateWorkspaceVisibility();
  if (mode === "vocabulary_practice") {
    loadVocabularyTrainer(true);
    setAssistantState("idle", "Vocabulary practice");
  } else if (mode === "pronunciation_correction") {
    setAssistantState("idle", "Tap to speak");
  } else {
    setAssistantState("idle", "Tap to speak");
  }
}

function cancelActiveTutorPipeline() {
  if (activeTutorController) {
    try { activeTutorController.abort(); } catch (_) {}
    activeTutorController = null;
  }
  if (activeVocabController) {
    try { activeVocabController.abort(); } catch (_) {}
    activeVocabController = null;
  }
}

function cancelActiveTts() {
  for (const ctrl of activeTtsControllers) {
    try { ctrl.abort(); } catch (_) {}
  }
  activeTtsControllers.clear();
  if (currentAudio) {
    try { currentAudio.pause(); } catch (_) {}
    try { currentAudio.src = ""; } catch (_) {}
    currentAudio = null;
  }
  if (typewriterInterval) {
    clearInterval(typewriterInterval);
    typewriterInterval = null;
  }
  if (subtitleTimeout) {
    clearTimeout(subtitleTimeout);
    subtitleTimeout = null;
  }
  hideSubtitle();
  ttsStageActive = false;
}

/**
 * @brief Cancel all currently running tutor, TTS, and vocab requests.
 */
function cancelAllInFlight() {
  cancelRecording = true;
  allInFlightCancelled = true;
  cancelActiveTutorPipeline();
  cancelActiveTts();
  if (isRecording) {
    if (mediaRecorder && mediaRecorder.state === "recording") {
      try { mediaRecorder.stop(); } catch (_) {}
    }
    isRecording = false;
    if (speechRecognition) {
      try { speechRecognition.stop(); } catch (_) {}
      speechRecognition = null;
    }
    chunks = [];
    recordingStatus.textContent = "";
    setAssistantState("idle", "Tap to speak");
  }
  resetPipelineTiming();
  markPipelineAborted();
  setPipelineStage("idle");
  setTimeout(() => { allInFlightCancelled = false; }, 0);
}

function updateWorkspaceVisibility() {
  const isVocabulary = practiceMode.value === "vocabulary_practice";
  const isCorrection = practiceMode.value === "pronunciation_correction";
  const hasWorkspace = isVocabulary || isCorrection;
  if (modeWorkspace) {
    modeWorkspace.style.display = hasWorkspace ? "block" : "none";
    modeWorkspace.classList.toggle("vocab-compact", isVocabulary);
    modeWorkspace.classList.toggle("correction-compact", isCorrection);
  }
  if (mainContent) {
    mainContent.classList.toggle("with-workspace", hasWorkspace);
  }
  if (assistantOrb) {
    assistantOrb.classList.toggle("disabled", isVocabulary);
  }

  // In correction mode, hide the grammar/vocab-specific areas and
  // show the chat history panel. The chat history is empty until the
  // first turn completes; renderChatHistory handles the empty case.
  if (grammarTopicMeta) grammarTopicMeta.style.display = isVocabulary ? "" : "none";
  if (chatHistory) {
    chatHistory.style.display = isCorrection ? "flex" : "none";
    if (isCorrection) renderChatHistory();
  }
}

function shuffleItems(items) {
  return [...items].sort(() => Math.random() - 0.5);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

async function loadVocabularyTrainer(forceNew = false) {
  if (practiceMode.value !== "vocabulary_practice") return;
  if (activeVocabController) {
    try { activeVocabController.abort(); } catch (_) {}
  }
  const vocabController = new AbortController();
  activeVocabController = vocabController;
  try {
    const [levelResp, allResp] = await Promise.all([
      fetch(`/api/vocabulary/trainer?cefr_level=${encodeURIComponent(cefrLevel.value)}`, { signal: vocabController.signal }),
      fetch("/api/vocabulary/trainer", { signal: vocabController.signal }),
    ]);
    if (vocabController.signal.aborted) return;
    vocabTrainerWords = levelResp.ok ? await levelResp.json() : [];
    vocabAnswerPool = allResp.ok ? await allResp.json() : vocabTrainerWords;
    if (vocabSelectedTheme && !getVocabularyThemes().includes(vocabSelectedTheme)) {
      vocabSelectedTheme = "";
    }
    if (forceNew || !vocabQuestion) {
      nextVocabularyQuestion();
    } else {
      renderVocabularyWorkspace();
    }
  } catch (err) {
    if (err && err.name === "AbortError") return;
    vocabTrainerWords = [];
    vocabAnswerPool = [];
    renderVocabularyWorkspace();
  } finally {
    if (activeVocabController === vocabController) {
      activeVocabController = null;
    }
  }
}

function nextVocabularyQuestion() {
  const candidateWords = getFilteredVocabularyWords();
  if (!candidateWords.length) {
    vocabQuestion = null;
    renderVocabularyWorkspace();
    return;
  }

  const target = shuffleItems(candidateWords)[0];
  setVocabularyQuestion(target, true);
}

function getVocabularyThemes() {
  const seen = new Set();
  const themes = [];
  vocabTrainerWords.forEach((word) => {
    const theme = word.theme || "general";
    if (!seen.has(theme)) {
      seen.add(theme);
      themes.push(theme);
    }
  });
  return themes;
}

function getFilteredVocabularyWords() {
  const words = vocabSelectedTheme
    ? vocabTrainerWords.filter((word) => (word.theme || "general") === vocabSelectedTheme)
    : vocabTrainerWords;
  return words.filter(isUsableOption);
}

function optionLabel(word) {
  return String(word.en || "")
    .replace(/\([^)]*\)/g, "")
    .replace(/\b(here|hier):\s*/gi, "")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/[.;:]$/, "");
}

function isUsableOption(word) {
  const raw = String(word.en || "").trim();
  const label = optionLabel(word);
  if (!label || label.length < 2 || label.length > 42) return false;
  if (raw.startsWith("(")) return false;
  if (/[„“”]/.test(raw)) return false;
  return true;
}

function getDistractorPool(target) {
  const sameCategory = getFilteredVocabularyWords();
  const sameCategorySamePos = sameCategory.filter((word) => word.pos === target.pos);
  const sameLevelSamePos = vocabTrainerWords.filter((word) => word.pos === target.pos);
  const allSamePos = vocabAnswerPool.filter((word) => word.pos === target.pos);
  const pools = [sameCategorySamePos, sameLevelSamePos, allSamePos];
  const seen = new Set([String(target.en || "").toLowerCase()]);
  const out = [];
  pools.flat().forEach((word) => {
    const label = optionLabel(word).toLowerCase();
    if (!label || seen.has(label) || !isUsableOption(word)) return;
    seen.add(label);
    out.push(word);
  });
  return out;
}

function setVocabularyQuestion(target, pushHistory = false) {
  const distractors = shuffleItems(getDistractorPool(target))
    .slice(0, 3);
  const choices = shuffleItems([target, ...distractors]).slice(0, 4);
  vocabQuestion = { target, choices, answered: false, selected: null };
  vocabUsageVisible = false;
  if (pushHistory) {
    vocabHistory = vocabHistory.slice(0, vocabHistoryIndex + 1);
    vocabHistory.push(target);
    vocabHistoryIndex = vocabHistory.length - 1;
  }
  renderVocabularyWorkspace();
  speak(target.de, { quality: "fast" });
}

function previousVocabularyQuestion() {
  if (vocabHistoryIndex <= 0) return;
  vocabHistoryIndex -= 1;
  setVocabularyQuestion(vocabHistory[vocabHistoryIndex], false);
}

function vocabularyUsageSentence(word) {
  if (word.usage) return word.usage;
  if (word.example) return word.example;
  const deWord = String(word.de || "");
  const plainVerb = deWord.replace(/^(sich\s+)/, "");
  const examples = {
    "lernen": "Ich lerne jeden Abend Deutsch.",
    "arbeiten": "Meine Schwester arbeitet in einem Krankenhaus.",
    "der Bahnhof": "Wir treffen uns um acht Uhr am Bahnhof.",
    "das Brot": "Zum Frühstück esse ich Brot mit Butter.",
    "sich interessieren": "Ich interessiere mich für Musik und Sprachen.",
    "entscheiden": "Wir müssen heute entscheiden, welchen Zug wir nehmen.",
    "die Apotheke": "In der Apotheke kaufe ich Medizin gegen Kopfschmerzen.",
    "die Rückgabe": "Die Rückgabe ist nur mit dem Kassenbon möglich.",
    "beobachten": "Die Lehrerin beobachtet, wie die Gruppe zusammenarbeitet.",
    "vergleichen": "Im Unterricht vergleichen wir zwei verschiedene Texte.",
    "die Voraussetzung": "Gute Deutschkenntnisse sind eine Voraussetzung für den Kurs.",
    "die Entscheidung": "Die Entscheidung war schwierig, aber richtig.",
    "zuverlässig": "Mein Kollege ist zuverlässig und kommt immer pünktlich.",
    "reagieren": "Ich reagiere schnell auf deine Nachricht.",
    "zulordnen": "Ordnen Sie die Wörter den Bildern zu.",
    "zusammengehoren": "Diese zwei Karten gehören zusammen.",
    "anmelden": "Ich melde mich heute für den Deutschkurs an.",
    "abschließen": "Sie schließt ihre Ausbildung im Sommer ab.",
    "absagen": "Ich muss den Termin leider absagen.",
    "vorschlagen": "Ich schlage ein Treffen am Freitag vor.",
    "auswählen": "Bitte wählen Sie eine passende Antwort aus.",
    "informieren": "Ich informiere mich über den neuen Kurs.",
    "teilnehmen": "Viele Studierende nehmen am Workshop teil.",
    "renovieren": "Wir renovieren die Wohnung am Wochenende.",
    "mieten": "Wir mieten eine kleine Wohnung in der Stadt.",
    "organisieren": "Sie organisiert eine Feier für ihre Freunde.",
    "entspannen": "Nach der Arbeit entspanne ich mich auf dem Sofa.",
    "erholen": "Im Urlaub erhole ich mich am Meer.",
    "zelten": "Im Sommer zelten wir am See.",
    "aufbauen": "Wir bauen das Zelt vor dem Regen auf.",
    "tragen": "Ich trage den Koffer zum Auto.",
    "diktieren": "Die Lehrerin diktiert einen kurzen Satz.",
    "entschließen": "Wir entschließen uns zu einer Reise.",
    "melken": "Der Bauer melkt morgens die Kühe.",
    "mitarbeiten": "Ich arbeite im Projektteam mit.",
    "prüfen": "Die Lehrerin prüft die Antworten der Schüler.",
    "prufen": "Die Lehrerin prüft die Antworten der Schüler.",
    "übernachten": "Wir übernachten heute in einem kleinen Hotel.",
    "ubernachten": "Wir übernachten heute in einem kleinen Hotel.",
  };
  if (examples[word.de]) return examples[word.de];

  const meaning = (word.en || "").toLowerCase();
  if (word.pos === "verb") {
    if (meaning.includes("check") || meaning.includes("test") || meaning.includes("examine")) return `Ich ${plainVerb} die Antwort noch einmal.`;
    if (meaning.includes("react")) return `Ich reagiere schnell auf deine Nachricht.`;
    if (meaning.includes("create")) return `Wir erstellen heute einen kurzen Plan.`;
    if (meaning.includes("compare")) return `Wir vergleichen zwei Angebote.`;
    if (meaning.includes("inherit")) return `Sie erbt das alte Haus von ihrer Tante.`;
    if (meaning.includes("whisper")) return `Bitte flüstere im Kino leise.`;
    if (meaning.includes("transport")) return `Die Firma transportiert die Möbel in die neue Wohnung.`;
    if (meaning.includes("sign up") || meaning.includes("register")) return `Ich melde mich für den Kurs an.`;
    if (meaning.includes("finish") || meaning.includes("complete")) return `Ich beende die Aufgabe vor dem Abendessen.`;
    if (meaning.includes("rent")) return `Wir mieten ein Fahrrad für das Wochenende.`;
    if (meaning.includes("marry")) return `Sie heiraten im Sommer.`;
    if (meaning.includes("participate")) return `Ich nehme am Gespräch teil.`;
    if (meaning.includes("renovate")) return `Wir renovieren die Küche im April.`;
    if (meaning.includes("organise") || meaning.includes("organize")) return `Sie organisiert ein Treffen mit Freunden.`;
    if (meaning.includes("suggest")) return `Ich schlage einen Spaziergang vor.`;
    if (meaning.includes("accept")) return `Er sagt die Einladung gern zu.`;
    if (meaning.includes("call")) return `Ich rufe dich heute Abend an.`;
    if (meaning.includes("listen")) return `Die Kinder hören der Geschichte zu.`;
    if (meaning.includes("stay overnight") || meaning.includes("spend the night") || meaning.includes("overnight")) return `Wir übernachten heute in einem kleinen Hotel.`;
    if (meaning.includes("cancel")) return `Ich muss den Termin absagen.`;
    if (meaning.includes("choose") || meaning.includes("select")) return `Bitte wählen Sie eine Antwort aus.`;
    if (meaning.includes("help")) return `Kannst du mir bitte helfen?`;
    if (meaning.includes("learn")) return `Ich lerne jeden Tag ein neues Wort.`;
    if (meaning.includes("work")) return `Ich arbeite heute bis fünf Uhr.`;
    if (meaning.includes("live")) return `Wir wohnen seit einem Jahr zusammen.`;
    if (meaning.includes("go")) return `Ich gehe morgen zum Bahnhof.`;
    if (meaning.includes("speak")) return `Ich spreche ein bisschen Deutsch.`;
    return `Dieses Verb passt zu einer konkreten Handlung im Alltag.`;
  }
  if (word.pos === "noun") {
    if (meaning.includes("station")) return `Wir treffen uns am Bahnhof.`;
    if (meaning.includes("office")) return `Ich gehe morgen ins Büro.`;
    if (meaning.includes("course")) return `Der Kurs beginnt am Montag.`;
    if (meaning.includes("appointment")) return `Der Termin ist um zehn Uhr.`;
    if (meaning.includes("ticket")) return `Ich kaufe ein Ticket am Automaten.`;
    if (meaning.includes("phone")) return `Mein Handy liegt auf dem Tisch.`;
    return `Dieses Nomen beschreibt eine konkrete Sache oder Person in diesem Thema.`;
  }
  return `Dieses Wort beschreibt eine konkrete Bedeutung in diesem Thema.`;
}

function vocabularyPluralForm(word) {
  if (word.plural) return word.plural;
  const plurals = {
    "der Bahnhof": "die Bahnhöfe",
    "das Brot": "die Brote",
    "die Apotheke": "die Apotheken",
    "die Rückgabe": "die Rückgaben",
    "die Voraussetzung": "die Voraussetzungen",
    "die Entscheidung": "die Entscheidungen",
  };
  return plurals[word.de] || "";
}

const speakerIcon = `
  <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    <path d="M4 9v6h4l5 4V5L8 9H4Z" />
    <path d="M16 8.5a5 5 0 0 1 0 7" />
    <path d="M18.5 6a8.5 8.5 0 0 1 0 12" />
  </svg>
`;

const chevronLeftIcon = `
  <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    <path d="M15 18 9 12l6-6" />
  </svg>
`;

const chevronRightIcon = `
  <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    <path d="m9 6 6 6-6 6" />
  </svg>
`;

const checkIcon = `
  <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    <path d="m5 12 4 4L19 6" />
  </svg>
`;

const xIcon = `
  <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">
    <path d="M6 6l12 12" />
    <path d="M18 6 6 18" />
  </svg>
`;

// =========================================================
// Per-mode chat panel (Conversation & Correction)
// =========================================================
function escapeAttr(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

/**
 * @brief Render a single conversation-mode turn card.
 * @param {Object} turn Conversation turn payload.
 * @returns {string} HTML card markup.
 */
function renderConversationTurnCard(turn) {
  const reply = escapeHtml(turn.reply || "");
  const followUp = escapeHtml(turn.followUp || "");
  const light = turn.lightCorrection ? escapeHtml(turn.lightCorrection) : "";
  return `
    <div class="chat-turn chat-turn--learner">
      <div class="chat-turn-label">You</div>
      <div class="chat-turn-bubble">${escapeHtml(turn.learner || "")}</div>
    </div>
    <div class="chat-turn chat-turn--tutor">
      <div class="chat-turn-label">Tutor</div>
      <div class="chat-turn-bubble">${reply}</div>
      ${light ? `<div class="chat-turn-note">${light}</div>` : ""}
      ${followUp ? `<div class="chat-turn-followup">${followUp}</div>` : ""}
    </div>
  `;
}

/**
 * @brief Render a single correction-mode turn card.
 * @param {Object} turn Correction turn payload.
 * @param {number} index Display index.
 * @returns {string} HTML card markup.
 */
function renderCorrectionTurnCard(turn, index) {
  const isCorrect = turn.mistakeType === "none_detected";
  const userText = turn.learner || turn.youSaid || "";
  const showYouSaid = !!userText && !(isCorrect && (turn.youSaid || "") === (turn.correctVersion || ""));
  const showBetter = !isCorrect && (turn.correctVersion || "") !== (turn.youSaid || "");
  const hasExplanationEn = !!turn.explanationEn && turn.explanationEn !== turn.explanation;
  const showExplanationEn = hasExplanationEn && turn.explanationLang === "en";
  const explanationText = showExplanationEn ? turn.explanationEn : turn.explanation;
  const explanationButtonLabel = showExplanationEn ? "DE" : "EN";
  return `
    <div class="chat-turn chat-turn--learner">
      <div class="chat-turn-bubble">${escapeHtml(userText)}</div>
    </div>
    <div class="chat-turn chat-turn--tutor">
      <div class="correction-card ${isCorrect ? "correction-card--correct" : ""}">
        ${isCorrect ? `<div class="correction-badge">✓ Richtig</div>` : ""}
        ${showYouSaid ? `
        <div class="correction-row">
          <span class="correction-label">You said</span>
          <span class="correction-value">${escapeHtml(turn.youSaid || "")}</span>
        </div>` : ""}
        ${showBetter ? `
        <div class="correction-row correction-row--correct">
          <span class="correction-label">Better</span>
          <span class="correction-value">${escapeHtml(turn.correctVersion || "")}</span>
        </div>` : ""}
        ${explanationText ? `
        <div class="correction-explain-wrap">
          <div class="correction-explain">${escapeHtml(explanationText)}</div>
          ${hasExplanationEn ? `<button class="correction-explain-toggle" type="button" data-correction-action="toggle-explanation" data-turn-index="${index}">${explanationButtonLabel}</button>` : ""}
        </div>` : ""}
        ${!isCorrect && turn.repeatPrompt ? `<div class="correction-repeat"><span class="correction-repeat-label">Repeat</span>${escapeHtml(turn.repeatPrompt)}</div>` : ""}
      </div>
    </div>
  `;
}

/**
 * @brief Rebuild the visible chat history from in-memory turns.
 */
function renderChatHistory() {
  if (!chatHistory) return;
  if (practiceMode.value !== "pronunciation_correction") {
    chatHistory.style.display = "none";
    return;
  }
  chatHistory.style.display = "flex";
  if (!chatTurns.length) {
    chatHistory.innerHTML = `
      <div class="chat-history-empty">
        <h3>Sentence Correction</h3>
        <p>Tap the orb and speak a German sentence. The tutor will correct it and ask you to repeat.</p>
      </div>
    `;
    return;
  }
  chatHistory.innerHTML = chatTurns
    .map((turn, index) => (turn.kind === "correction" ? renderCorrectionTurnCard(turn, index) : renderConversationTurnCard(turn)))
    .join("");
  // Keep the latest correction visible with chat-like smooth scrolling.
  requestAnimationFrame(() => {
    chatHistory.scrollTo({ top: chatHistory.scrollHeight, behavior: "smooth" });
  });
}

chatHistory?.addEventListener("click", (event) => {
  const button = event.target.closest('[data-correction-action="toggle-explanation"]');
  if (!button) return;
  const index = Number(button.dataset.turnIndex);
  const turn = chatTurns[index];
  if (!turn || turn.kind !== "correction" || !turn.explanationEn) return;
  turn.explanationLang = turn.explanationLang === "en" ? "de" : "en";
  renderChatHistory();
});

function appendChatTurn(turn) {
  chatTurns.push(turn);
  // Cap history length to keep memory reasonable.
  if (chatTurns.length > 12) {
    chatTurns = chatTurns.slice(-12);
  }
  renderChatHistory();
}

function renderVocabularyWorkspace() {
  if (!workspaceTitle || !workspaceSubtitle || !grammarTopicMeta) return;
  if (practiceMode.value !== "vocabulary_practice") return;

  workspaceTitle.textContent = "";
  workspaceSubtitle.textContent = "";

  if (!vocabQuestion) {
    grammarTopicMeta.innerHTML = `
      <div class="vocab-trainer-card">
        <h3>No vocabulary loaded</h3>
        <p>Choose A1, A2, or B1 and try again.</p>
        <button class="vocab-action-btn" type="button" data-vocab-action="reload">Reload words</button>
      </div>
    `;
    return;
  }

  const { target, choices, answered, selected } = vocabQuestion;
  const correctIndex = choices.findIndex((choice) => choice.en === target.en);
  const usage = vocabularyUsageSentence(target);
  const plural = target.pos === "noun" ? vocabularyPluralForm(target) : "";
  const themes = getVocabularyThemes();
  const themeOptions = [`<option value="">all</option>`]
    .concat(themes.map((theme) => `<option value="${escapeHtml(theme)}" ${theme === vocabSelectedTheme ? "selected" : ""}>${escapeHtml(theme)}</option>`))
    .join("");
  const options = choices.map((choice, index) => {
    let stateClass = "";
    let feedbackIcon = "";
    if (answered && index === correctIndex) stateClass = " is-correct";
    if (answered && selected === index && index !== correctIndex) stateClass = " is-wrong";
    if (answered && index === correctIndex) feedbackIcon = `<span class="vocab-answer-icon is-check">${checkIcon}</span>`;
    if (answered && selected === index && index !== correctIndex) feedbackIcon = `<span class="vocab-answer-icon is-x">${xIcon}</span>`;
    return `
      <button class="vocab-choice${stateClass}" type="button" data-vocab-answer="${index}" ${answered ? "disabled" : ""}>
        <span>${escapeHtml(optionLabel(choice))}</span>
        ${feedbackIcon}
      </button>
    `;
  }).join("");

  grammarTopicMeta.innerHTML = `
    <div class="vocab-trainer-card">
      <div class="vocab-score-row">
        <span>${vocabScore.correct}/${vocabScore.total} correct</span>
      </div>
      <div class="vocab-word-row">
        <div class="vocab-word"><span class="word" data-word="${escapeAttr(target.de)}" tabindex="0" role="button" aria-label="Translate ${escapeAttr(target.de)}">${escapeHtml(target.de)}</span></div>
        <button class="vocab-icon-btn" type="button" data-vocab-action="speak" aria-label="Speak ${escapeHtml(target.de)}">${speakerIcon}</button>
      </div>
      ${plural ? `<div class="vocab-plural">Plural: ${escapeHtml(plural)}</div>` : ""}
      <div class="vocab-meta-row">
        <span class="vocab-chip">${escapeHtml(target.pos)}</span>
        <label class="vocab-theme-select-wrap" aria-label="Vocabulary category">
          <select class="vocab-theme-select" data-vocab-theme-select>
            ${themeOptions}
          </select>
        </label>
        <button class="vocab-info-btn" type="button" data-vocab-action="info" aria-label="Show usage sentence" aria-expanded="${vocabUsageVisible ? "true" : "false"}">i</button>
      </div>
      <div class="vocab-usage" style="display:${vocabUsageVisible ? "flex" : "none"};">
        <button class="vocab-icon-btn vocab-usage-speak" type="button" data-vocab-action="speak-usage" aria-label="Speak usage sentence">${speakerIcon}</button>
        <span class="vocab-usage-text vocab-clickable-text" data-context="${escapeAttr(usage)}">${buildSubtitleHTML(usage)}</span>
      </div>
      <div class="vocab-options">${options}</div>
      <div class="vocab-actions">
        <button class="vocab-action-btn" type="button" data-vocab-action="previous" ${vocabHistoryIndex <= 0 ? "disabled" : ""}>${chevronLeftIcon}<span>Previous</span></button>
        <button class="vocab-action-btn" type="button" data-vocab-action="next"><span>Next</span>${chevronRightIcon}</button>
      </div>
    </div>
  `;
}

function answerVocabularyQuestion(index) {
  if (!vocabQuestion || vocabQuestion.answered) return;
  const correctIndex = vocabQuestion.choices.findIndex((choice) => choice.en === vocabQuestion.target.en);
  vocabQuestion.answered = true;
  vocabQuestion.selected = index;
  vocabScore.total += 1;
  if (index === correctIndex) {
    vocabScore.correct += 1;
    assistantStatus.textContent = "Correct. Choose the next word.";
  } else {
    assistantStatus.textContent = `Not quite. Correct answer: ${vocabQuestion.target.en}`;
  }
  renderVocabularyWorkspace();
}

function fillSelect(selectEl, values = [], current = "") {
  if (!selectEl) return;
  selectEl.innerHTML = "";
  values.forEach((v) => {
    const opt = document.createElement("option");
    opt.value = v;
    opt.textContent = v;
    if (v === current) opt.selected = true;
    selectEl.appendChild(opt);
  });
}

async function loadDeveloperConfig() {
  if (!pipelineDevSelect) return;
  try {
    const resp = await fetch("/api/dev/config");
    if (!resp.ok) return;
    const cfg = await resp.json();
    devConfigCache = cfg;
  } catch (_) {
    // no-op
  }
}

function openBackendInlinePicker(target) {
  if (!devConfigCache || !pipelineDevInline || !pipelineDevSelect) return;
  activeDevTarget = target;
  const map = {
    asr: { label: "ASR", options: devConfigCache.options?.asr || [], current: devConfigCache.current?.asr || "" },
    llm: { label: "LLM", options: devConfigCache.options?.llm || [], current: devConfigCache.current?.llm || "" },
    tts: { label: "TTS", options: devConfigCache.options?.tts || [], current: devConfigCache.current?.tts || "" },
  };
  const c = map[target];
  if (!c) return;
  fillSelect(pipelineDevSelect, c.options, c.current);
  pipelineDevSelect.setAttribute("data-target", target);
  pipelineDevSelect.title = `${c.label} backend`;
  pipelineDevInline.style.display = "grid";
  schedulePipelineDevAutoHide();
}

function hidePipelineDevInline() {
  if (!pipelineDevInline) return;
  pipelineDevInline.style.display = "none";
  activeDevTarget = null;
  if (pipelineDevHideTimer) {
    clearTimeout(pipelineDevHideTimer);
    pipelineDevHideTimer = null;
  }
}

function schedulePipelineDevAutoHide() {
  if (pipelineDevHideTimer) clearTimeout(pipelineDevHideTimer);
  pipelineDevHideTimer = setTimeout(() => {
    hidePipelineDevInline();
  }, 7000);
}

stepASR?.addEventListener("click", () => openBackendInlinePicker("asr"));
stepLLM?.addEventListener("click", () => openBackendInlinePicker("llm"));
stepTTS?.addEventListener("click", () => openBackendInlinePicker("tts"));

if (devApplyBtn) {
  devApplyBtn.addEventListener("click", async () => {
    try {
      const form = new FormData();
      const next = {
        asr: devConfigCache?.current?.asr || "mlx_whisper",
        llm: devConfigCache?.current?.llm || "ollama_openeurollm",
        tts: devConfigCache?.current?.tts || "chatterbox",
      };
      if (activeDevTarget && pipelineDevSelect.value) {
        next[activeDevTarget] = pipelineDevSelect.value;
      }
      form.append("asr", next.asr);
      form.append("llm", next.llm);
      form.append("tts", next.tts);
      const resp = await fetch("/api/dev/config", { method: "POST", body: form });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      if (devConfigCache?.current) {
        devConfigCache.current.asr = next.asr;
        devConfigCache.current.llm = next.llm;
        devConfigCache.current.tts = next.tts;
      }
      assistantStatus.textContent = "Developer config applied";
      hidePipelineDevInline();
    } catch (e) {
      assistantStatus.textContent = `Dev config failed: ${e.message}`;
    }
  });
}

document.addEventListener("click", (event) => {
  if (!pipelineDevInline || pipelineDevInline.style.display === "none") return;
  const target = event.target;
  const insideInline = pipelineDevInline.contains(target);
  const clickedStep = stepASR?.contains(target) || stepLLM?.contains(target) || stepTTS?.contains(target);
  if (!insideInline && !clickedStep) {
    hidePipelineDevInline();
  } else if (insideInline) {
    schedulePipelineDevAutoHide();
  }
});

if (devRestartBtn) {
  devRestartBtn.addEventListener("click", async () => {
    try {
      await fetch("/api/dev/restart", { method: "POST" });
      assistantStatus.textContent = "Restart requested... wait 5s";
      setTimeout(() => window.location.reload(), 6000);
    } catch (_) {
      assistantStatus.textContent = "Restart requested. Refresh in 5-10s.";
    }
  });
}

grammarTopicMeta?.addEventListener("click", (event) => {
  if (practiceMode.value !== "vocabulary_practice") return;
  const answerBtn = event.target.closest("[data-vocab-answer]");
  if (answerBtn) {
    answerVocabularyQuestion(Number(answerBtn.dataset.vocabAnswer));
    return;
  }
  const wordEl = event.target.closest("span.word");
  if (wordEl && grammarTopicMeta.contains(wordEl)) {
    const word = wordEl.getAttribute("data-word") || wordEl.textContent;
    const contextHolder = wordEl.closest("[data-context]");
    const context = contextHolder ? contextHolder.getAttribute("data-context") || "" : "";
    fetchWordTranslation(word, context).then((payload) => showWordPopover(wordEl, payload, word));
    return;
  }
  const actionBtn = event.target.closest("[data-vocab-action]");
  if (!actionBtn) return;
  const action = actionBtn.dataset.vocabAction;
  if (action === "next") nextVocabularyQuestion();
  if (action === "previous") previousVocabularyQuestion();
  if (action === "reload") loadVocabularyTrainer(true);
  if (action === "speak" && vocabQuestion?.target?.de) speak(vocabQuestion.target.de, { quality: "fast" });
  if (action === "speak-usage" && vocabQuestion?.target) speak(vocabularyUsageSentence(vocabQuestion.target), { quality: "fast" });
  if (action === "info") {
    vocabUsageVisible = !vocabUsageVisible;
    renderVocabularyWorkspace();
  }
});

grammarTopicMeta?.addEventListener("change", (event) => {
  if (practiceMode.value !== "vocabulary_practice") return;
  const select = event.target.closest("[data-vocab-theme-select]");
  if (!select) return;
  vocabSelectedTheme = select.value;
  vocabHistory = [];
  vocabHistoryIndex = -1;
  nextVocabularyQuestion();
});

document.addEventListener("keydown", (event) => {
  if (practiceMode.value !== "vocabulary_practice") return;
  if (!/^[1-4]$/.test(event.key)) return;
  answerVocabularyQuestion(Number(event.key) - 1);
});

// ========================================
// Speech Recognition (Real-time)
// ========================================
/**
 * @brief Initialize browser speech recognition if the platform supports it.
 */
function initSpeechRecognition() {
  if (!ENABLE_LIVE_BROWSER_ASR_PREVIEW) return null;
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) return null;

  const recognition = new SpeechRecognition();
  recognition.continuous = true;
  recognition.interimResults = true;

  recognition.onresult = (event) => {
    let finalTranscript = "";
    let interimTranscript = "";

    for (let i = event.resultIndex; i < event.results.length; i++) {
      const transcript = event.results[i][0].transcript;
      if (event.results[i].isFinal) {
        finalTranscript += transcript;
      } else {
        interimTranscript += transcript;
      }
    }

    // Show real-time draft preview only (final transcript comes from backend ASR)
    const displayText = finalTranscript || interimTranscript;
    if (displayText) {
      setSubtitle(`Listening: ${displayText}`, "");
      subtitle.classList.add("typewriter");
    }
  };

  recognition.onerror = (event) => {
    console.error("Speech recognition error:", event.error);
  };

  return recognition;
}

// ========================================
// Recording
// ========================================
async function toggleRecording() {
  if (practiceMode.value === "vocabulary_practice") {
    return;
  }
  if (isRecording) {
    stopRecording();
    return;
  }

  // Cancel any TTS playback
  if (currentAudio) {
    currentAudio.pause();
    currentAudio = null;
  }
  if (typewriterInterval) {
    clearInterval(typewriterInterval);
    typewriterInterval = null;
  }

  // Don't start if processing
  if (currentState === "thinking") {
    return;
  }

  if (!navigator.mediaDevices?.getUserMedia) {
    recordingStatus.textContent = "Microphone not available. Use text input.";
    return;
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    chunks = [];
    mediaRecorder = new MediaRecorder(stream);
    mediaRecorder.ondataavailable = (event) => chunks.push(event.data);
    mediaRecorder.onstop = () => {
      stream.getTracks().forEach((track) => track.stop());
      recordingStatus.textContent = "";
    };
    mediaRecorder.start();
    isRecording = true;
    cancelRecording = false;
    setAssistantState("listening", "Listening... tap to stop");
    setPipelineStage("idle");

    // Start real-time speech recognition if available
    speechRecognition = initSpeechRecognition();
    if (speechRecognition) {
      speechRecognition.start();
    }

  } catch (error) {
    recordingStatus.textContent = `Mic error: ${error.message}`;
    setAssistantState("idle");
  }
}

async function stopRecording() {
  if (mediaRecorder && mediaRecorder.state === "recording") {
    mediaRecorder.stop();
  }
  isRecording = false;

  // Stop speech recognition
  if (speechRecognition) {
    speechRecognition.stop();
    speechRecognition = null;
  }

  // Wait a tick for the last data
  await new Promise((resolve) => setTimeout(resolve, 200));

  if (cancelRecording) {
    setAssistantState("idle", "Tap to speak");
    cancelRecording = false;
    chunks = [];
    return;
  }

  if (chunks.length === 0) {
    const text = transcriptInput.value.trim();
    if (text) {
      beginPipelineRun();
      submitTurn(text);
    } else {
      setAssistantState("idle", "Tap to speak");
      markPipelineAborted();
    }
    return;
  }

  // Send audio to ASR for accurate transcription
  const blob = new Blob(chunks, { type: mediaRecorder.mimeType });
  chunks = [];

  setAssistantState("thinking", "Transcribing...");
  markStageStart("asr");
  setPipelineStage("asr");

  const asrController = new AbortController();
  activeTutorController = asrController;
  try {
    const form = new FormData();
    form.append("audio", blob, "recording.webm");
    form.append("practice_mode", practiceMode.value);

    const response = await fetch("/api/transcribe", {
      method: "POST",
      body: form,
      signal: asrController.signal,
    });

    if (!response.ok) throw new Error("Transcription failed");
    const data = await response.json();

    if (asrController.signal.aborted) return;

    if (data.error) {
      throw new Error(data.error);
    }

    const transcript = data.transcript.trim();
    if (transcript) {
      submitTurn(transcript);
    } else {
      setAssistantState("idle", "Didn't catch that. Tap to try again.");
      setPipelineStage("idle");
    }
  } catch (error) {
    if (error && error.name === "AbortError") return;
    assistantStatus.textContent = `Error: ${error.message}`;
    setAssistantState("idle");
    setPipelineStage("idle");
    markPipelineAborted();
  } finally {
    if (activeTutorController === asrController) {
      activeTutorController = null;
    }
  }
}

// ========================================
// API Communication
// ========================================
async function submitTurn(text) {
  // Vocabulary mode never calls the LLM. The trainer card flow is
  // local-only; the speaker buttons drive TTS directly.
  if (practiceMode.value === "vocabulary_practice") {
    return;
  }
  setSubtitle(`You: ${text}`, "");
  setAssistantState("thinking", "Tutor is thinking...");
  markStageStart("llm");
  setPipelineStage("llm");

  const form = new FormData();
  form.append("transcript", text);
  form.append("cefr_level", cefrLevel.value);
  form.append("practice_mode", practiceMode.value);

  const tutorController = new AbortController();
  activeTutorController = tutorController;
  try {
    const response = await fetch("/api/tutor", { method: "POST", body: form, signal: tutorController.signal });
    if (!response.ok) throw new Error(`Backend returned ${response.status}`);
    const data = await response.json();
    if (tutorController.signal.aborted) return;
    await renderFeedback(data);
  } catch (error) {
    if (error && error.name === "AbortError") return;
    assistantStatus.textContent = `Error: ${error.message}`;
    setAssistantState("idle");
    setPipelineStage("idle");
    markPipelineAborted();
  } finally {
    if (activeTutorController === tutorController) {
      activeTutorController = null;
    }
  }
}

/**
 * @brief Hide the subtitle layer and stop any timed subtitle effects.
 */
function hideSubtitle() {
  clearSubtitles();
  if (subtitleTimeout) {
    clearTimeout(subtitleTimeout);
    subtitleTimeout = null;
  }
}

async function renderFeedback(data) {
  const feedback = data.feedback;
  currentSessionId = data.session.id;

  const mode = feedback?.mode || practiceMode.value;

  // Dispatch per mode. Each branch owns the TTS, the chat panel
  // update, and the pipeline state.
  if (mode === "free_conversation") {
    await renderConversationFeedback(feedback);
  } else if (mode === "pronunciation_correction") {
    await renderCorrectionFeedback(feedback, data.session);
  } else if (mode === "vocabulary_practice") {
    await renderVocabFeedback(feedback);
  } else {
    await renderCorrectionFeedback(feedback, data.session);
  }

  ttsStageActive = false;
  if (!timingClosedAtPlaybackStart) {
    markPipelineComplete();
    setPipelineStage("complete");
    setTimeout(() => setPipelineStage("idle"), 1400);
  }
}

async function renderConversationFeedback(feedback) {
  // Light output: just speak the reply. No auto-repeat, no correction
  // panel. The subtitle is the primary surface. The English line is
  // shown as a dim subtitle below the German.
  markStageStart("tts");
  ttsStageActive = true;
  const reply = feedback.reply || "Tut mir leid, ich habe das nicht verstanden.";
  await speak(reply, { quality: "fast", enText: feedback.reply_en || "" });
  setAssistantState("idle", "Tap to speak");
}

async function renderCorrectionFeedback(feedback, session) {
  // Speak tutor_says only. The repeat_prompt is shown on screen for the
  // learner to read and repeat; speaking it again doubles TTS time and
  // can collide with the concurrent MLX stream used by Chatterbox.
  markStageStart("tts");
  ttsStageActive = true;
  const spoken = feedback.tutor_says || "Tut mir leid, ich habe das nicht verstanden.";

  await speak(spoken, { quality: "fast", enText: feedback.tutor_says_en || "" });

  // Update the chat history panel with this turn.
  const sessionRow = session || {};
  appendChatTurn({
    kind: "correction",
    learner: sessionRow.raw_transcript || feedback.you_said || "",
    youSaid: feedback.you_said || "",
    correctVersion: feedback.correct_version || "",
    explanation: feedback.explanation || "",
    explanationEn: feedback.explanation_en || "",
    tutorSays: spoken,
    tutorSaysEn: feedback.tutor_says_en || "",
    repeatPrompt: feedback.repeat_prompt || "",
    repeatPromptEn: feedback.repeat_prompt_en || "",
    mistakeType: feedback.mistake_type || "general_correction",
  });

  if (feedback.repeat_prompt) {
    setAssistantState("idle", "Repeat after me");
  } else {
    setAssistantState("idle", "Tap to speak");
  }
}

async function renderVocabFeedback(feedback) {
  markStageStart("tts");
  ttsStageActive = true;
   await speak(feedback.tutor_says || "Gut gemacht!", { quality: "fast" });
  setAssistantState("idle", "Tap to speak");
}

// ========================================
// Language Detection for TTS
// ========================================

/**
 * @brief Detect whether a text segment is mostly German or English.
 * @param {string} text Input text.
 * @returns {string} Detected language tag.
 */
function detectLanguage(text) {
  const lowerText = text.toLowerCase();

  // If any German-specific characters (umlauts), definitely German
  if (/[äöüß]/i.test(text)) {
    return "de";
  }

  // Count German-specific words (expanded list)
  const germanWords = /\b(guten|tag|morgen|abend|nacht|danke|bitte|ja|nein|wie|was|ich|du|wir|sie|bin|bist|ist|sind|war|warum|wann|wo|haben|hat|habe|sein|seid|werden|kann|konnte|man|muss|musste|sollen|sollte|moegen|mochte|durch|gegen|mit|von|vor|zu|zum|zur|auf|aus|im|in|an|bei|als|am|um|und|oder|aber|nur|kurz|trotzdem|doch|nicht|kein|keine|nichts|alles|etwas|jemand|niemand|immer|nie|oft|manchmal|jetzt|heute|morgen|dein|deine|deinen|mein|meine|unser|unsere|euer|ihr|der|die|das|den|dem|dessen|deren|ein|eine|einen|einem|einer|eines|einem|lehrer|student|universitaet|frau|herr|person|sprechen|spreche|sprichst|spricht|reden|rede|sag|sage|sagen|erzaehl|erzähl|heissen|heisse|raeume|raeum|lernen|lerne|verstehen|verstehe|antwort|antworten|frage|fragen|korrekt|richtig|falsch|gut|schlecht|besser|schlechter|sehr|viel|wenig|gross|klein|langsam|schnell|leise|laut|sprechen|hoeren|hören|lesen|schreiben|deutsch\w*|englisch|deutschland|europa)\b/gi;

  const germanMatches = text.match(germanWords) || [];
  const germanCount = germanMatches.length;

  if (germanCount >= 2) return "de";
  if (germanCount === 1 && text.split(/\s+/).length <= 4) return "de";

  // Check for common English words
  const englishWords = /\b(the|is|are|was|were|have|has|can|will|would|could|should|you|your|this|that|it|i|we|they|what|how|good|try|again|please|thanks|thank|remember|say|pronounce|speak|well|okay|alright|right|wrong|indeed|yes|no|sure|maybe|probably|actually|basically|really|very|extremely|incredibly)\b/gi;
  const englishMatches = text.match(englishWords) || [];
  const englishCount = englishMatches.length;

  if (englishCount >= 3 && englishCount > germanCount * 2) return "en";

  // Default to English for mixed/explanatory text
  return "en";
}

function shouldForceGermanTTS(text) {
  // If sentence contains German markers, force German pronunciation.
  if (/[äöüß]/i.test(text)) return true;
  const germanCore = /\b(der|die|das|ein|eine|einen|dem|den|zur|zum|ich|du|wir|ihr|sie|ist|sind|bin|bist|habe|hast|hat|nicht|bitte|danke|guten|tag|morgen|abend|universität|schule|deutsch\w*)\b/i;
  return germanCore.test(text);
}

/**
 * @brief Split mixed-language tutor text into language-specific chunks.
 * @param {string} text Tutor text that may mix German and English.
 * @returns {Array<{lang: string, text: string}>} Ordered language chunks.
 */
function splitByLanguage(text) {
  // Split by sentence/phrase, never by individual words. Word-level language
  // detection made Chatterbox speak tiny chunks like "Ich" and "Deutschlehrer"
  // separately, which sounds broken.
  const parts = text
    .split(/(?<=[.!?])\s+|(?<=:)\s+/)
    .map((part) => part.trim())
    .filter(Boolean);

  let segments = parts.map((part) => ({ lang: detectLanguage(part), text: part }));
  if (segments.length === 0 && text.trim()) {
    segments = [{ lang: detectLanguage(text), text: text.trim() }];
  }

  // Merge adjacent segments of same language
  const merged = [];
  for (const seg of segments) {
    if (merged.length > 0 && merged[merged.length - 1].lang === seg.lang) {
      merged[merged.length - 1].text += " " + seg.text;
    } else {
      merged.push(seg);
    }
  }

  return merged;
}

// ========================================
// TTS with Backend High-Quality Voices
// ========================================

// Split a German line into TTS-sized chunks. Chatterbox can handle
// long utterances (up to ~100 words / ~500 chars), and each API call
// has setup overhead, so we merge adjacent short sentences aggressively.
function splitGermanSentences(text) {
  if (!text || !text.trim()) return [];
  const MAX_WORDS = 100;
  const MAX_CHARS = 500;
  const parts = text.split(/(?<=[.!?])\s+/).map((p) => p.trim()).filter(Boolean);
  const out = [];
  let current = "";
  let currentWords = 0;
  for (const part of parts) {
    const partWords = part.split(/\s+/).length;
    if (
      current &&
      currentWords + partWords <= MAX_WORDS &&
      current.length + 1 + part.length <= MAX_CHARS
    ) {
      current += " " + part;
      currentWords += partWords;
    } else {
      if (current) out.push(current);
      current = part;
      currentWords = partWords;
    }
  }
  if (current) out.push(current);
  return out.length > 0 ? out : [text];
}

async function speak(text, options = {}) {
  if (!text) return;

  // Cancel any current playback
  if (currentAudio) {
    currentAudio.pause();
    currentAudio = null;
  }

  if (typewriterInterval) {
    clearInterval(typewriterInterval);
    typewriterInterval = null;
  }

  setAssistantState("speaking");
  if (ttsStageActive) setPipelineStage("tts");

  // Render the German subtitle as clickable word spans and put the
  // English translation line (if any) underneath.
  setSubtitle(text, options.enText);

  if (FORCE_SINGLE_PASS_GERMAN_TTS) {
    const prepared = prepareGermanTTSInput(text);
    await playSingleLanguage(prepared, "de", options);
  } else {
    const segments = splitByLanguage(text);
    if (segments.length > 1) {
      await playMixedLanguage(segments, text, options);
    } else {
      const lang = detectLanguage(text);
      await playSingleLanguage(text, lang, options);
    }
  }

  // Once the line has finished, reveal every word as active (clickable)
  // and keep the English line visible for a moment.
  markAllSubtitleWordsActive();
  setAssistantState("idle", "Tap to speak");
}

/**
 * @brief Prepare tutor text for the single-pass German TTS path.
 * @param {string} text Tutor text from the backend.
 * @returns {string} TTS-ready text string.
 */
function prepareGermanTTSInput(text) {
  let t = (text || "").trim();
  // Remove English gloss in parentheses: "(...English...)"
  t = t.replace(/\(([^)]*)\)/g, " ");
  // Remove common English discourse starters that destabilize German voice.
  t = t.replace(/\bNow,?\s*tell\s*me:?\s*/gi, "");
  t = t.replace(/\bIn English:?\s*/gi, "");
  // Normalize quotes and spacing.
  t = t.replace(/[“”]/g, '"').replace(/[‘’]/g, "'");
  t = t.replace(/\s+/g, " ").trim();
  return t;
}

async function playSingleLanguage(text, lang, options = {}) {
  try {
    await playWithBackendTTS(text, lang, options);
  } catch (e) {
    if (e && e.name === "AbortError") return;
    console.error("Backend TTS failed:", e);
    // Do not auto-fallback to browser speech (can sound squeaky/robotic).
    // Try one safe retry with default German lang before giving up.
    try {
      await playWithBackendTTS(text, "de", options);
    } catch (retryError) {
      if (retryError && retryError.name === "AbortError") return;
      console.error("Backend TTS retry failed:", retryError);
      setAssistantState("idle", "Audio unavailable (backend TTS error)");
    }
  }
}

async function playMixedLanguage(segments, fullText, options = {}) {
  // Build subtitle as we go
  let displayedText = "";

  for (const seg of segments) {
    const prefix = displayedText ? " " : "";
    displayedText += prefix + seg.text;
    subtitle.textContent = displayedText + "...";

    try {
      await playWithBackendTTS(seg.text, seg.lang, options);
    } catch (e) {
      if (e && e.name === "AbortError") return;
      console.error("Backend segment TTS failed:", e);
      await playWithSpeechSynthesis(seg.text, seg.lang);
    }

    subtitle.textContent = displayedText;
  }

  // Show full text at end
  subtitle.textContent = fullText;
}

async function playWithSpeechSynthesis(text, forcedLang = null) {
  return new Promise((resolve) => {
    if (!("speechSynthesis" in window)) {
      resolve();
      return;
    }

    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = forcedLang || (detectLanguage(text) === "de" ? "de-DE" : "en-US");
    utter.rate = 0.9;
    utter.pitch = 1.0;

    utter.onend = () => resolve();
    utter.onerror = () => resolve();

    window.speechSynthesis.speak(utter);
  });
}

async function fetchTTSBlob(text, lang, quality = "high") {
  const backendLang = FORCE_SINGLE_PASS_GERMAN_TTS
    ? "de"
    : ((lang === "de" || shouldForceGermanTTS(text)) ? "de" : "en");
  const key = `${backendLang}|${quality}|${text}`;
  if (ttsBlobCache.has(key)) {
    return ttsBlobCache.get(key);
  }
  const abortController = new AbortController();
  activeTtsControllers.add(abortController);
  try {
    const response = await fetch(
      `/api/tts?text=${encodeURIComponent(text)}&voice=chatterbox-de&lang=${encodeURIComponent(backendLang)}&quality=${encodeURIComponent(quality)}`,
      { signal: abortController.signal }
    );
    if (!response.ok) throw new Error(`TTS failed with status ${response.status}`);
    const duration = parseFloat(response.headers.get("X-Duration") || "0");
    const blob = await response.blob();
    if (abortController.signal.aborted) {
      throw new DOMException("Aborted", "AbortError");
    }
    const result = { blob, duration };
    if (ttsBlobCache.size > 200) ttsBlobCache.clear();
    ttsBlobCache.set(key, result);
    return result;
  } finally {
    activeTtsControllers.delete(abortController);
  }
}

async function playWithBackendTTS(text, lang, options = {}) {
  const quality = options.quality || "high";
  const preloaded = options.preloadedBlob || null;
  const fetched = preloaded || await fetchTTSBlob(text, lang, quality);
  const durationHeader = fetched.duration || 0;
  const blob = fetched.blob;

  const url = URL.createObjectURL(blob);
  const audio = new Audio(url);
  audio.playbackRate = TTS_PLAYBACK_RATE;
  currentAudio = audio;

  // Count the word tokens (whitespace-stripped) so the typewriter
  // matches the rendered word spans, not raw split tokens.
  const totalSpans = subtitle ? subtitle.querySelectorAll("span.word").length : 0;
  const estDuration = durationHeader > 0 ? durationHeader : Math.max(1.2, totalSpans * 0.33);
  const stepMs = Math.max(80, Math.floor((estDuration * 1000) / Math.max(1, totalSpans)));
  let revealed = 0;
  let subtitleTimer = null;

  try {
    if (totalSpans > 0) {
      subtitleTimer = setInterval(() => {
        if (revealed < totalSpans) {
          revealed += 1;
          appendSubtitleWord(revealed);
        } else {
          clearInterval(subtitleTimer);
          subtitleTimer = null;
        }
      }, stepMs);
    }

    // User wants timing to stop once processing ends and speaking begins.
    if (ttsStageActive && !timingClosedAtPlaybackStart) {
      markPipelineComplete();
      setPipelineStage("complete");
      setTimeout(() => setPipelineStage("idle"), 1400);
      timingClosedAtPlaybackStart = true;
    }

    await audio.play();
    await new Promise((resolve) => {
      audio.onended = () => resolve();
      audio.onerror = () => resolve();
    });
  } finally {
    if (subtitleTimer) clearInterval(subtitleTimer);
    markAllSubtitleWordsActive();
    URL.revokeObjectURL(url);
    if (currentAudio === audio) currentAudio = null;
  }
}

/*
async function playWithBackendTTS_legacy(text, lang) {
  const backendLang = lang === "de" ? "de" : "en-US";
  const response = await fetch(
    `/api/tts?text=${encodeURIComponent(text)}&voice=anna&lang=${encodeURIComponent(backendLang)}`
  );
  if (!response.ok) throw new Error(`TTS failed with status ${response.status}`);
  const durationHeader = parseFloat(response.headers.get("X-Duration") || "0");
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const audio = new Audio(url);
  currentAudio = audio;

  const words = text.trim().split(/\s+/).filter(Boolean);
  const estDuration = durationHeader > 0 ? durationHeader : Math.max(1.2, words.length * 0.33);
  const stepMs = Math.max(80, Math.floor((estDuration * 1000) / Math.max(1, words.length)));
  let idx = 0;
  let subtitleTimer = null;

  try {
    if (words.length > 0) {
      subtitle.textContent = "";
      subtitleTimer = setInterval(() => {
        if (idx < words.length) {
          idx += 1;
          subtitle.textContent = words.slice(0, idx).join(" ");
        }
      }, stepMs);
    }

    await audio.play();
    await new Promise((resolve) => {
      audio.onended = () => resolve();
      audio.onerror = () => resolve();
    });
  } finally {
    if (subtitleTimer) clearInterval(subtitleTimer);
    subtitle.textContent = text;
    URL.revokeObjectURL(url);
    if (currentAudio === audio) currentAudio = null;
  }
}
*/

// Test: expose speak to window for debugging
window.speak = speak;

// ========================================
// Init
// ========================================
handleModeChange();
loadDeveloperConfig();
initPipelineVisibility();
setPipelineStage("idle");
resetPipelineTiming();
