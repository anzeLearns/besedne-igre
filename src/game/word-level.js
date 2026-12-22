import { naCrkoCategories } from "../data/na-crko-data.js";

// How hard a word is, from 0 to 3. The whole number is how well known the word
// is (easy, medium, hard); the rest is how hard its letters are to guess.
const TIERS = ["easy", "medium", "hard"];

export const lettersOf = (word) => new Set(word.replaceAll(" ", ""));

const answers = naCrkoCategories.flatMap((category) => category.answers);
const share = new Map(); // how many words contain a letter
for (const { word } of answers) {
  for (const letter of lettersOf(word)) share.set(letter, (share.get(letter) || 0) + 1 / answers.length);
}

// Rare letters, and few different ones to stumble upon.
export function hardness(word) {
  const hidden = [...lettersOf(word)].filter((letter) => letter !== word[0]);
  if (!hidden.length) return 0;
  const rarity = hidden.reduce((sum, letter) => sum - Math.log2(share.get(letter)), 0) / hidden.length;
  return rarity + 5 / hidden.length;
}

const levels = new Map();
TIERS.forEach((difficulty, tier) => {
  const sorted = answers
    .filter((entry) => entry.difficulty === difficulty)
    .sort((a, b) => hardness(a.word) - hardness(b.word) || (a.word < b.word ? -1 : 1));
  sorted.forEach((entry, i) => levels.set(entry, tier + i / sorted.length));
});

export const wordLevel = (entry) => levels.get(entry);
