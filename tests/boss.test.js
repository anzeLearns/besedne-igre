import assert from "node:assert/strict";
import { test } from "node:test";
import { BOSS_POINTS, bossMistakes, isLocked, startBoss, strands } from "../src/game/boss.js";
import { advanceState, guessLetter, prepareGame } from "../src/game/na-crko-engine.js";
import { BOSSES } from "../src/data/bosses.js";
import { ALPHABET, createGameState } from "../src/game/na-crko-state.js";
import { createDefaultProfile } from "../src/game/na-crko-storage.js";
import { lettersOf, wordLevel } from "../src/game/word-level.js";
import { naCrkoCategories } from "../src/data/na-crko-data.js";

globalThis.localStorage ??= { getItem: () => null, setItem() {}, removeItem() {} };

const solve = (state) => {
  for (let i = 0; i < 3 && state.round.status === "playing"; i += 1) [...lettersOf(state.round.answer)].reverse().forEach((letter) => guessLetter(state, letter));
};
const wrong = (state) => ALPHABET.find((letter) => !state.round.answer.includes(letter) && !state.round.wrongLetters.has(letter) && !isLocked(state, letter));

function reachBoss(letters = 1, id) {
  const state = createGameState(createDefaultProfile());
  prepareGame(state, ALPHABET);
  while (state.run.completedLettersCount < letters || state.round.status !== "playing") {
    if (id) state.run.nextBoss = id;
    if (state.round.status === "playing") solve(state);
    else advanceState(state);
  }
  return state;
}

test("a thief comes after every letter with a word on the same letter", () => {
  for (let letters = 1; letters <= 6; letters += 1) {
    const state = reachBoss(letters);
    assert.ok(state.round.boss);
    assert.equal(state.round.answer[0], state.run.currentLetter);
    assert.equal(state.round.maxWrongGuesses, [5, 5, 6, 6, 7, 7][letters - 1]);
    assert.ok(!state.run.usedAnswers.has(state.round.answer));
    assert.equal(strands(state).cut, 0);
    assert.ok(strands(state).total >= 4, state.round.answer);
  }
});

test("the thieves take turns at random, never the same twice in a row", () => {
  const state = reachBoss();
  const seen = [];
  while (seen.length < 60) {
    if (state.round.boss) seen.push(state.round.boss.id);
    const { nextBoss } = state.run;
    solve(state);
    advanceState(state);
    while (!state.round.boss) {
      if (state.round.status === "playing") solve(state);
      else advanceState(state);
    }
    assert.equal(state.round.boss.id, nextBoss);
  }
  assert.deepEqual([...new Set(seen)].sort(), Object.keys(BOSSES).sort());
  seen.forEach((id, i) => assert.notEqual(id, seen[i - 1]));
});

test("his words suit the letter just finished", () => {
  const entries = naCrkoCategories.flatMap((category) => category.answers);
  const level = (letters) => {
    let sum = 0;
    for (let i = 0; i < 25; i += 1) {
      const { answer } = reachBoss(letters).round;
      sum += wordLevel(entries.find(({ word }) => word === answer));
    }
    return sum / 25;
  };
  assert.ok(level(1) < 2 && level(1) < level(6));
});

test("a win pays, cuts the whole rope and goes on to the next letter", () => {
  const state = reachBoss();
  const { runPoints, lives, completedLettersCount } = state.run;
  solve(state);
  assert.equal(state.round.status, "boss-won");
  assert.equal(state.round.boss.flawless, true);
  assert.equal(state.run.runPoints, runPoints + BOSS_POINTS);
  const { cut, total } = strands(state);
  assert.equal(cut, total);
  advanceState(state);
  assert.equal(state.round.boss, null);
  assert.equal(state.round.status, "playing");
  assert.deepEqual([state.run.lives, state.run.completedLettersCount], [lives, completedLettersCount]);
});

test("a defeat costs no life", () => {
  const state = reachBoss();
  const { lives } = state.run;
  for (let i = 0; i < bossMistakes(1); i += 1) guessLetter(state, wrong(state));
  assert.equal(state.round.status, "boss-lost");
  assert.equal(state.run.lives, lives);
  advanceState(state);
  assert.equal(state.round.status, "playing");
  assert.equal(state.round.boss, null);
});

test("every thief has a trick, played after a mistake, and it can be undone", () => {
  for (const id of Object.keys(BOSSES)) {
    for (let i = 0; i < 40; i += 1) {
      const state = reachBoss(1, id);
      const { boss } = state.round;
      assert.deepEqual([boss.id, boss.trick, boss.tricks], [id, BOSSES[id].trick, 1]);
      const letters = [...lettersOf(state.round.answer)].slice(1);
      const consonant = letters.find((letter) => !"AEIOU".includes(letter));
      guessLetter(state, consonant || letters[0]);
      const before = state.round.revealedLetters.size;
      guessLetter(state, wrong(state));
      if (!boss.active) continue;
      assert.equal(boss.tricks, 0);
      assert.equal(state.effects.trick, boss.trick);
      if (boss.trick === "thief") {
        assert.equal(state.round.revealedLetters.size, before - 1);
        assert.ok(state.round.answer.includes(boss.stolen));
        guessLetter(state, boss.stolen);
        assert.equal(boss.active, false);
      } else if (boss.trick === "padlock") {
        const mistakes = state.round.wrongGuessCount;
        const vowel = letters.find((letter) => isLocked(state, letter));
        guessLetter(state, vowel);
        assert.equal(state.effects.lockedLetter, vowel);
        assert.equal(state.round.wrongGuessCount, mistakes);
      }
      solve(state);
      assert.equal(state.round.status, "boss-won");
      assert.equal(boss.active, false);
      assert.equal(boss.flawless, false);
    }
  }
});

test("from the third finished letter the trick can come twice", () => {
  assert.deepEqual([1, 2, 3, 6].map((letters) => reachBoss(letters).round.boss.tricks), [1, 1, 2, 2]);
  const state = reachBoss(3, "groga");
  const { boss } = state.round;
  guessLetter(state, [...lettersOf(state.round.answer)][1]);
  for (const left of [1, 0]) {
    guessLetter(state, wrong(state));
    assert.deepEqual([boss.active, boss.tricks], [true, left]);
    guessLetter(state, wrong(state)); // not while the first one is still on
    assert.equal(boss.tricks, left);
    guessLetter(state, boss.stolen);
    assert.equal(boss.active, false);
  }
  guessLetter(state, wrong(state));
  assert.equal(boss.active, false);
});

test("a fight always has a word, even when all of them were used", () => {
  const state = reachBoss();
  naCrkoCategories.forEach((category) => category.answers.forEach(({ word }) => state.run.usedAnswers.add(word)));
  for (const letter of new Set(naCrkoCategories.flatMap((c) => c.answers.map(({ word }) => word[0])))) {
    state.run.currentLetter = letter;
    startBoss(state);
    assert.equal(state.round.answer[0], letter);
  }
});
