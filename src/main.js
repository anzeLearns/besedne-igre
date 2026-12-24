import { asset } from "./assets.js";
import { BOSSES } from "./data/bosses.js";
import { naCrkoCategories } from "./data/na-crko-data.js";
import { advanceState, clearEffects, guessLetter, prepareGame } from "./game/na-crko-engine.js";
import {
  advanceChallenge, challengeStatus, guessChallenge, msToNextDay, previewChallenge, resumeChallenge, solvedCount, startChallenge
} from "./game/challenge.js";
import { solvedShare } from "./game/boss.js";
import {
  clothesOf, dealWheel, finishBoss, finishDay, finishLetter, loadWardrobe, openChest as drawPrize, outfitOf, saveWardrobe, shuffleOutfit, slotsOf, wear
} from "./game/wardrobe.js";
import { ALPHABET, createGameState, normalizeInput } from "./game/na-crko-state.js";
import { loadIntroSeen, resetProfile, saveIntroSeen } from "./game/na-crko-storage.js";
import { isNative, setupNative } from "./native.js";
import { Picture, StillStage } from "./ui/fallback.js";
import { SAMPLE, SETS, Sound } from "./ui/sound.js";
import { View } from "./ui/view.js";
import { wheelCards } from "./ui/wardrobe.js";

const AUTO_ADVANCE_DELAYS = {
  "word-solved": 2300,
  "word-failed": 2800,
  "boss-lost": 5200
};
const SHOWDOWN = 2500; // the black bars before the fight
const CATEGORY_CHANGE_LOCK = 510;
const GAME_OVER_DELAY = 2600;

// Phones, tablets and weak computers get lighter models.
const LITE = window.matchMedia("(pointer: coarse)").matches || (navigator.deviceMemory || 8) <= 4;

const root = document.querySelector("#app");
const canvas = document.querySelector("#scene");
const normal = createGameState(resetProfile());
let state = normal; // the normal game or the daily challenge
const view = new View(root);
const sound = new Sound();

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
let real = false; // whether it is the 3D stage
let stage = new Picture(); // until the 3D stage is ready

const wardrobe = loadWardrobe();
let screen = ""; // "wardrobe", "chest" or "boss-intro" over the game
let tab = "hat";
let news = []; // keys of items that were just earned
let newsOpen = false;
let afterNews = null;
let prize = null; // lies in the open chest
let introTimer = 0;

// ---------------------------------------------------------------- rendering
function overlayKind() {
  if (screen) return screen;
  if (newsOpen) return `earned:${news[0]}`;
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
  view.setWardrobe(wardrobe);
  view.setSound(sound);
}

// In a fight he stands on as many boards as there are mistakes left.
const boards = ({ wrongGuessCount, maxWrongGuesses }) => ({ left: maxWrongGuesses - wrongGuessCount, total: maxWrongGuesses });

function syncStage() {
  const { round } = state;
  if (round.boss) {
    const { left, total } = boards(round);
    stage.setBoards(left, total, solvedShare(state));
  } else stage.setProgress(round.wrongGuessCount, round.maxWrongGuesses);
}

function renderWithEffects() {
  window.clearTimeout(effectsTimer);
  render();
  if (!Object.values(state.effects).some(Boolean)) return;
  const long = state.effects.lockedLetter || state.effects.wrongLetter;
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
  if (!delay || overlayKind() || locked) return;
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
  if (state.round.status === "boss-won" && state.round.boss.chests.length) return openChest();
  if (news.length) return showNews(advance);

  if (state !== normal) {
    advanceChallenge(state);
    enterRound();
    return;
  }

  const category = state.round.categoryId;
  advanceState(state);

  if (state.round.status === "letter-complete") {
    earn(finishLetter(wardrobe, state.run.completedLettersCount));
    stage.react("complete");
    sound.play("complete");
    renderWithEffects();
    return;
  }

  if (state.round.boss) return showdown();

  if (state.round.categoryId !== category) {
    locked = true;
    window.clearTimeout(lockTimer);
    lockTimer = window.setTimeout(() => (locked = false), CATEGORY_CHANGE_LOCK);
    sound.play("whoosh");
  }
  enterRound();
}

