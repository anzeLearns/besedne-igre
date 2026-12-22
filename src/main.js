import { naCrkoCategories } from "./data/na-crko-data.js";
import { advanceState, clearEffects, guessLetter, prepareGame, useHint } from "./game/na-crko-engine.js";
import { ALPHABET, createGameState, normalizeInput } from "./game/na-crko-state.js";
import { loadIntroSeen, resetProfile, saveIntroSeen } from "./game/na-crko-storage.js";
import { isNative, setupNative } from "./native.js";
import { StillStage } from "./ui/fallback.js";
import { View } from "./ui/view.js";

const AUTO_ADVANCE_DELAYS = {
  "word-solved": 2300,
  "word-failed": 2800
};
const CATEGORY_CHANGE_LOCK = 510;
const GAME_OVER_DELAY = 2600;

const root = document.querySelector("#app");
const canvas = document.querySelector("#scene");
const state = createGameState(resetProfile());
const view = new View(root);

let introSeen = loadIntroSeen();
let introOpen = !introSeen;
let gameOverShown = false;
let locked = false;
let autoAdvance = null;
let effectsTimer = 0;
let lockTimer = 0;
let gameOverTimer = 0;
let advanceTimer = 0;
let advanceTicker = 0;
let stage;

// ---------------------------------------------------------------- rendering
function overlayKind() {
  if (introOpen) return "rules";
  return gameOverShown ? "game-over" : "";
}

function render() {
  view.update(state);
  view.setCountdown(autoAdvance);
  view.showOverlay(overlayKind(), state, !introSeen);
}

function syncStage() {
  stage.setProgress(state.round.wrongGuessCount, state.round.maxWrongGuesses);
}

function renderWithEffects() {
  window.clearTimeout(effectsTimer);
  render();
  if (!Object.values(state.effects).some(Boolean)) return;
  const long = state.effects.hintRevealedLetter || state.effects.hintUnavailable || state.effects.wrongLetter;
  effectsTimer = window.setTimeout(() => {
    clearEffects(state);
    render();
  }, long ? 1400 : 700);
}

function layout() {
  view.fitWord();
  stage.resize(window.innerWidth, window.innerHeight, view.stageRect());
}

// ---------------------------------------------------------------- auto advance
function stopAutoAdvance() {
  window.clearTimeout(advanceTimer);
  window.clearInterval(advanceTicker);
  autoAdvance = null;
  view.setCountdown(null);
}

function startAutoAdvance() {
  stopAutoAdvance();
  const delay = AUTO_ADVANCE_DELAYS[state.round.status];
  if (!delay || introOpen || locked) return;
  const startedAt = Date.now();
  autoAdvance = { delay, startedAt, endsAt: startedAt + delay };
  view.setCountdown(autoAdvance);
  advanceTicker = window.setInterval(() => view.setCountdown(autoAdvance), 200);
  advanceTimer = window.setTimeout(advance, delay);
}

// ---------------------------------------------------------------- moves
function advance() {
  stopAutoAdvance();
  if (state.round.status === "playing" || state.round.status === "game-over") return;

  const category = state.round.categoryId;
  advanceState(state);

  if (state.round.status === "letter-complete") {
    stage.react("complete");
    renderWithEffects();
    return;
  }

  if (state.round.categoryId !== category) {
    locked = true;
    window.clearTimeout(lockTimer);
    lockTimer = window.setTimeout(() => (locked = false), CATEGORY_CHANGE_LOCK);
  }
  enterRound();
}

function enterRound() {
  stage.setWorld(state.round.categoryId, state.round.answer).catch(() => {});
  syncStage();
  renderWithEffects();
  stage.preload([...new Set(state.run.selectedCategoryIds)]);
}

function afterMove() {
  const { status } = state.round;
  const { correctLetter, wrongLetter, hintRevealedLetter } = state.effects;
  syncStage();
  if (status === "word-solved") stage.react("solved");
  else if (wrongLetter) stage.react("wrong");
  else if (correctLetter || hintRevealedLetter) stage.react("correct");

  renderWithEffects();
  startAutoAdvance();

  if (status === "game-over") {
    window.clearTimeout(gameOverTimer);
    gameOverTimer = window.setTimeout(() => {
      gameOverShown = true;
      render();
    }, GAME_OVER_DELAY);
  }
}

