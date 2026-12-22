import { naCrkoCategories } from "../data/na-crko-data.js";
import { UNUSED_MISTAKE_POINTS, WORD_BASE_POINTS, createEmptyEffects, createGameState, normalizeInput } from "./na-crko-state.js";

// The daily challenge: the same twelve hard words for everybody, one attempt a
// day. Words get harder within a day and from Monday to Sunday.
export const WORDS_PER_DAY = 12;
export const CHALLENGE_LIVES = 3;
export const CHALLENGE_MISTAKES = 4;
const WEEKS = 3; // all 252 words are used once before they are shuffled again
const STORAGE_KEY = "vislice-izziv-v1";

// ---------------------------------------------------------------- the calendar
export function dayNumber(date = new Date()) {
  return Math.round(Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 86400000);
}

export const weekday = (day) => (((day + 3) % 7) + 7) % 7; // 0 = Monday

export function msToNextDay(now = new Date()) {
  return new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1) - now;
}

// ---------------------------------------------------------------- the words
function randomFrom(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffle(list, random) {
  const copy = [...list];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

const lettersOf = (word) => new Set(word.replaceAll(" ", ""));

// Hard to guess: rare letters, and few different ones to stumble upon.
function hardness(word, share) {
  const hidden = [...lettersOf(word)].filter((letter) => letter !== word[0]);
  const rarity = hidden.reduce((sum, letter) => sum - Math.log2(share.get(letter)), 0) / hidden.length;
  return rarity + 5 / hidden.length;
}

let tiers;
function wordTiers() {
  if (tiers) return tiers;
  const all = naCrkoCategories.flatMap((category) => category.answers.map((answer) => answer.word));
  const share = new Map();
  for (const word of all) for (const letter of lettersOf(word)) share.set(letter, (share.get(letter) || 0) + 1 / all.length);

  const seen = new Set();
  const size = WORDS_PER_DAY * WEEKS;
  const words = naCrkoCategories
    .flatMap((category) => category.answers
      .filter((answer) => answer.difficulty === "hard" && lettersOf(answer.word).size > 1)
      .map((answer) => ({ word: answer.word, categoryId: category.id, hardness: hardness(answer.word, share) })))
    .filter(({ word }) => !seen.has(word) && seen.add(word))
    .sort((a, b) => a.hardness - b.hardness || (a.word < b.word ? -1 : 1))
    .slice(-size * 7);
  tiers = Array.from({ length: 7 }, (_, i) => words.slice(i * size, (i + 1) * size));
  return tiers;
}

export function wordsForDay(day) {
  const week = Math.floor((day + 3) / 7);
  const cycle = Math.floor(week / WEEKS);
  const tier = weekday(day);
  const start = (week - cycle * WEEKS) * WORDS_PER_DAY;
  return shuffle(wordTiers()[tier], randomFrom(cycle * 7 + tier + 1))
    .slice(start, start + WORDS_PER_DAY)
    .sort((a, b) => a.hardness - b.hardness);
}

// ---------------------------------------------------------------- one attempt
let memory = null; // keeps the attempt when the browser blocks storage

function readRecord() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || memory;
  } catch (error) {
    return memory;
  }
}

function save(state) {
  const { run, round } = state;
  memory = {
    day: run.day,
    index: run.currentCategoryIndex,
    lives: run.lives,
    points: run.runPoints,
    results: run.categoryResults,
    right: [...round.revealedLetters],
    wrong: [...round.wrongLetters],
    status: round.status,
    lastPoints: round.pointsAwardedLastStep
  };
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(memory));
  } catch (error) {
    // Keep playing; the attempt then only lasts until the page is closed.
  }
}

// "new", "playing" or "done". Turning the clock back does not give a new attempt.
export function challengeStatus(today = dayNumber()) {
  const record = readRecord();
  if (!record || record.day < today) return "new";
  return record.status === "game-over" ? "done" : "playing";
}

function setWord(state, index) {
  const { word, categoryId } = state.words[index];
  state.run.currentCategoryIndex = index;
  state.run.currentLetter = word[0];
  Object.assign(state.round, {
    answer: word,
    categoryId,
    revealedLetters: new Set([word[0]]),
    wrongLetters: new Set(),
    wrongGuessCount: 0,
    maxWrongGuesses: CHALLENGE_MISTAKES,
    status: "playing",
    pointsAwardedLastStep: 0
  });
  state.effects = createEmptyEffects();
}

function emptyState(day) {
  const state = createGameState({ totalPoints: 0, bestRunPoints: 0, bestCompletedLetters: 0 });
  state.mode = "challenge";
  state.words = wordsForDay(day);
  Object.assign(state.run, {
    day,
    lives: CHALLENGE_LIVES,
    maxLives: CHALLENGE_LIVES,
    hintAvailableForLetter: false,
    selectedCategoryIds: state.words.map(({ categoryId }) => categoryId),
    categoryResults: state.words.map(() => "pending")
  });
  setWord(state, 0);
  return state;
}

// Stands behind the rules until the attempt starts; the page hides its word.
export function previewChallenge(today = dayNumber()) {
  const state = emptyState(today);
  state.preview = true;
  return state;
}

// Starting uses up the attempt for the day, so it is saved at once.
export function startChallenge(today = dayNumber()) {
  if (challengeStatus(today) !== "new") return resumeChallenge();
  const state = emptyState(today);
  save(state);
  return state;
}

export function resumeChallenge() {
  const record = readRecord();
  const state = emptyState(record.day);
  setWord(state, record.index);
  Object.assign(state.run, { lives: record.lives, runPoints: record.points, categoryResults: record.results });
  Object.assign(state.round, {
    revealedLetters: new Set(record.right),
    wrongLetters: new Set(record.wrong),
    wrongGuessCount: record.wrong.length,
    status: record.status,
    pointsAwardedLastStep: record.lastPoints
  });
  return state;
}

export const solvedCount = (state) => state.run.categoryResults.filter((result) => result === "solved").length;

export function guessChallenge(state, rawLetter) {
  const letter = normalizeInput(rawLetter);
  const { round, run } = state;
  if (round.status !== "playing" || !letter || round.revealedLetters.has(letter) || round.wrongLetters.has(letter)) return;
  state.effects = createEmptyEffects();
  const last = run.currentCategoryIndex === state.words.length - 1;

  if (round.answer.includes(letter)) {
    state.effects.correctLetter = letter;
    round.revealedLetters.add(letter);
    if ([...lettersOf(round.answer)].every((l) => round.revealedLetters.has(l))) {
      round.pointsAwardedLastStep = WORD_BASE_POINTS + (round.maxWrongGuesses - round.wrongGuessCount) * UNUSED_MISTAKE_POINTS;
      run.runPoints += round.pointsAwardedLastStep;
      run.categoryResults[run.currentCategoryIndex] = "solved";
      round.status = last ? "game-over" : "word-solved";
    }
  } else {
    round.wrongLetters.add(letter);
    round.wrongGuessCount += 1;
    Object.assign(state.effects, { wrongLetter: letter, pulseMistakes: true });
    if (round.wrongGuessCount >= round.maxWrongGuesses) {
      run.lives -= 1;
      run.categoryResults[run.currentCategoryIndex] = "failed";
      state.effects.pulseLife = true;
      round.status = run.lives <= 0 || last ? "game-over" : "word-failed";
    }
  }
  save(state);
}

export function advanceChallenge(state) {
  if (!["word-solved", "word-failed"].includes(state.round.status)) return;
  setWord(state, state.run.currentCategoryIndex + 1);
  save(state);
}