function worldNow() {
  const { boss, categoryId } = state.round;
  return boss ? BOSSES[boss.id].world : state === normal ? categoryId : "izziv";
}

function setScene() {
  const { boss, status, answer } = state.round;
  if (boss) {
    const fight = { boards: boards(state.round), hatGone: wardrobe.hatGone, ownHat: clothesOf(wardrobe).hat, won: status === "boss-won", lost: status === "boss-lost", instant: screen !== "boss-intro" };
    Promise.resolve(stage.startFight(boss.id, fight)).catch(() => {});
  } else stage.endFight();
  stage.setWorld(worldNow(), answer).catch(() => {});
  syncStage();
}

function enterRound() {
  setScene();
  renderWithEffects();
  if (state !== normal || state.round.boss || !real) return;
  stage.preload([...new Set(state.run.selectedCategoryIds)]);
  loadFight();
}

// ---------------------------------------------------------------- the fight
// The next thief, his town and his chest are ready before he comes.
function loadFight() {
  const { slot, world } = BOSSES[state.run.nextBoss];
  const chests = wardrobe.beaten.length === Object.keys(BOSSES).length - 1 ? [slot, "weapon"] : [slot];
  stage.preload([world]);
  Promise.all([stage.loadBoss(state.run.nextBoss), ...chests.map((id) => stage.loadChest(id))]).catch(() => {});
}

function showdown() {
  stopAutoAdvance();
  screen = "boss-intro";
  enterRound();
  stage.glide(view.stageRect(), 0.6);
  sound.play("boss");
  introTimer = window.setTimeout(ACTIONS["skip-intro"], SHOWDOWN);
}

function afterBossMove(stolen) {
  const { round, effects } = state;
  const { boss } = round;
  const { shout } = BOSSES[boss.id];
  if (effects.trick === "thief") {
    stage.steal(boss.stolen, ...view.tileCentre(boss.stolen));
  }
  if (effects.trick) {
    view.shout(shout);
    sound.play("steal", { wait: 0.3 });
  }
  if (stolen && !boss.stolen) {
    stage.giveBack();
    sound.play("back", { wait: 0.15 });
  }

  if (round.status === "boss-won") {
    const { items, chests } = finishBoss(wardrobe, boss.id, true, boss.flawless);
    boss.chests = chests;
    earn(items);
    stage.winFight(outfitOf(wardrobe));
    sound.play("beaten", { wait: 0.2 });
    view.shout(`${wardrobe.who === "kavbojka" ? "Rešena" : "Rešen"}!<small>+${round.pointsAwardedLastStep}</small>`, "big", 3.2);
  } else if (round.status === "boss-lost") {
    earn(finishBoss(wardrobe, boss.id, false).items);
    stage.loseFight(outfitOf(wardrobe));
    sound.play("lost", { wait: 0.2 });
    view.shout("Moj klobuk!", "bubble", 3.6);
  }
}

// ---------------------------------------------------------------- the chest and the wardrobe
function earn(items) {
  news.push(...items.map(({ key }) => key));
  saveWardrobe(wardrobe);
}

// Shows what was earned, one thing after the other, and then goes on.
function showNews(next) {
  afterNews = next;
  newsOpen = news.length > 0;
  if (newsOpen) {
    sound.play("earned");
    return render();
  }
  afterNews = null;
  next();
}

function nextNews() {
  news.shift();
  showNews(afterNews);
}

let atlas;
const loadAtlas = () => (atlas ||= new Promise((resolve, reject) => {
  const image = new Image();
  image.onload = () => resolve(image);
  image.onerror = reject;
  image.src = asset("icons/items.webp");
}));