function guess(letter) {
  if (introOpen || locked || state.round.status !== "playing") return;
  guessLetter(state, letter);
  afterMove();
}

const ACTIONS = {
  "open-intro"() {
    stopAutoAdvance();
    introOpen = true;
    render();
  },
  "dismiss-intro"() {
    introOpen = false;
    render();
    startAutoAdvance();
  },
  "accept-intro"() {
    introSeen = true;
    introOpen = false;
    saveIntroSeen(true);
    render();
    startAutoAdvance();
  },
  restart() {
    window.clearTimeout(gameOverTimer);
    gameOverShown = false;
    prepareGame(state, ALPHABET);
    enterRound();
  },
  hint() {
    if (introOpen || locked) return;
    useHint(state);
    afterMove();
  },
  advance() {
    if (!introOpen && !locked) advance();
  }
};

// ---------------------------------------------------------------- input
root.addEventListener("click", (event) => {
  const key = event.target.closest("[data-key]")?.dataset.key;
  if (key) return guess(key);
  const action = event.target.closest("[data-action]")?.dataset.action;
  if (action) return ACTIONS[action]();
  if (event.target.closest("[data-stage]")) stage.tap(event.clientX, event.clientY);
});

window.addEventListener("keydown", (event) => {
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  if (introOpen) {
    if (event.key === "Escape" && introSeen) ACTIONS["dismiss-intro"]();
    return;
  }
  const letter = normalizeInput(event.key);
  if (!ALPHABET.includes(letter)) return;
  event.preventDefault();
  guess(letter);
});

// ---------------------------------------------------------------- start
function createStage() {
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const lite = window.matchMedia("(pointer: coarse)").matches || (navigator.deviceMemory || 8) <= 4;
  // Loaded on demand so that the game still works where WebGL does not.
  return import("./scene/stage.js")
    .then(({ Stage }) => new Stage(canvas, { lite, calm }))
    .catch((error) => {
      console.warn("3D ni na voljo, uporabljam slike.", error);
      return new StillStage(canvas);
    });
}

// The first visit loads its files before the service worker is in charge, so ask
// for them again, together with the worlds that have not been shown yet.
async function keepForOffline() {
  const { serviceWorker, connection } = navigator;
  const controlled = serviceWorker.controller || new Promise((resolve) => serviceWorker.addEventListener("controllerchange", resolve, { once: true }));
  await serviceWorker.register("./sw.js");
  if (connection?.saveData) return;
  await controlled;
  const urls = new Set(performance.getEntriesByType("resource").map((entry) => entry.name).filter((url) => url.startsWith(location.origin)));
  for (const { id } of naCrkoCategories) {
    for (const file of [`worlds/${id}-L.webp`, `worlds/${id}-L-depth.webp`, `worlds/${id}-P.webp`, `worlds/${id}-P-depth.webp`, `models/items-${id}.glb`, `icons/cat-${id}.webp`]) {
      urls.add(new URL(`./assets/${file}`, document.baseURI).href);
    }
  }
  for (const url of urls) await fetch(url);
}

async function start() {
  prepareGame(state, ALPHABET);
  view.update(state);

  const native = await setupNative({
    onBack() {
      if (!introOpen) return false;
      ACTIONS["dismiss-intro"]();
      return true;
    }
  });
  stage = await createStage();
  layout();
  syncStage();

  const patience = new Promise((resolve) => window.setTimeout(resolve, 12000));
  const assets = Promise.allSettled([stage.load(), stage.setWorld(state.round.categoryId, state.round.answer), document.fonts?.ready]);
  await Promise.race([assets, patience]);
  layout();
  stage.run(true);

  const observer = new ResizeObserver(layout);
  observer.observe(view.$("stage"));
  observer.observe(view.$("word"));
  window.addEventListener("resize", layout);

  render();
  document.querySelector("#boot").classList.add("done");
  window.setTimeout(() => document.querySelector("#boot")?.remove(), 700);
  native.ready();
  stage.preload(state.run.selectedCategoryIds);

  if (!isNative() && "serviceWorker" in navigator && window.isSecureContext) {
    keepForOffline().catch(() => {});
  }
}

start();
