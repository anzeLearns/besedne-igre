export const ALPHABET = [
  "A",
  "B",
  "C",
  "Č",
  "D",
  "E",
  "F",
  "G",
  "H",
  "I",
  "J",
  "K",
  "L",
  "M",
  "N",
  "O",
  "P",
  "R",
  "S",
  "Š",
  "T",
  "U",
  "V",
  "Z",
  "Ž"
];

export const LEVEL_THRESHOLDS = [
  { level: 1, minPoints: 0 },
  { level: 2, minPoints: 100 },
  { level: 3, minPoints: 250 },
  { level: 4, minPoints: 500 },
  { level: 5, minPoints: 900 },
  { level: 6, minPoints: 1400 },
  { level: 7, minPoints: 2000 },
  { level: 8, minPoints: 2800 },
  { level: 9, minPoints: 3800 },
  { level: 10, minPoints: 5000 }
];

export const MAX_LIVES = 5;
export const WORD_BASE_POINTS = 100;
export const UNUSED_MISTAKE_POINTS = 10;
export const LETTER_COMPLETE_BONUS = 250;
export const PERFECT_LETTER_BONUS = 150;

const ALL_CATEGORIES = ["hrana", "zival", "predmet", "drzava", "poklic", "mesto"];

export const STAGE_CONFIGS = [
  { categoryPool: ALL_CATEGORIES.slice(0, 3), maxAnswerLetters: 5 },
  { categoryPool: ALL_CATEGORIES.slice(0, 4) },
  { categoryPool: ALL_CATEGORIES.slice(0, 5) },
  { categoryPool: ALL_CATEGORIES }
];

// Mistakes allowed per word at each letter. The words get harder, so there are more.
export const MISTAKES = [6, 6, 7, 7, 8];

export function getStageConfig(completedLettersCount) {
  return STAGE_CONFIGS[Math.min(completedLettersCount, STAGE_CONFIGS.length - 1)];
}

// How hard the words of each letter are, from its first category to its last
// (see word-level.js: 0-1 easy, 1-2 medium, 2-3 hard). It never goes down again.
export const LETTER_LEVELS = [
  [0, 0.8], [0.3, 1.2], [0.7, 1.6], [1.1, 2], [1.5, 2.3], [1.8, 2.5], [2, 2.7], [2.2, 2.8], [2.4, 2.9], [2.5, 3]
];

export function getTargetLevel(completedLettersCount, categoryIndex) {
  const [from, to] = LETTER_LEVELS[Math.min(completedLettersCount, LETTER_LEVELS.length - 1)];
  const last = getStageConfig(completedLettersCount).categoryPool.length - 1;
  return from + ((to - from) * categoryIndex) / last;
}

export function createGameState(profile) {
  return {
    profile,
    run: {
      lives: MAX_LIVES,
      runPoints: 0,
      completedLettersCount: 0,
      usedAnswers: new Set(),
      carriedWrongGuessCount: 0,
      currentLetter: "",
      categoryCountForLetter: 3,
      selectedCategoryIds: [],
      categoryResults: [],
      currentCategoryIndex: 0,
      failedWordThisLetter: false,
      hintAvailableForLetter: true,
      hintUsedForCurrentLetter: false,
      recentLetters: []
    },
    round: {
      answer: "",
      categoryId: "",
      revealedLetters: new Set(),
      wrongLetters: new Set(),
      startingWrongGuessCount: 0,
      wrongGuessCount: 0,
      maxWrongGuesses: 6,
      status: "playing",
      pointsAwardedLastStep: 0,
      lastLetterBonus: 0,
      lastPerfectBonus: 0,
      lastLifeGained: false,
      hintRevealedLetter: "",
      finalSummary: null,
      boss: null
    },
    effects: createEmptyEffects()
  };
}

export function createEmptyEffects() {
  return {
    correctLetter: "",
    wrongLetter: "",
    hintRevealedLetter: "",
    hintUnavailable: false,
    lockedLetter: "",
    trick: "",
    pulseMistakes: false,
    bumpStage: false,
    pulseBanner: false,
    pulseLife: false
  };
}

export function getCategoryCountForCompletedLetters(completedLettersCount) {
  return getStageConfig(completedLettersCount).categoryPool.length;
}

export function getMaxWrongGuessesForCompletedLetters(completedLettersCount) {
  return MISTAKES[Math.min(completedLettersCount, MISTAKES.length - 1)];
}

export function getMaxAnswerLettersForCompletedLetters(completedLettersCount) {
  return getStageConfig(completedLettersCount).maxAnswerLetters || Number.POSITIVE_INFINITY;
}

export function getCategoryPoolForCompletedLetters(completedLettersCount) {
  return getStageConfig(completedLettersCount).categoryPool;
}

export function getLevelInfo(totalPoints) {
  const current = [...LEVEL_THRESHOLDS].reverse().find((entry) => totalPoints >= entry.minPoints) || LEVEL_THRESHOLDS[0];
  const next = LEVEL_THRESHOLDS.find((entry) => entry.level === current.level + 1) || null;

  return {
    currentLevel: current.level,
    currentMin: current.minPoints,
    nextLevel: next?.level || null,
    nextMin: next?.minPoints || null,
    progressValue: totalPoints - current.minPoints,
    progressMax: next ? next.minPoints - current.minPoints : 1,
    progressPercent: next
      ? Math.min(100, ((totalPoints - current.minPoints) / (next.minPoints - current.minPoints)) * 100)
      : 100
  };
}

export function normalizeInput(value) {
  return (value || "").trim().toLocaleUpperCase("sl-SI");
}