async function openChest() {
  if (screen) return;
  const [slot] = state.round.boss.chests;
  prize = drawPrize(wardrobe, slot);
  if (prize.points) state.run.runPoints += prize.points;
  saveWardrobe(wardrobe);
  view.shout("");
  screen = "chest";
  render();
  const { cards, win } = dealWheel(prize, slot);
  let shown = false;
  const hooks = {
    label(k) {
      view.setKnocks(k);
      if (k) sound.play("knock", { step: k - 1 });
    },
    spin() {
      view.setKnocks(-1);
      sound.play("open");
    },
    tick: () => sound.play("tick", { volume: 0.6 }),
    done() {
      if (!shown) sound.play(prize.item && prize.item.rarity !== "common" ? "rare" : "prize");
      shown = true; // it is asked again when the window changes
      return view.showPrize(prize);
    }
  };
  try {
    await stage.openChest(slot, wheelCards(cards, await loadAtlas()), win, hooks);
  } catch (error) {
    hooks.done(); // without the wheel the prize is still his
  }
}

function closeChest() {
  screen = "";
  prize = null;
  state.round.boss.chests.shift();
  stage.closeChest();
  render();
  advance();
}

function putOn(key) {
  const [slot, id] = key.split("_");
  wear(wardrobe, slot, id);
  wardrobe.fresh = wardrobe.fresh.filter((other) => other !== key);
  saveWardrobe(wardrobe);
  stage.setOutfit(outfitOf(wardrobe));
}

function drawWardrobe() {
  view.drawWardrobe(wardrobe, tab);
}

// What is on the open page has been seen.
function markSeen() {
  wardrobe.fresh = wardrobe.fresh.filter((key) => !key.startsWith(tab));
  saveWardrobe(wardrobe);
}

function afterMove(stolen = "") {
  const { status } = state.round;
  const { correctLetter, wrongLetter } = state.effects;
  syncStage();
  if (state.round.boss) afterBossMove(stolen);
  soundOfMove();
  if (status === "word-solved") stage.react("solved");
  else if (status === "game-over" && correctLetter) stage.react("complete");
  else if (wrongLetter) stage.react("wrong");
  else if (correctLetter) stage.react("correct");

  renderWithEffects();
  startAutoAdvance();

  if (status === "game-over") {
    window.clearTimeout(gameOverTimer);
    gameOverTimer = window.setTimeout(showGameOver, GAME_OVER_DELAY);
  }
}

// The letter itself and, a moment later, what came of it.
function soundOfMove() {
  const { round, effects } = state;
  if (effects.lockedLetter) sound.play("blocked");
  else if (effects.wrongLetter) sound.play("wrong");
  else if (effects.correctLetter) sound.play("correct", { step: round.revealedLetters.size - 2 });
  if (round.status === "word-solved" || (round.status === "game-over" && effects.correctLetter)) sound.play("solved", { wait: 0.22 });
  else if (round.status === "word-failed" || round.status === "game-over") sound.play("failed", { wait: 0.35 });
}

function showGameOver() {
  showNews(() => {
    sound.play("over");
    if (state === normal) gameOverShown = true;
    else challengeOverShown = true;
    render();
  });
}

// A finished daily challenge counts for the streak and the medals, once.
function recordChallenge(attempt) {
  if (attempt.round.status === "game-over") earn(finishDay(wardrobe, attempt.run.day, solvedCount(attempt)));
}

function guess(letter) {
  if (overlayKind() || locked || state.preview || state.round.status !== "playing") return;
  const stolen = state.round.boss?.stolen;
  if (state === normal) guessLetter(state, letter);
  else {
    guessChallenge(state, letter);
    recordChallenge(state);
  }
  afterMove(stolen);
}

