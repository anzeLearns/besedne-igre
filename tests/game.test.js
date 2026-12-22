import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { test } from "node:test";
import { naCrkoCategories } from "../src/data/na-crko-data.js";
import { advanceState, guessLetter, prepareGame, useHint } from "../src/game/na-crko-engine.js";
import { ALPHABET, MAX_LIVES, STAGE_CONFIGS, createGameState } from "../src/game/na-crko-state.js";
import { createDefaultProfile } from "../src/game/na-crko-storage.js";
import { WORLDS, pickItems } from "../src/scene/worlds.js";

globalThis.localStorage ??= { getItem: () => null, setItem() {}, removeItem() {} };

function newGame() {
  const state = createGameState(createDefaultProfile());
  prepareGame(state, ALPHABET);
  return state;
}
const solve = (state) => [...new Set(state.round.answer.replaceAll(" ", ""))].forEach((letter) => guessLetter(state, letter));
const fail = (state) => ALPHABET.filter((letter) => !state.round.answer.includes(letter)).forEach((letter) => guessLetter(state, letter));

test("every category has a world, both backgrounds, items and a badge", () => {
  assert.deepEqual([...naCrkoCategories.map((c) => c.id), "izziv"].sort(), Object.keys(WORLDS).sort());
  for (const { id } of naCrkoCategories) {
    for (const file of [`worlds/${id}-L.webp`, `worlds/${id}-P.webp`, `models/items-${id}.glb`, `models/items-${id}-lite.glb`, `icons/cat-${id}.webp`]) {
      assert.ok(existsSync(`assets/${file}`), file);
    }
  }
});

test("a floating item never gives the answer away", () => {
  for (const { id, answers } of naCrkoCategories) {
    const words = new Set(answers.map((a) => a.word));
    for (const [item, giveaways] of Object.entries(WORLDS[id].items)) {
      for (const word of giveaways) {
        assert.ok(words.has(word), `${id}/${item}: ${word} is not one of the answers`);
        for (let i = 0; i < 20; i += 1) assert.ok(!pickItems(id, word, 6).includes(item));
      }
    }
    for (const word of words) assert.ok(pickItems(id, word, 6).length >= 6, `${id}: ${word}`);
  }
});

test("there is a still picture for every step", () => {
  for (const { maxMistakes } of STAGE_CONFIGS) {
    for (let wrong = 1; wrong <= maxMistakes; wrong += 1) assert.ok(existsSync(`assets/still/${maxMistakes}-${wrong}.webp`));
  }
});

test("a perfect player moves through the letters as before", () => {
  const state = newGame();
  for (const config of [STAGE_CONFIGS[0], STAGE_CONFIGS[1], STAGE_CONFIGS[2], STAGE_CONFIGS[3], STAGE_CONFIGS[3]]) {
    assert.equal(state.round.maxWrongGuesses, config.maxMistakes);
    assert.equal(state.run.selectedCategoryIds.length, config.categoriesPerLetter);
    for (let i = 0; i < config.categoriesPerLetter; i += 1) {
      assert.ok(state.round.answer.startsWith(state.run.currentLetter));
      solve(state);
      assert.equal(state.round.status, "word-solved");
      advanceState(state);
    }
    assert.equal(state.round.status, "letter-complete");
    advanceState(state);
  }
  assert.equal(state.run.completedLettersCount, 5);
});

test("failed words cost lives until the game is over", () => {
  const state = newGame();
  useHint(state);
  assert.equal(state.run.lives, MAX_LIVES);
  for (let steps = 0; state.round.status !== "game-over" && steps < 200; steps += 1) {
    if (state.round.status === "playing") {
      const { lives } = state.run;
      fail(state);
      assert.equal(state.run.lives, lives - 1);
    } else {
      advanceState(state);
    }
  }
  assert.equal(state.round.status, "game-over");
});
