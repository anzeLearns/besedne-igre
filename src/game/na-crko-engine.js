import { naCrkoCategories } from "../data/na-crko-data.js";
import { guessBoss, startBoss } from "./boss.js";
import {
  LETTER_COMPLETE_BONUS,
  MAX_LIVES,
  PERFECT_LETTER_BONUS,
  STAGE_CONFIGS,
  UNUSED_MISTAKE_POINTS,
  WORD_BASE_POINTS,
  createEmptyEffects,
  getCategoryCountForCompletedLetters,
  getCategoryPoolForCompletedLetters,
  getMaxAnswerLettersForCompletedLetters,
  getMaxWrongGuessesForCompletedLetters,
  getTargetLevel,
  normalizeInput
} from "./na-crko-state.js";
import { saveProfile } from "./na-crko-storage.js";
import { wordLevel } from "./word-level.js";

const LETTERS_BEFORE_REPEAT = 5;

function randomItem(items) {
  return items[Math.floor(Math.random() * items.length)];
}

function shuffle(items) {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function getHiddenLetters(state) {
  return [...new Set([...state.round.answer])].filter((letter) => {
    return letter !== " " && letter !== state.run.currentLetter && !state.round.revealedLetters.has(letter);
  });
}

function getCategoryById(categoryId) {
  return naCrkoCategories.find((category) => category.id === categoryId);
}

// Unused words for a letter, each with its distance from the difficulty the
// player should meet at this point of the run.
function getOptions(state, categoryId, letter, categoryIndex) {
  const { completedLettersCount, usedAnswers } = state.run;
  const maxAnswerLetters = getMaxAnswerLettersForCompletedLetters(completedLettersCount);
  const target = getTargetLevel(completedLettersCount, categoryIndex);

  return getCategoryById(categoryId).answers
    .filter((entry) => {
      return (
        entry.word.startsWith(letter) &&
        entry.word.replaceAll(" ", "").length <= maxAnswerLetters &&
        !usedAnswers.has(entry.word)
      );
    })
    .map((entry) => {
      const above = wordLevel(entry) - target;
      const tooHard = above > 0 && [1, 2].includes(completedLettersCount) ? 2 : 1; // hard words come later
      return { word: entry.word, distance: Math.abs(above) * tooHard };
    });
}

// How far from the wanted difficulty a word may be: loose at the start, where
// there are few short words, so that no two games begin alike.
const tolerance = (state) => (state.run.completedLettersCount < 3 ? 0.5 : 0.28);

const nearest = (options) => Math.min(...options.map((option) => option.distance));

// Letters with a word in every category, and how well those words fit.
function rateLetters(state, categoryIds) {
  return state.profileAlphabet
    .map((letter) => ({
      letter,
      distance: categoryIds.reduce((sum, id, i) => sum + nearest(getOptions(state, id, letter, i)), 0) / categoryIds.length
    }))
    .filter((candidate) => Number.isFinite(candidate.distance));
}

function pickLetter(state, categoryIds) {
  let candidates = rateLetters(state, categoryIds);

  // When fitting words run out, all of them come back rather than easier ones.
  if (!candidates.length || nearest(candidates) > 0.5) {
    state.run.usedAnswers = new Set();
    candidates = rateLetters(state, categoryIds);
  }
  if (!candidates.length) throw new Error("No playable setup available for Vislice Na črko.");

  const fresh = candidates.filter((candidate) => !state.run.recentLetters.includes(candidate.letter));
  const pool = fresh.length ? fresh : candidates;
  const limit = Math.max(tolerance(state), nearest(pool) + 0.08);
  return randomItem(pool.filter((candidate) => candidate.distance <= limit)).letter;
}

function buildNewWordRound(state) {
  const categoryId = state.run.selectedCategoryIds[state.run.currentCategoryIndex];
  const options = getOptions(state, categoryId, state.run.currentLetter, state.run.currentCategoryIndex);
  const limit = Math.max(tolerance(state), nearest(options) + 0.08);
  const selectedEntry = randomItem(options.filter((option) => option.distance <= limit));
  const maxWrongGuesses = getMaxWrongGuessesForCompletedLetters(state.run.completedLettersCount);
  const startingWrongGuessCount = Math.min(state.run.carriedWrongGuessCount, maxWrongGuesses);

  state.round.answer = selectedEntry.word;
  state.round.categoryId = categoryId;
  state.round.revealedLetters = new Set([state.run.currentLetter]);
  state.round.wrongLetters = new Set();
  state.round.startingWrongGuessCount = startingWrongGuessCount;
  state.round.wrongGuessCount = startingWrongGuessCount;
  state.round.maxWrongGuesses = maxWrongGuesses;
  state.round.status = "playing";
  state.round.pointsAwardedLastStep = 0;
  state.round.lastLetterBonus = 0;
  state.round.lastPerfectBonus = 0;
  state.round.lastLifeGained = false;
  state.round.hintRevealedLetter = "";
  state.round.finalSummary = null;
  state.round.boss = null;
  state.effects = createEmptyEffects();
}

function setupNextLetter(state) {
  state.run.categoryCountForLetter = getCategoryCountForCompletedLetters(state.run.completedLettersCount);
  // Words get harder from category to category. Once all six are in play their
  // order changes, so that the hardest word is not always a place.
  const { completedLettersCount } = state.run;
  const pool = getCategoryPoolForCompletedLetters(completedLettersCount);
  const selectedCategories = completedLettersCount >= STAGE_CONFIGS.length - 1 ? shuffle(pool) : [...pool];

  state.run.currentLetter = pickLetter(state, selectedCategories);
  state.run.recentLetters = [...state.run.recentLetters, state.run.currentLetter].slice(-LETTERS_BEFORE_REPEAT);
  state.run.selectedCategoryIds = selectedCategories;
  state.run.categoryResults = selectedCategories.map(() => "pending");
  state.run.currentCategoryIndex = 0;
  state.run.carriedWrongGuessCount = 0;
  state.run.failedWordThisLetter = false;
  state.run.hintAvailableForLetter = true;
  state.run.hintUsedForCurrentLetter = false;
  buildNewWordRound(state);
}

function isRoundSolved(state) {
  return [...state.round.answer].every((character) => {
    return character === " " || state.round.revealedLetters.has(character);
  });
}

function calculateWordPoints(state) {
  return WORD_BASE_POINTS + (state.round.maxWrongGuesses - state.round.wrongGuessCount) * UNUSED_MISTAKE_POINTS;
}

function commitGameOver(state) {
  const runPoints = state.run.runPoints;
  const completedLetters = state.run.completedLettersCount;
  const previousBestRun = state.profile.bestRunPoints;
  const previousBestLetters = state.profile.bestCompletedLetters;
  const profile = {
    totalPoints: state.profile.totalPoints + runPoints,
    bestRunPoints: Math.max(state.profile.bestRunPoints, runPoints),
    bestCompletedLetters: Math.max(state.profile.bestCompletedLetters, completedLetters)
  };

  state.profile = profile;
  state.round.status = "game-over";
  state.round.finalSummary = {
    runPoints,
    completedLetters,
    beatBestRun: runPoints > previousBestRun,
    beatBestLetters: completedLetters > previousBestLetters
  };

  saveProfile(profile);
}

export function prepareGame(state, alphabet) {
  state.profileAlphabet = alphabet;
  startNewRun(state);
}

export function startNewRun(state) {
  state.run.lives = MAX_LIVES;
  state.run.runPoints = 0;
  state.run.completedLettersCount = 0;
  state.run.usedAnswers = new Set();
  state.run.recentLetters = [];
  state.run.carriedWrongGuessCount = 0;
  state.run.hintAvailableForLetter = true;
  state.run.hintUsedForCurrentLetter = false;
  state.effects = createEmptyEffects();
  setupNextLetter(state);
}

export function clearEffects(state) {
  state.effects = createEmptyEffects();
}

export function guessLetter(state, rawLetter) {
  if (state.round.boss) {
    guessBoss(state, rawLetter);
    return;
  }

  const letter = normalizeInput(rawLetter);
  if (state.round.status !== "playing") {
    return;
  }

  if (!letter || state.round.revealedLetters.has(letter) || state.round.wrongLetters.has(letter)) {
    return;
  }

  state.effects = createEmptyEffects();

  if (state.round.answer.includes(letter)) {
    state.effects.correctLetter = letter;
    state.round.revealedLetters.add(letter);

    if (isRoundSolved(state)) {
      const points = calculateWordPoints(state);
      state.round.pointsAwardedLastStep = points;
      state.run.runPoints += points;
      state.run.usedAnswers.add(state.round.answer);
      state.run.categoryResults[state.run.currentCategoryIndex] = "solved";
      state.round.status = "word-solved";
      state.effects.pulseBanner = true;
    }

    return;
  }

  state.round.wrongLetters.add(letter);
  state.round.wrongGuessCount = state.round.startingWrongGuessCount + state.round.wrongLetters.size;
  state.effects.wrongLetter = letter;
  state.effects.pulseMistakes = true;
  state.effects.bumpStage = true;

  if (state.round.wrongGuessCount >= state.round.maxWrongGuesses) {
    state.round.status = "word-failed";
    state.round.pointsAwardedLastStep = 0;
    state.run.lives = Math.max(0, state.run.lives - 1);
    state.run.carriedWrongGuessCount = 0;
    state.run.failedWordThisLetter = true;
    state.run.usedAnswers.add(state.round.answer);
    state.run.categoryResults[state.run.currentCategoryIndex] = "failed";
    state.effects.pulseLife = true;

    if (state.run.lives <= 0) {
      commitGameOver(state);
    }
  }
}

export function useHint(state) {
  if (state.round.status !== "playing" || state.round.boss) {
    return;
  }

  state.effects = createEmptyEffects();

  const hiddenLetters = getHiddenLetters(state);
  if (!state.run.hintAvailableForLetter || state.run.hintUsedForCurrentLetter || hiddenLetters.length === 0) {
    state.effects.hintUnavailable = true;
    return;
  }

  const revealedLetter = randomItem(hiddenLetters);
  state.run.hintAvailableForLetter = false;
  state.run.hintUsedForCurrentLetter = true;
  state.round.hintRevealedLetter = revealedLetter;
  state.effects.hintRevealedLetter = revealedLetter;
  state.round.revealedLetters.add(revealedLetter);

  if (isRoundSolved(state)) {
    const points = calculateWordPoints(state);
    state.round.pointsAwardedLastStep = points;
    state.run.runPoints += points;
    state.run.usedAnswers.add(state.round.answer);
    state.run.categoryResults[state.run.currentCategoryIndex] = "solved";
    state.round.status = "word-solved";
    state.effects.pulseBanner = true;
  }
}

export function advanceState(state) {
  if (state.round.status === "game-over") {
    startNewRun(state);
    return;
  }

  if (state.round.status === "word-solved" || state.round.status === "word-failed") {
    const isLastCategory = state.run.currentCategoryIndex >= state.run.selectedCategoryIds.length - 1;

    if (!isLastCategory) {
      if (state.round.status === "word-solved") {
        state.run.carriedWrongGuessCount = Math.max(0, state.round.wrongGuessCount - 2);
      } else {
        state.run.carriedWrongGuessCount = 0;
      }

      state.run.currentCategoryIndex += 1;
      buildNewWordRound(state);
      return;
    }

    const perfectBonus = state.run.failedWordThisLetter ? 0 : PERFECT_LETTER_BONUS;
    const bonusLifeBefore = state.run.lives;

    state.run.runPoints += LETTER_COMPLETE_BONUS + perfectBonus;
    state.run.completedLettersCount += 1;
    state.run.lives = Math.min(MAX_LIVES, state.run.lives + 1);
    state.round.lastLetterBonus = LETTER_COMPLETE_BONUS;
    state.round.lastPerfectBonus = perfectBonus;
    state.round.lastLifeGained = state.run.lives > bonusLifeBefore;
    state.round.status = "letter-complete";
    state.effects.pulseBanner = true;
    state.effects.pulseLife = state.run.lives > bonusLifeBefore;
    return;
  }

  if (state.round.status === "letter-complete") {
    startBoss(state);
    return;
  }

  if (state.round.status === "boss-won" || state.round.status === "boss-lost") {
    setupNextLetter(state);
  }
}

export function getCurrentCategory(state) {
  return getCategoryById(state.round.categoryId);
}

export function getSelectedCategories(state) {
  return state.run.selectedCategoryIds.map((categoryId) => getCategoryById(categoryId));
}