// ---------------------------------------------------------------- normal game <-> daily challenge
function switchTo(next) {
  stopAutoAdvance();
  window.clearTimeout(gameOverTimer);
  window.clearTimeout(effectsTimer);
  clearEffects(state);
  introOpen = false;
  view.shout("");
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
  "toggle-sound"() {
    sound.toggle();
    sound.play(SAMPLE); // so that it is clear what the button does
    render();
  },
  "choose-sound"({ sound: set }) {
    if (set) sound.choose(set);
    else sound.toggle(false);
    render();
  },
  "open-intro"() {
    stopAutoAdvance();
    sound.play("panel");
    introOpen = true;
    render();
  },
  "dismiss-intro"() {
    sound.play("close");
    introOpen = false;
    render();
    startAutoAdvance();
  },
  "accept-intro"() {
    sound.play("button");
    introSeen = true;
    introOpen = false;
    saveIntroSeen(true);
    render();
    startAutoAdvance();
  },
  "toggle-mode"() {
    sound.play("whoosh");
    if (state === normal) openChallenge();
    else switchTo(normal);
  },
  "start-challenge"() {
    sound.play("button");
    challengeOverShown = false;
    switchTo(startChallenge());
  },
  restart() {
    if (state !== normal) return;
    sound.play("button");
    window.clearTimeout(gameOverTimer);
    gameOverShown = false;
    prepareGame(state, ALPHABET);
    enterRound();
  },
  "skip-intro"() {
    window.clearTimeout(introTimer);
    if (screen !== "boss-intro") return;
    screen = "";
    render();
    view.fitWord();
    stage.glide(view.stageRect());
  },
  "open-wardrobe"() {
    if (overlayKind()) return;
    stopAutoAdvance();
    sound.play("panel");
    screen = "wardrobe";
    const slots = slotsOf(wardrobe.who).map(([slot]) => slot);
    tab = slots.find((slot) => wardrobe.fresh.some((key) => key.startsWith(slot))) || (slots.includes(tab) ? tab : slots[0]);
    render();
    drawWardrobe();
    markSeen();
    stage.pose(true);
    layout();
  },
  "close-wardrobe"() {
    sound.play("close");
    screen = "";
    render();
    stage.pose(false);
    layout();
    startAutoAdvance();
  },
  tab({ tab: next }) {
    sound.play("button");
    tab = next;
    drawWardrobe();
    markSeen();
    render();
  },
  who({ who }) {
    if (wardrobe.who === who) return;
    sound.play("wear");
    wardrobe.who = who;
    if (tab === "moustache" || tab === "hair") tab = who === "kavbojka" ? "hair" : "moustache";
    saveWardrobe(wardrobe);
    stage.setOutfit(outfitOf(wardrobe));
    stage.cheer();
    drawWardrobe();
    markSeen();
    render();
  },
  wear({ item }) {
    sound.play("wear");
    putOn(`${tab}_${item}`);
    stage.cheer();
    drawWardrobe();
    render();
  },
  mix() {
    sound.play("wear");
    shuffleOutfit(wardrobe);
    saveWardrobe(wardrobe);
    stage.setOutfit(outfitOf(wardrobe));
    stage.cheer();
    drawWardrobe();
    render();
  },
  "wear-earned"() {
    sound.play("wear");
    putOn(news[0]);
    nextNews();
  },
  "store-earned"() {
    sound.play("close");
    nextNews();
  },
  knock() {
    stage.tap();
  },
  "wear-prize"() {
    sound.play("wear");
    putOn(prize.item.key);
    closeChest();
  },
  "close-chest": closeChest,
  advance() {
    if (overlayKind() || locked) return;
    sound.play("button");
    advance();
  }
};

// ---------------------------------------------------------------- input
root.addEventListener("click", (event) => {
  const key = event.target.closest("[data-key]")?.dataset.key;
  if (key) return guess(key);
  const button = event.target.closest("[data-action]");
  if (button) return ACTIONS[button.dataset.action](button.dataset);
  if (turned) turned = false;
  else if (event.target.closest("[data-stage], [data-pose], .chest")) stage.tap(event.clientX, event.clientY);
});

