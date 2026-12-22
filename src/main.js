import { naCrkoCategories } from "./data/na-crko-data.js";
import { advanceState, clearEffects, guessLetter, prepareGame, useHint } from "./game/na-crko-engine.js";
import {
  advanceChallenge, challengeStatus, guessChallenge, msToNextDay, previewChallenge, resumeChallenge, startChallenge
} from "./game/challenge.js";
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

// Phones, tablets and weak computers get lighter models.
const LITE = window.matchMedia("(pointer: coarse)").matches || (navigator.deviceMemory || 8) <= 4;

const root = document.querySelector("#app");
const canvas = document.querySelector("#scene");
const normal = createGameState(resetProfile());
let state = normal; // the normal game or the daily challenge
const view = new View(root);

let introSeen = loadIntroSeen();
let introOpen = !introSeen;
let challengeOverShown = false;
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
  if (state !== normal) {
    if (state.preview || introOpen) return "challenge-intro";
    return challengeOverShown ? "challenge-over" : "";
  }
  if (introOpen) return "rules";
  return gameOverShown ? "game-over" : "";
}

function render() {
  view.update(state);
  view.setCountdown(autoAdvance);
  view.setModeButton(state !== normal, challengeStatus());
  view.showOverlay(overlayKind(), state, !introSeen);
  view.setNextChallenge(msToNextDay());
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

// Resize events come in bursts; one layout per frame is enough.
let layoutFrame = 0;
function queueLayout() {
  if (layoutFrame) return;
  layoutFrame = requestAnimationFrame(() => {
    layoutFrame = 0;
    layout();
  });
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

  if (state !== normal) {
    advanceChallenge(state);
    enterRound();
    return;
  }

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
  const world = state === normal ? state.round.categoryId : "izziv";
  stage.setWorld(world, state.round.answer).catch(() => {});
  syncStage();
  renderWithEffects();
  if (state !== normal) return;
  stage.preload([...new Set(state.run.selectedCategoryIds)]);
}

function afterMove() {
  const { status } = state.round;
  const { correctLetter, wrongLetter, hintRevealedLetter } = state.effects;
  syncStage();
  if (status === "word-solved") stage.react("solved");
  else if (status === "game-over" && correctLetter) stage.react("complete");
  else if (wrongLetter) stage.react("wrong");
  else if (correctLetter || hintRevealedLetter) stage.react("correct");

  renderWithEffects();
  startAutoAdvance();

  if (status === "game-over") {
    window.clearTimeout(gameOverTimer);
    gameOverTimer = window.setTimeout(showGameOver, GAME_OVER_DELAY);
  }
}

function showGameOver() {
  if (state === normal) gameOverShown = true;
  else challengeOverShown = true;
  render();
}

function guess(letter) {
  if (introOpen || locked || state.preview || state.round.status !== "playing") return;
  if (state === normal) guessLetter(state, letter);
  else guessChallenge(state, letter);
  afterMove();
}

// ---------------------------------------------------------------- normal game <-> daily challenge
function switchTo(next) {
  stopAutoAdvance();
  window.clearTimeout(gameOverTimer);
  window.clearTimeout(effectsTimer);
  clearEffects(state);
  introOpen = false;
  state = next;
  if (state.round.status === "game-over") {
    gameOverShown = state === normal;
    challengeOverShown = state !== normal;
  }
  enterRound();
  startAutoAdvance();
}

function openChallenge() {
  switchTo(challengeStatus() === "new" ? previewChallenge() : resumeChallenge());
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
  "toggle-mode"() {
    if (state === normal) openChallenge();
    else switchTo(normal);
  },
  "start-challenge"() {
    challengeOverShown = false;
    switchTo(startChallenge());
  },
  restart() {
    if (state !== normal) return;
    window.clearTimeout(gameOverTimer);
    gameOverShown = false;
    prepareGame(state, ALPHABET);
    enterRound();
  },
  hint() {
    if (introOpen || locked || state !== normal) return;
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
    if (event.key === "Escape" && (introSeen || state !== normal)) ACTIONS["dismiss-intro"]();
    return;
  }
  const letter = normalizeInput(event.key);
  if (!ALPHABET.includes(letter)) return;
  event.preventDefault();
  guess(letter);
});

// Another tab played on, or the day changed while the page was in the background.
window.addEventListener("storage", () => {
  if (state !== normal && !state.preview && challengeStatus(state.run.day) !== "new") switchTo(resumeChallenge());
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) return;
  if (state.preview || challengeOverShown) {
    if (state !== normal && challengeStatus() === "new") return switchTo(previewChallenge());
  }
  render();
});

window.setInterval(() => view.setNextChallenge(msToNextDay()), 20000);

// ---------------------------------------------------------------- start
function createStage() {
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Loaded on demand so that the game still works where WebGL does not.
  return import("./scene/stage.js")
    .then(({ Stage }) => new Stage(canvas, { lite: LITE, calm }))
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
  for (const id of [...naCrkoCategories.map((category) => category.id), "izziv"]) {
    for (const file of [`worlds/${id}-L.webp`, `worlds/${id}-L-depth.webp`, `worlds/${id}-P.webp`, `worlds/${id}-P-depth.webp`, `models/items-${id}${LITE ? "-lite" : ""}.glb`, `icons/cat-${id}.webp`]) {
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
      if (introOpen) ACTIONS["dismiss-intro"]();
      else if (state !== normal) ACTIONS["toggle-mode"]();
      else return false;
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

  const observer = new ResizeObserver(queueLayout);
  observer.observe(view.$("stage"));
  observer.observe(view.$("word"));
  window.addEventListener("resize", queueLayout);

  render();
  document.querySelector("#boot").classList.add("done");
  window.setTimeout(() => document.querySelector("#boot")?.remove(), 700);
  native.ready();
  stage.preload([...state.run.selectedCategoryIds, "izziv"]);

  if (!isNative() && "serviceWorker" in navigator && window.isSecureContext) {
    keepForOffline().catch(() => {});
  }
}

start();
