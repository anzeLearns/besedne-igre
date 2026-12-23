import { BOSSES, pickBoss } from "../data/bosses.js";
import { naCrkoCategories } from "../data/na-crko-data.js";
import { MAX_MISTAKES, createEmptyEffects, getMaxAnswerLettersForCompletedLetters, getTargetLevel, normalizeInput } from "./na-crko-state.js";
import { lettersOf, wordLevel } from "./word-level.js";

// A thief waits after every finished letter with one more word on it. The cowboy
// stands on a stack of boards and every mistake pulls one out. A defeat costs only
// the hat. After the first mistake the thief plays a trick, later in the game twice.
export const BOSS_POINTS = 300;
const TRICKS_TWICE = 3; // finished letters
const VOWELS = new Set(["A", "E", "I", "O", "U"]);
const DUST_LETTERS = 2;

const pick = (list) => list[Math.floor(Math.random() * list.length)];
export const isBoss = (state) => Boolean(state.round.boss);
export const isVowel = (letter) => VOWELS.has(letter);

const hidden = ({ round }) => [...lettersOf(round.answer)].filter((letter) => !round.revealedLetters.has(letter));
const found = ({ run, round }) => [...round.revealedLetters].filter((letter) => letter !== run.currentLetter);

// How much of the word is known, from 0 to 1; the thief gets nervous.
export const solvedShare = (state) => found(state).length / (lettersOf(state.round.answer).size - 1);

// A word on the letter just finished, a little harder than its last one.
function pickWord({ run }) {
  const target = getTargetLevel(run.completedLettersCount, run.selectedCategoryIds.length - 1);
  const longest = getMaxAnswerLettersForCompletedLetters(run.completedLettersCount);
  const all = naCrkoCategories.flatMap((category) => category.answers
    .filter(({ word }) => word.startsWith(run.currentLetter) && word.replaceAll(" ", "").length <= longest)
    .map((entry) => ({ word: entry.word, categoryId: category.id, distance: Math.abs(wordLevel(entry) - target) })));
  const unused = all.filter(({ word }) => !run.usedAnswers.has(word));
  const words = unused.length ? unused : all;
  const long = words.filter(({ word }) => lettersOf(word).size > 4); // enough letters for a fight
  const pool = long.length ? long : words;
  const nearest = Math.min(...pool.map(({ distance }) => distance));
  return pick(pool.filter(({ distance }) => distance <= nearest + 0.35));
}

export function startBoss(state) {
  const { word, categoryId } = pickWord(state);
  const id = state.run.nextBoss;
  state.run.nextBoss = pickBoss(id);
  Object.assign(state.round, {
    answer: word,
    categoryId,
    revealedLetters: new Set([state.run.currentLetter]),
    wrongLetters: new Set(),
    wrongGuessCount: 0,
    maxWrongGuesses: MAX_MISTAKES,
    status: "playing",
    pointsAwardedLastStep: 0,
    boss: { id, chests: [], trick: BOSSES[id].trick, tricks: state.run.completedLettersCount < TRICKS_TWICE ? 1 : 2, active: false, stolen: "", dust: 0 }
  });
  state.effects = createEmptyEffects();
}

export const isLocked = ({ round }, letter) => Boolean(round.boss?.active && round.boss.trick === "padlock" && isVowel(letter));

// A trick that would change nothing now is tried again after the next mistake.
function playTrick(state) {
  const { boss } = state.round;
  const possible = {
    thief: found(state).length > 0,
    dust: hidden(state).length >= DUST_LETTERS,
    padlock: hidden(state).some(isVowel) && hidden(state).some((letter) => !isVowel(letter))
  };
  if (!possible[boss.trick]) return;

  boss.tricks -= 1;
  boss.active = true;
  if (boss.trick === "thief") {
    boss.stolen = pick(found(state));
    state.round.revealedLetters.delete(boss.stolen);
  } else if (boss.trick === "dust") boss.dust = DUST_LETTERS;
  state.effects.trick = boss.trick;
}

export function guessBoss(state, rawLetter) {
  const letter = normalizeInput(rawLetter);
  const { round, run } = state;
  if (round.status !== "playing" || !letter || round.revealedLetters.has(letter) || round.wrongLetters.has(letter)) return;
  const { boss } = round;
  state.effects = createEmptyEffects();
  if (isLocked(state, letter)) {
    state.effects.lockedLetter = letter;
    return;
  }

  if (round.answer.includes(letter)) {
    state.effects.correctLetter = letter;
    round.revealedLetters.add(letter);
    if (boss.active) {
      if (boss.trick === "thief" && letter === boss.stolen) {
        boss.stolen = "";
        boss.active = false;
      } else if (boss.trick === "dust" && (boss.dust -= 1) === 0) boss.active = false;
      else if (boss.trick === "padlock") boss.active = false;
    }
    if (hidden(state).length) return;
    boss.active = false;
    boss.flawless = round.wrongGuessCount === 0;
    round.pointsAwardedLastStep = BOSS_POINTS;
    run.runPoints += BOSS_POINTS;
    round.status = "boss-won";
  } else {
    round.wrongLetters.add(letter);
    round.wrongGuessCount += 1;
    Object.assign(state.effects, { wrongLetter: letter, pulseMistakes: true });
    if (round.wrongGuessCount < round.maxWrongGuesses) {
      if (boss.tricks && !boss.active) playTrick(state);
      return;
    }
    boss.active = false;
    round.status = "boss-lost";
  }
  run.usedAnswers.add(round.answer);
}
