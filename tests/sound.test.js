import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { test } from "node:test";
import { SOUNDS } from "../src/data/sounds.js";
import { SAMPLE, SETS } from "../src/ui/sound.js";

const CUES = ["button", "correct", "wrong", "blocked", "solved", "failed", "complete", "over", "panel", "close", "wear", "whoosh", "earned", "boss", "steal", "back", "beaten", "lost", "knock", "open", "tick", "prize", "rare"];

test("every set has every sound of the game", () => {
  const main = readFileSync("src/main.js", "utf8");
  for (const name of [SAMPLE, ...CUES]) assert.ok(main.includes(`"${name}"`), name);
  for (const [id] of SETS) {
    assert.ok(existsSync(`assets/sound/${id}.mp3`), id);
    assert.deepEqual(Object.keys(SOUNDS[id]).sort(), [...CUES].sort(), id);
  }
});

test("the sounds of a set do not run into each other", () => {
  for (const [id] of SETS) {
    const takes = Object.values(SOUNDS[id]).flat().sort((a, b) => a[0] - b[0]);
    for (let i = 1; i < takes.length; i += 1) assert.ok(takes[i][0] >= takes[i - 1][0] + takes[i - 1][1] + 0.05, `${id} ${takes[i]}`);
  }
});

test("the origin of the sounds is told", () => assert.ok(existsSync("assets/sound/licences.txt")));
