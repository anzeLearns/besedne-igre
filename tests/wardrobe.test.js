import assert from "node:assert/strict";
import { existsSync } from "node:fs";
import { test } from "node:test";
import {
  ITEMS, RARITIES, STARTERS, collect, currentStreak, dealWheel, finishBoss, finishDay, finishLetter, isCarnival, medalFor, openChest, outfitOf, progressOf, readWardrobe,
  shuffleOutfit, slotsOf, wear
} from "../src/game/wardrobe.js";
import { dayNumber } from "../src/game/challenge.js";

const keys = (list) => list.map(({ key }) => key);
const day = (year, month, date) => dayNumber(new Date(year, month - 1, date));

test("forty-six items with different keys and a picture atlas", () => {
  assert.equal(new Set(keys(ITEMS)).size, 46);
  for (const file of ["items", "worn"]) assert.ok(existsSync(`assets/icons/${file}.webp`), file);
});

test("a streak grows daily and forgives one missed day a week", () => {
  const w = readWardrobe();
  assert.deepEqual(keys(finishDay(w, 100, 3)), ["scarf_pikasta"]);
  assert.deepEqual(finishDay(w, 100, 12), []); // the same day counts once
  finishDay(w, 101, 3);
  assert.deepEqual(keys(finishDay(w, 103, 3)), ["hat_slamnik", "hair_rep"]);
  assert.equal(w.streak, 3);
  assert.equal(currentStreak(w, 104), 3);
  assert.equal(currentStreak(w, 105), 0); // the free day of this week is spent
  finishDay(w, 105, 3);
  assert.equal(w.streak, 1);
  for (let d = 106; d <= 109; d += 1) finishDay(w, d, 3);
  finishDay(w, 111, 3);
  assert.equal(w.streak, 6);
  assert.equal(w.bestStreak, 6);
  finishDay(w, 120, 3);
  assert.equal(w.streak, 1);
  finishDay(w, 90, 3); // a clock turned back
  assert.equal(w.lastDay, 120);
});

test("medals and a perfect day", () => {
  assert.deepEqual([5, 6, 9, 11, 12].map(medalFor), ["", "bronze", "silver", "gold", "gold"]);
  const w = readWardrobe();
  assert.ok(keys(finishDay(w, 100, 12)).includes("hat_krona"));
  for (let i = 1; i < 10; i += 1) finishDay(w, 100 + i * 5, 11);
  assert.ok(w.owned.includes("moustache_strela") && w.owned.includes("scarf_zlata"));
});

test("carnival ends on Ash Wednesday", () => {
  assert.ok(isCarnival(day(2026, 2, 18)) && isCarnival(day(2026, 2, 5)));
  assert.ok(!isCarnival(day(2026, 2, 19)) && !isCarnival(day(2026, 2, 4)) && !isCarnival(day(2026, 7, 1)));
  assert.ok(isCarnival(day(2027, 2, 10)) && !isCarnival(day(2027, 2, 11)));
});

test("a thief takes the hat until one of them is beaten", () => {
  const w = readWardrobe();
  assert.deepEqual(finishBoss(w, "groga", false, false), { items: [], chests: [] });
  assert.equal(outfitOf(w).hat, "novice");
  assert.deepEqual(keys(finishBoss(w, "groga", true, true).items), ["moustache_zavihani"]);
  assert.equal(outfitOf(w).hat, undefined);
  for (let i = 0; i < 4; i += 1) finishBoss(w, "groga", true, false);
  assert.ok(w.owned.includes("hat_brk") && !w.owned.includes("moustache_crni"));
  assert.deepEqual(keys(finishLetter(w, 5)), ["scarf_metulj"]);
});

test("every thief guards one kind of clothes, and all three together the weapons", () => {
  const w = readWardrobe();
  assert.deepEqual(finishBoss(w, "groga", true, false).chests, ["moustache"]);
  assert.deepEqual(finishBoss(w, "groga", true, false).chests, ["moustache"]);
  assert.deepEqual(finishBoss(w, "nace", true, false).chests, ["hat"]);
  finishBoss(w, "zala", false, false);
  assert.deepEqual(w.beaten, ["groga", "nace"]);
  assert.deepEqual(finishBoss(w, "zala", true, false).chests, ["scarf", "weapon"]);
  assert.deepEqual([w.beaten, w.bossWins, w.grogaWins, w.naceWins, w.zalaWins], [[], 4, 2, 1, 1]);
});

