import { WORDS_PER_DAY, dayNumber } from "./challenge.js";

// Omara: hats, moustaches and scarves for the cowboy. They change nothing but
// his looks. Items are earned with the rules below or found in the chest that
// Črni Brk leaves behind, and everything stays on this device.
const STORAGE_KEY = "vislice-omara-v1";

export const SLOTS = [["hat", "Klobuki"], ["moustache", "Brki"], ["scarf", "Rute"]];
export const RARITIES = {
  common: { label: "Navadno", color: "#2f9c63", ray: "#2fe08a", odds: 0.6, points: 100 },
  rare: { label: "Redko", color: "#3478d4", ray: "#2f8dff", odds: 0.3, points: 200 },
  legendary: { label: "Legendarno", color: "#d98200", ray: "#ffb000", odds: 0.1, points: 500 }
};
const MEDALS = [["gold", 11], ["silver", 8], ["bronze", 5]]; // solved words of a daily challenge

const item = (slot, id, name, rarity, how, counter, need, unit) => ({ key: `${slot}_${id}`, slot, id, name, rarity, how, counter, need, unit });
export const ITEMS = [
  item("hat", "slamnik", "Slamnik", "common", "Niz treh dnevnih izzivov", "bestStreak", 3, "dni"),
  item("hat", "cebelar", "Čebelarski klobuk", "rare", "Niz sedmih dnevnih izzivov", "bestStreak", 7, "dni"),
  item("hat", "polhovka", "Polhovka", "legendary", "Niz tridesetih dnevnih izzivov", "bestStreak", 30, "dni"),
  item("hat", "brk", "Klobuk Črnega Brka", "rare", "Petkrat premagaj Črnega Brka", "bossWins", 5, "zmag"),
  item("hat", "krona", "Krona besed", "legendary", "Reši vseh 12 besed dnevnega izziva", "bestDay", WORDS_PER_DAY, "besed"),
  item("hat", "kurent", "Kurentova kapa", "legendary", "Trije dnevni izzivi v pustnem času", "carnivalDays", 3, "dni"),
  item("moustache", "zavihani", "Zavihani brki", "rare", "Premagaj Črnega Brka brez napake", "bossFlawless", 1, "zmag"),
  item("moustache", "mroz", "Mrož", "common", "Pet srebrnih medalj v dnevnem izzivu", "silver", 5, "medalj"),
  item("moustache", "crni", "Črni brki", "legendary", "Petnajstkrat premagaj Črnega Brka", "bossWins", 15, "zmag"),
  item("moustache", "strela", "Strela", "legendary", "Pet zlatih medalj v dnevnem izzivu", "gold", 5, "medalj"),
  item("scarf", "pikasta", "Pikasta ruta", "common", "Končaj prvi dnevni izziv", "days", 1, "dni"),
  item("scarf", "lipa", "Lipov list", "rare", "Skupaj 14 dnevnih izzivov", "days", 14, "dni"),
  item("scarf", "metulj", "Metuljček", "common", "Zaključi 5 črk v eni igri", "bestLetters", 5, "črk"),
  item("scarf", "zlata", "Zlata ruta", "legendary", "Deset zlatih medalj v dnevnem izzivu", "gold", 10, "medalj")
];
export const STARTERS = { hat: "Šerifov klobuk", moustache: "Klasični brki", scarf: "Rdeča ruta" };
const byKey = new Map(ITEMS.map((entry) => [entry.key, entry]));
export const getItem = (key) => byKey.get(key);

// ---------------------------------------------------------------- storage
const EMPTY = {
  owned: [], fresh: [], outfit: {}, hatGone: false,
  bossWins: 0, bossFlawless: 0, bestLetters: 0,
  days: 0, lastDay: 0, streak: 0, bestStreak: 0, restDay: 0, bestDay: 0, carnivalDays: 0, bronze: 0, silver: 0, gold: 0
};
const whole = (value) => (Number.isFinite(value) && value > 0 ? Math.floor(value) : 0);

// Whatever was stored, only known items and plain numbers come back.
export function readWardrobe(stored) {
  const source = stored && typeof stored === "object" ? stored : {};
  const w = structuredClone(EMPTY);
  for (const key of Object.keys(EMPTY)) if (typeof EMPTY[key] === "number") w[key] = whole(source[key]);
  for (const key of ["owned", "fresh"]) w[key] = [...new Set(Array.isArray(source[key]) ? source[key] : [])].filter((k) => byKey.has(k));
  w.fresh = w.fresh.filter((key) => w.owned.includes(key));
  w.hatGone = source.hatGone === true;
  for (const [slot] of SLOTS) if (w.owned.includes(`${slot}_${source.outfit?.[slot]}`)) w.outfit[slot] = source.outfit[slot];
  return w;
}

export function loadWardrobe() {
  try {
    return readWardrobe(JSON.parse(localStorage.getItem(STORAGE_KEY)));
  } catch (error) {
    return readWardrobe();
  }
}