// Dragging beside him or on him in the wardrobe turns him around.
let drag = null;
let turned = false;
root.addEventListener("pointerdown", (event) => {
  turned = false;
  drag = event.target.closest("[data-pose]") ? { id: event.pointerId, x: event.clientX, way: 0 } : null;
  if (drag) event.target.closest("[data-pose]").setPointerCapture(event.pointerId);
});
root.addEventListener("pointermove", (event) => {
  if (drag?.id !== event.pointerId) return;
  const dx = event.clientX - drag.x;
  drag.x = event.clientX;
  drag.way += Math.abs(dx);
  if (drag.way < 6) return;
  turned = true;
  view.hideTurnHint();
  stage.turn(dx);
});
for (const type of ["pointerup", "pointercancel"]) root.addEventListener(type, () => (drag = null));

window.addEventListener("keydown", (event) => {
  if (event.ctrlKey || event.metaKey || event.altKey) return;
  if (introOpen) {
    if (event.key === "Escape" && (introSeen || state !== normal)) ACTIONS["dismiss-intro"]();
    return;
  }
  if (screen) {
    if (screen === "boss-intro") ACTIONS["skip-intro"]();
    else if (event.key === "Escape") goBack();
    else if (screen === "wardrobe" && /^Arrow(Left|Right)$/.test(event.key) && !event.target.closest(".wardrobe-sheet")) stage.turn(event.key === "ArrowLeft" ? -40 : 40);
    return;
  }
  const letter = normalizeInput(event.key);
  if (!ALPHABET.includes(letter)) return;
  event.preventDefault();
  guess(letter);
});

// The back button of a phone, or Escape. False means that there was nothing to close.
function goBack() {
  if (screen === "wardrobe") ACTIONS["close-wardrobe"]();
  else if (screen === "chest") document.querySelector("[data-prize]") && closeChest();
  else if (screen === "boss-intro") ACTIONS["skip-intro"]();
  else if (newsOpen) nextNews();
  else if (introOpen) ACTIONS["dismiss-intro"]();
  else if (state !== normal) ACTIONS["toggle-mode"]();
  else return false;
  return true;
}

// Another tab played on, or the day changed while the page was in the background.
window.addEventListener("storage", () => {
  if (state !== normal && !state.preview && challengeStatus(state.run.day) !== "new") switchTo(resumeChallenge());
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden || screen || newsOpen) return;
  if (state.preview || challengeOverShown) {
    if (state !== normal && challengeStatus() === "new") return switchTo(previewChallenge());
  }
  render();
});

window.setInterval(() => view.setNextChallenge(msToNextDay()), 20000);
window.setInterval(() => view.shine(), 9000);

// ---------------------------------------------------------------- start
function createStage() {
  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Loaded on demand so that the game still works where WebGL does not.
  return Promise.all([import("./scene/stage.js"), import("../vendor/three.js")])
    .then(([{ Stage }]) => new Stage(canvas, { lite: LITE, calm }))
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
    for (const file of [`worlds/${id}-L.webp`, `worlds/${id}-L-depth.webp`, `worlds/${id}-P.webp`, `worlds/${id}-P-depth.webp`, `worlds/${id}-L-things.webp`, `worlds/${id}-P-things.webp`, `icons/cat-${id}.webp`]) {
      urls.add(new URL(asset(file), document.baseURI).href);
    }
  }
  const fights = Object.entries(BOSSES).flatMap(([id, { slot, world }]) => [
    ...["L", "L-depth", "P", "P-depth"].map((plate) => `worlds/${world}-${plate}.webp`), `models/${id}${stage.weak ? "-low" : ""}.glb`, `models/chest-${slot}.glb`, `icons/cat-${id}.webp`
  ]);
  const her = [`models/heroine${stage.weak ? "-low" : ""}.glb`, "icons/kavboj.webp", "icons/kavbojka.webp"];
  for (const file of [...fights, ...her, ...SETS.map(([id]) => `sound/${id}.mp3`), "models/chest-weapon.glb", "icons/items.webp", "icons/worn.webp"]) {
    urls.add(new URL(asset(file), document.baseURI).href);
  }
  // Read to the end: an unread answer keeps the worker busy, and then a new
  // version cannot take over.
  for (const url of urls) {
    if (await caches.match(url)) continue;
    await (await fetch(url)).arrayBuffer();
    await new Promise((resolve) => setTimeout(resolve, 60)); // the game comes first
  }
}