test("wins from the time of a single boss still count", () => {
  assert.equal(readWardrobe({ bossWins: 7 }).grogaWins, 7);
  assert.equal(readWardrobe({ bossWins: 7, grogaWins: 2 }).grogaWins, 2);
});

test("a chest keeps to its kind and its odds and never repeats an item", () => {
  for (const slot of ["hat", "moustache", "scarf", "weapon"]) {
    const inside = (entry) => entry.slot === slot || (slot === "moustache" && entry.slot === "hair");
    const share = { common: 0, rare: 0, legendary: 0 };
    for (let i = 0; i < 4000; i += 1) share[openChest(readWardrobe(), slot).rarity] += 1 / 4000;
    for (const [id, { odds }] of Object.entries(RARITIES)) assert.ok(Math.abs(share[id] - odds) < 0.035, `${slot} ${id} ${share[id]}`);

    const w = readWardrobe();
    const all = ITEMS.filter(inside);
    const found = [];
    for (let i = 0; i < 2000; i += 1) {
      const { item, rarity } = openChest(w, slot);
      if (!item) continue;
      assert.equal(item.rarity, rarity);
      found.push(item.key);
    }
    assert.deepEqual(found.toSorted(), keys(all).toSorted());
    const extra = openChest(w, slot);
    assert.ok(extra.points > 0 && !extra.item);
    for (const prize of [extra, { rarity: all[0].rarity, item: all[0] }]) {
      const { cards, win } = dealWheel(prize, slot);
      assert.equal(cards.length, 10);
      assert.equal(cards[win], prize);
      assert.ok(cards.every(({ item, points }) => (item ? inside(item) : points > 0)));
      assert.deepEqual(["common", "rare", "legendary"].map((id) => cards.filter(({ rarity }) => rarity === id).length), [7, 2, 1]);
    }
  }
  assert.ok(Math.abs(Object.values(RARITIES).reduce((sum, { odds }) => sum + odds, 0) - 1) < 1e-9);
});

test("only owned things can be worn, and broken storage does no harm", () => {
  const w = readWardrobe();
  wear(w, "hat", "krona");
  assert.deepEqual(outfitOf(w), { who: "kavboj" });
  w.owned.push("hat_krona");
  wear(w, "hat", "krona");
  assert.equal(outfitOf(w).hat, "krona");
  shuffleOutfit(w);
  assert.equal(outfitOf(w).hat, undefined);
  assert.equal(progressOf(w, ITEMS[0]), 0);
  assert.deepEqual(collect(w), []);
  for (const bad of [null, 3, "x", { owned: "a", outfit: 4 }, { owned: ["nope"], bossWins: -1, outfit: { hat: "krona" } }]) assert.deepEqual(readWardrobe(bad), readWardrobe());
});

test("he and she keep their own clothes and share everything but moustaches and hair", () => {
  for (const who of ["kavboj", "kavbojka"]) assert.deepEqual(slotsOf(who).map(([slot]) => slot), Object.keys(STARTERS[who]));
  const w = readWardrobe();
  w.owned.push("hat_krona", "hair_kiti", "moustache_crni");
  wear(w, "hat", "krona");
  wear(w, "hair", "kiti"); // brings her along
  assert.deepEqual(outfitOf(w), { who: "kavbojka", hair: "kiti" });
  wear(w, "hat", "krona");
  assert.deepEqual(readWardrobe(JSON.parse(JSON.stringify(w))), w);
  w.hatGone = true;
  assert.deepEqual(outfitOf(w), { who: "kavbojka", hat: "novice", hair: "kiti" });
  wear(w, "moustache", "crni");
  assert.deepEqual(outfitOf(w), { who: "kavboj", hat: "novice", moustache: "crni" });
  assert.equal(readWardrobe({ who: "x" }).who, "kavboj");
});
