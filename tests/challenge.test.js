import assert from "node:assert/strict";
import { beforeEach, test } from "node:test";
import { naCrkoCategories } from "../src/data/na-crko-data.js";
import {
  CHALLENGE_LIVES, CHALLENGE_MISTAKES, WEEKS, WORDS_PER_DAY, advanceChallenge, challengeStatus, dayNumber, guessChallenge,
  msToNextDay, resumeChallenge, solvedCount, startChallenge, weekday, wordsForDay
} from "../src/game/challenge.js";

const store = new Map();
globalThis.localStorage = {
  getItem: (key) => store.get(key) ?? null,
  setItem: (key, value) => store.set(key, value)
};
beforeEach(() => store.clear());

const MONDAY = dayNumber(new Date(2026, 11, 21));
const hard = new Map(naCrkoCategories.flatMap((c) => c.answers.filter((a) => a.difficulty === "hard").map((a) => [a.word, c.id])));
const miss = (state) => guessChallenge(state, [..."XYWQĐABCČDEFGHIJKLMNOPRSŠTUVZŽ"].find((l) => !state.round.answer.includes(l) && !state.round.wrongLetters.has(l)));
const fail = (state) => { for (let i = 0; i < CHALLENGE_MISTAKES; i += 1) miss(state); };
const solve = (state) => { for (const letter of new Set(state.round.answer.replaceAll(" ", ""))) guessChallenge(state, letter); };

test("every day has its own hard words, the same for everybody", () => {
  for (let day = MONDAY; day < MONDAY + 400; day += 1) {
    const words = wordsForDay(day);
    assert.equal(words.length, WORDS_PER_DAY);
    assert.deepEqual(words, wordsForDay(day));
    words.forEach(({ word }) => assert.ok(hard.has(word), word));
  }
  const days = WEEKS * 7;
  const start = Math.ceil((MONDAY + 3) / days) * days - 3;
  const cycle = Array.from({ length: days }, (_, i) => wordsForDay(start + i).map((w) => w.word)).flat();
  assert.equal(new Set(cycle).size, days * WORDS_PER_DAY);
  for (let i = 0; i < 30; i += 1) {
    const both = [...wordsForDay(MONDAY + i), ...wordsForDay(MONDAY + i + 1)].map((w) => w.word);
    assert.equal(new Set(both).size, WORDS_PER_DAY * 2);
  }
});

test("words get harder through the day and through the week", () => {
  assert.equal(weekday(MONDAY), 0);
  for (let day = MONDAY; day < MONDAY + 7; day += 1) {
    const words = wordsForDay(day);
    words.slice(1).forEach((word, i) => assert.ok(word.hardness >= words[i].hardness));
    if (day > MONDAY) assert.ok(words[0].hardness >= wordsForDay(day - 1).at(-1).hardness);
  }
});

test("one attempt a day: closing the page never brings anything back", () => {
  assert.equal(challengeStatus(MONDAY), "new");
  let state = startChallenge(MONDAY);
  assert.equal(challengeStatus(MONDAY), "playing");
  miss(state);
  state = startChallenge(MONDAY);
  assert.equal(state.round.wrongGuessCount, 1);
  for (let i = 0; i < CHALLENGE_MISTAKES - 1; i += 1) miss(state);
  state = resumeChallenge();
  assert.equal(state.round.status, "word-failed");
  advanceChallenge(state);
  solve(state);
  assert.equal(state.run.runPoints, 100 + CHALLENGE_MISTAKES * 10);
  advanceChallenge(state);
  for (let i = 1; i < CHALLENGE_LIVES; i += 1) { fail(state); advanceChallenge(state); }
  assert.equal(state.round.status, "game-over");
  assert.equal(challengeStatus(MONDAY), "done");
  state = startChallenge(MONDAY);
  assert.equal(state.round.status, "game-over");
  assert.equal(solvedCount(state), 1);
  assert.equal(challengeStatus(MONDAY - 1), "done", "turning the clock back");
  assert.equal(challengeStatus(MONDAY + 1), "new");
});

test("solving all words finishes the challenge", () => {
  const state = startChallenge(MONDAY + 2);
  for (let i = 0; i < WORDS_PER_DAY; i += 1) { solve(state); advanceChallenge(state); }
  assert.equal(state.round.status, "game-over");
  assert.equal(solvedCount(state), WORDS_PER_DAY);
  assert.equal(state.run.lives, CHALLENGE_LIVES);
});

test("the next challenge starts at local midnight", () => {
  assert.equal(msToNextDay(new Date(2026, 11, 22, 23, 30)), 30 * 60000);
});

test("a new word list does not change an attempt that is under way", () => {
  const state = startChallenge(MONDAY + 7);
  miss(state);
  const saved = JSON.parse(store.get("vislice-izziv-v1"));
  saved.words[0] = { word: "ZMAJ", categoryId: "zival" };
  store.set("vislice-izziv-v1", JSON.stringify(saved));
  assert.equal(resumeChallenge().round.answer, "ZMAJ");

  delete saved.words; // saved by the first version
  store.set("vislice-izziv-v1", JSON.stringify(saved));
  const old = resumeChallenge();
  assert.equal(old.round.status, "playing");
  assert.equal(old.round.wrongGuessCount, 0);
  assert.equal(old.run.lives, CHALLENGE_LIVES);
});