export function saveWardrobe(w) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(w));
  } catch (error) {
    // Without storage the wardrobe lasts until the page is closed.
  }
}

// ---------------------------------------------------------------- earning
function own(w, key) {
  if (w.owned.includes(key)) return;
  w.owned.push(key);
  w.fresh.push(key);
}

export const progressOf = (w, entry) => Math.min(entry.need, w[entry.counter]);

// Everything whose rule is now fulfilled; returns the new items.
export function collect(w) {
  const earned = ITEMS.filter((entry) => !w.owned.includes(entry.key) && w[entry.counter] >= entry.need);
  earned.forEach(({ key }) => own(w, key));
  return earned;
}

// Pustni čas: the two weeks up to and including Ash Wednesday, 46 days before Easter.
export function isCarnival(day) {
  const year = new Date(day * 86400000).getUTCFullYear();
  const a = year % 19;
  const b = Math.floor(year / 100);
  const c = year % 100;
  const h = (19 * a + b - Math.floor(b / 4) - Math.floor((b - Math.floor((b + 8) / 25) + 1) / 3) + 15) % 30;
  const l = (32 + 2 * (b % 4) + 2 * Math.floor(c / 4) - h - (c % 4)) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const n = h + l - 7 * m + 114;
  const easter = Date.UTC(year, Math.floor(n / 31) - 1, (n % 31) + 1) / 86400000;
  return day <= easter - 46 && day > easter - 60;
}

export function medalFor(solved) {
  return MEDALS.find(([, words]) => solved >= words)?.[0] || "";
}

// One missed day a week does not break the streak.
export function finishDay(w, day, solved) {
  if (day <= w.lastDay) return [];
  const gap = day - w.lastDay;
  if (gap === 1) w.streak += 1;
  else if (w.lastDay && gap === 2 && day - 1 - w.restDay >= 7) {
    w.streak += 1;
    w.restDay = day - 1;
  } else w.streak = 1;
  w.bestStreak = Math.max(w.bestStreak, w.streak);
  w.lastDay = day;
  w.days += 1;
  w.bestDay = Math.max(w.bestDay, solved);
  if (isCarnival(day)) w.carnivalDays += 1;
  const medal = medalFor(solved);
  if (medal) w[medal] += 1;
  return collect(w);
}

export function currentStreak(w, today = dayNumber()) {
  const gap = today - w.lastDay;
  return gap <= 1 || (gap === 2 && today - 1 - w.restDay >= 7) ? w.streak : 0;
}

export function finishBoss(w, won, flawless) {
  w.hatGone = !won;
  if (won) {
    w.bossWins += 1;
    if (flawless) w.bossFlawless += 1;
  }
  return collect(w);
}

export function finishLetter(w, letters) {
  w.bestLetters = Math.max(w.bestLetters, letters);
  return collect(w);
}

// ---------------------------------------------------------------- the chest
// First the rarity is drawn, then a missing item of it. Nothing comes twice:
// when a rarity is complete, its prize is points.
export function openChest(w, random = Math.random) {
  let roll = random();
  const rarity = Object.keys(RARITIES).find((id) => (roll -= RARITIES[id].odds) < 0) || "common";
  const missing = ITEMS.filter((entry) => entry.rarity === rarity && !w.owned.includes(entry.key));
  if (!missing.length) return { rarity, points: RARITIES[rarity].points };
  const prize = missing[Math.floor(random() * missing.length)];
  own(w, prize.key);
  return { rarity, item: prize };
}

// ---------------------------------------------------------------- wearing
export function wear(w, slot, id) {
  if (id && !w.owned.includes(`${slot}_${id}`)) return;
  if (id) w.outfit[slot] = id;
  else delete w.outfit[slot];
}

export function shuffleOutfit(w, random = Math.random) {
  for (const [slot] of SLOTS) {
    const ids = [undefined, ...ITEMS.filter((entry) => entry.slot === slot && w.owned.includes(entry.key)).map(({ id }) => id)];
    const others = ids.filter((id) => id !== w.outfit[slot]);
    if (others.length) wear(w, slot, others[Math.floor(random() * others.length)]);
  }
}

// What he really has on: a newspaper hat for as long as Črni Brk keeps his own.
export const outfitOf = (w) => (w.hatGone ? { ...w.outfit, hat: "novice" } : { ...w.outfit });

// Ten cards for the wheel, with the prize somewhere among them.
export function dealWheel(prize, random = Math.random) {
  const shuffled = (list) => list.map((value) => [random(), value]).sort((a, b) => a[0] - b[0]).map(([, value]) => value);
  const others = (rarity, count) => shuffled(ITEMS.filter((entry) => entry.rarity === rarity && entry !== prize.item)).slice(0, count).map((entry) => ({ rarity, item: entry }));
  const rest = [...others("common", 3), ...others("rare", 3), ...others("legendary", 3)];
  const cards = shuffled([prize, ...rest]);
  return { cards, win: cards.indexOf(prize) };
}
