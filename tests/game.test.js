import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { test } from "node:test";
import { BOSSES } from "../src/data/bosses.js";
import { naCrkoCategories } from "../src/data/na-crko-data.js";
import { advanceState, guessLetter, prepareGame } from "../src/game/na-crko-engine.js";
import { ALPHABET, LETTER_LEVELS, MAX_MISTAKES, STAGE_CONFIGS, createGameState, getTargetLevel } from "../src/game/na-crko-state.js";
import { createDefaultProfile } from "../src/game/na-crko-storage.js";
import { wordLevel } from "../src/game/word-level.js";
import { SPOTS } from "../src/scene/spots.js";
import { SHOWN, WORLDS, pickItems } from "../src/scene/worlds.js";

globalThis.localStorage ??= { getItem: () => null, setItem() {}, removeItem() {} };

function newGame() {
  const state = createGameState(createDefaultProfile());
  prepareGame(state, ALPHABET);
  return state;
}
const solve = (state) => [...new Set(state.round.answer.replaceAll(" ", ""))].forEach((letter) => guessLetter(state, letter));
const fail = (state) => ALPHABET.filter((letter) => !state.round.answer.includes(letter)).forEach((letter) => guessLetter(state, letter));

test("every category has a world, both backgrounds, items and a badge", () => {
  assert.deepEqual([...naCrkoCategories.map((c) => c.id), "izziv", ...Object.values(BOSSES).map(({ world }) => world)].sort(), Object.keys(WORLDS).sort());
  for (const [id, { world, slot }] of Object.entries(BOSSES)) {
    const plates = ["L", "L-depth", "P", "P-depth"].map((plate) => `worlds/${world}-${plate}.webp`);
    for (const file of [...plates, `icons/cat-${id}.webp`, `models/${id}.glb`, `models/chest-${slot}.glb`]) assert.ok(existsSync(`assets/${file}`), file);
  }
  for (const { id } of naCrkoCategories) {
    for (const file of [`worlds/${id}-L.webp`, `worlds/${id}-P.webp`, `worlds/${id}-L-things.webp`, `worlds/${id}-P-things.webp`, `icons/cat-${id}.webp`]) {
      assert.ok(existsSync(`assets/${file}`), file);
    }
  }
});

test("an item never gives the answer away", () => {
  for (const { id, answers } of naCrkoCategories) {
    const words = new Set(answers.map((a) => a.word));
    for (const [item, giveaways] of Object.entries(WORLDS[id].items)) {
      for (const word of giveaways) {
        assert.ok(words.has(word), `${id}/${item}: ${word} is not one of the answers`);
        for (let i = 0; i < 20; i += 1) assert.ok(!pickItems(id, word, SHOWN).includes(item));
      }
    }
    for (const word of words) assert.ok(pickItems(id, word, SHOWN).length >= SHOWN - 1, `${id}: ${word}`);
  }
});

test("every item has its place in both pictures of its world", () => {
  for (const [id, { items }] of Object.entries(WORLDS)) {
    if (!Object.keys(items).length) continue;
    for (const [orientation, [width, height]] of [["L", [2176, 1224]], ["P", [1224, 2176]]]) {
      const spots = SPOTS[id][orientation];
      assert.deepEqual(Object.keys(spots).sort(), Object.keys(items).sort(), `${id}-${orientation}`);
      for (const [name, [x, y, w, h, ...sheet]] of Object.entries(spots)) {
        assert.ok(x >= 0 && y >= 0 && x + w <= width && y + h <= height, `${id}-${orientation} ${name}`);
        assert.ok([x, y, w, h].every((n) => n % 8 === 0) && sheet.length === 4, name); // whole pixels in the depth map
      }
    }
  }
});

test("there is a still picture for every step", () => {
  for (let wrong = 1; wrong <= MAX_MISTAKES; wrong += 1) assert.ok(existsSync(`assets/still/${MAX_MISTAKES}-${wrong}.webp`));
});