// The bar runs on from wherever it is to its end and then the curtain goes up.
function finishBoot() {
  const boot = document.querySelector("#boot");
  const bar = boot.querySelector(".boot-bar i");
  bar.style.transform = getComputedStyle(bar).transform;
  bar.style.animation = "none";
  void bar.offsetWidth;
  bar.style.transform = "scaleX(1)";
  boot.classList.add("done");
}

async function start() {
  prepareGame(state, ALPHABET);
  view.update(state);
  // Today's challenge may have been finished before there was a wardrobe.
  if (challengeStatus() === "done") recordChallenge(resumeChallenge());
  news = [];

  const native = await setupNative({
    onBack() {
      return goBack();
    }
  });
  // Only what the first screen needs: a picture of the world and the letters. All the rest
  // comes while the game is played already.
  stage.setOutfit(outfitOf(wardrobe));
  layout();
  const fonts = Promise.all(["Titan One", "Nunito"].map((name) => document.fonts.load(`16px "${name}"`, "ačžš"))).then(layout);
  const patience = new Promise((resolve) => window.setTimeout(resolve, 6000));
  await Promise.race([Promise.allSettled([stage.setWorld(worldNow(), state.round.answer), fonts]), patience]);
  render();
  layout();
  finishBoot();
  window.setTimeout(() => document.querySelector("#boot")?.remove(), 1000);
  native.ready();

  const observer = new ResizeObserver(queueLayout);
  observer.observe(view.$("stage"));
  observer.observe(view.$("word"));
  window.addEventListener("resize", queueLayout);

  await raiseStage();
  // The first tap may have asked for it already.
  if (sound.on && !navigator.connection?.saveData) sound.fetch().catch(() => {});
  loadRest();
}

// Gets the 3D stage ready behind the picture and then puts it in its place.
async function raiseStage() {
  const next = await createStage();
  const fit = () => next.resize(window.innerWidth, window.innerHeight, view.stageRect());
  next.setOutfit(outfitOf(wardrobe));
  fit();
  // Without a connection the picture stays and it is tried again.
  let loaded = false;
  for (let round, shown; !loaded || !shown || state.round !== round;) {
    if (round && (!loaded || !shown)) await new Promise((resolve) => window.setTimeout(resolve, 4000));
    ({ round } = state); // another word may have come meanwhile
    [loaded, shown] = await Promise.all([loaded || next.load(), next.setWorld(worldNow(), round.answer)]
      .map((work) => Promise.resolve(work).then(() => true, () => false)));
  }

  const picture = stage;
  stage = next;
  real = true;
  stage.setOutfit(outfitOf(wardrobe));
  setScene();
  if (screen === "wardrobe") stage.pose(true, true);
  fit();
  stage.run(true);
  canvas.classList.add("ready");
  document.body.classList.add("staged");
  window.setTimeout(() => picture.remove(), 900);
}

async function loadRest() {
  await stage.loadClothes().catch(() => {});
  await stage.preload([...state.run.selectedCategoryIds, "izziv"]);
  loadFight();
  loadAtlas().catch(() => (atlas = null));
  if (!isNative() && "serviceWorker" in navigator && window.isSecureContext) {
    keepForOffline().catch(() => {});
  }
}

start();