test("a perfect player moves through the letters as before", () => {
  const state = newGame();
  for (const config of [...STAGE_CONFIGS, STAGE_CONFIGS[3], STAGE_CONFIGS[3]]) {
    assert.equal(state.round.maxWrongGuesses, MAX_MISTAKES);
    assert.equal(state.run.selectedCategoryIds.length, config.categoryPool.length);
    for (let i = 0; i < config.categoryPool.length; i += 1) {
      assert.ok(state.round.answer.startsWith(state.run.currentLetter));
      solve(state);
      assert.equal(state.round.status, "word-solved");
      advanceState(state);
    }
    assert.equal(state.round.status, "letter-complete");
    advanceState(state);
    solve(state); // the thief
    assert.equal(state.round.status, "boss-won");
    advanceState(state);
  }
  assert.equal(state.run.completedLettersCount, 6);
});

test("mistakes count for one word only, and the last one ends the game", () => {
  const state = newGame();
  const miss = () => guessLetter(state, ALPHABET.find((letter) => !state.round.answer.includes(letter) && !state.round.wrongLetters.has(letter)));
  for (let i = 1; i < MAX_MISTAKES; i += 1) miss();
  assert.equal(state.round.status, "playing");
  const mistakes = state.round.wrongGuessCount;
  guessLetter(state, state.round.answer[1]);
  assert.equal(state.round.wrongGuessCount, mistakes, "a right letter takes nothing away");
  solve(state);
  advanceState(state);
  assert.equal(state.round.wrongGuessCount, 0, "every word starts without mistakes");
  fail(state);
  assert.equal(state.round.status, "game-over");
  advanceState(state);
  assert.deepEqual([state.round.status, state.run.runPoints, state.run.completedLettersCount], ["playing", 0, 0]);
});

test("a letter without a single mistake brings a bonus", () => {
  for (const mistakes of [0, 1]) {
    const state = newGame();
    if (mistakes) guessLetter(state, ALPHABET.find((letter) => !state.round.answer.includes(letter)));
    while (state.round.status !== "letter-complete") { solve(state); advanceState(state); }
    assert.equal(state.round.lastPerfectBonus > 0, !mistakes);
  }
});

test("the word list is clean", () => {
  for (const { id, answers } of naCrkoCategories) {
    const words = answers.map((a) => a.word);
    assert.equal(new Set(words).size, words.length, `${id} repeats a word`);
    for (const word of words) assert.ok(new Set(word.replaceAll(" ", "")).size > 2, word);
    for (const word of words) assert.ok([...word].every((l) => l === " " || ALPHABET.includes(l)), word);
  }
});

test("words get harder through the categories and through the letters", () => {
  for (let n = 0; n < LETTER_LEVELS.length; n += 1) {
    const last = STAGE_CONFIGS[Math.min(n, 3)].categoryPool.length - 1;
    for (let i = 1; i <= last; i += 1) assert.ok(getTargetLevel(n, i) > getTargetLevel(n, i - 1));
    if (n) assert.ok(getTargetLevel(n, 0) > getTargetLevel(n - 1, 0));
  }

  const levels = Array.from({ length: 30 }, () => []);
  const starts = new Set();
  const byWord = new Map(naCrkoCategories.flatMap((c) => c.answers.map((a) => [c.id + a.word, a])));
  for (let game = 0; game < 25; game += 1) {
    const state = newGame();
    starts.add(state.run.currentLetter);
    while (state.run.completedLettersCount < levels.length) {
      const n = state.run.completedLettersCount;
      levels[n].push(wordLevel(byWord.get(state.round.categoryId + state.round.answer)));
      solve(state);
      advanceState(state);
      if (state.round.status !== "letter-complete") continue;
      advanceState(state);
      solve(state); // the thief
      advanceState(state);
    }
  }
  const average = levels.map((list) => list.reduce((a, b) => a + b, 0) / list.length);
  for (let n = 1; n < 8; n += 1) assert.ok(average[n] > average[n - 1], `letter ${n + 1}: ${average[n]} after ${average[n - 1]}`);
  for (let n = 8; n < levels.length; n += 1) assert.ok(average[n] > 2.3, `letter ${n + 1}: ${average[n]}`);
  for (const level of levels.slice(8, 20).flat()) assert.ok(level >= 1, "no easy words later in the game");
  assert.ok(starts.size >= 5, "games start with different letters");
});
