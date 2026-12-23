import { BOSSES } from "../data/bosses.js";
import { WORDS_PER_DAY, dayNumber } from "./challenge.js";

// Omara: hats, moustaches, hair, scarves and toy weapons for the cowboy and the
// cowgirl. They change nothing but the looks. Items are earned with the rules below or found in the
// chests of the thieves, and everything stays on this device.
const STORAGE_KEY = "vislice-omara-v1";

// Both can wear everything except his moustaches and her hair.
const SLOTS_OF = {
  kavboj: [["hat", "Klobuki"], ["moustache", "Brki"], ["scarf", "Rute"], ["weapon", "Orožje"]],
  kavbojka: [["hat", "Klobuki"], ["hair", "Frizure"], ["scarf", "Rute"], ["weapon", "Orožje"]]
};
export const WHO = { kavboj: "Kavboj", kavbojka: "Kavbojka" };
export const slotsOf = (who) => SLOTS_OF[who];
export const ownerOf = (slot) => ({ moustache: "kavboj", hair: "kavbojka" })[slot];
export const RARITIES = {
  common: { label: "Navadno", color: "#2f9c63", ray: "#2fe08a", odds: 0.7, points: 100 },
  rare: { label: "Redko", color: "#3478d4", ray: "#2f8dff", odds: 0.25, points: 200 },
  legendary: { label: "Legendarno", color: "#d98200", ray: "#ffb000", odds: 0.05, points: 500 }
};
const MEDALS = [["gold", 11], ["silver", 9], ["bronze", 6]]; // solved words of a daily challenge

const item = (slot, id, name, rarity, how, counter, need, unit) => ({ key: `${slot}_${id}`, slot, id, name, rarity, how, counter, need, unit });
export const FIRST = [
  item("hat", "slamnik", "Slamnik", "common", "Niz treh dnevnih izzivov", "bestStreak", 3, "dni"),
  item("hat", "cebelar", "Čebelarski klobuk", "rare", "Niz sedmih dnevnih izzivov", "bestStreak", 7, "dni"),
  item("hat", "polhovka", "Polhovka", "legendary", "Niz tridesetih dnevnih izzivov", "bestStreak", 30, "dni"),
  item("hat", "strojevodja", "Kapa strojevodje", "common", "Dvakrat premagaj poglavarja Naceta", "naceWins", 2, "zmag"),
  item("hat", "planinski", "Planinski klobuk", "rare", "Osemkrat premagaj poglavarja Naceta", "naceWins", 8, "zmag"),
  item("hat", "cilinder", "Nacetov cilinder", "legendary", "Petnajstkrat premagaj poglavarja Naceta", "naceWins", 15, "zmag"),
  item("hat", "brk", "Grogov klobuk", "rare", "Petkrat premagaj lopova Grogo", "grogaWins", 5, "zmag"),
  item("hat", "krona", "Krona besed", "legendary", "Reši vseh 12 besed dnevnega izziva", "bestDay", WORDS_PER_DAY, "besed"),
  item("hat", "kurent", "Kurentova kapa", "legendary", "Trije dnevni izzivi v pustnem času", "carnivalDays", 3, "dni"),
  item("moustache", "zavihani", "Zavihani brki", "rare", "Zmagaj v obračunu brez napake", "bossFlawless", 1, "zmag"),
  item("moustache", "mroz", "Mrož", "common", "Pet srebrnih medalj v dnevnem izzivu", "silver", 5, "medalj"),
  item("moustache", "crni", "Črni brki", "legendary", "Petnajstkrat premagaj lopova Grogo", "grogaWins", 15, "zmag"),
  item("moustache", "strela", "Strela", "legendary", "Pet zlatih medalj v dnevnem izzivu", "gold", 5, "medalj"),
  item("moustache", "svincnik", "Svinčnik", "common", "Dvakrat premagaj lopova Grogo", "grogaWins", 2, "zmag"),
  item("moustache", "podkev", "Podkev", "rare", "Osemkrat premagaj lopova Grogo", "grogaWins", 8, "zmag"),
  item("moustache", "modrec", "Sivi modrec", "rare", "Skupaj 21 dnevnih izzivov", "days", 21, "dni"),
  item("moustache", "ledeni", "Ledeni brki", "legendary", "Desetkrat zmagaj v obračunu brez napake", "bossFlawless", 10, "zmag"),
  item("scarf", "pikasta", "Pikasta ruta", "common", "Končaj prvi dnevni izziv", "days", 1, "dni"),
  item("scarf", "lipa", "Lipov list", "rare", "Skupaj 14 dnevnih izzivov", "days", 14, "dni"),
  item("scarf", "metulj", "Metuljček", "common", "Zaključi 5 črk v eni igri", "bestLetters", 5, "črk"),
  item("scarf", "zlata", "Zlata ruta", "legendary", "Deset zlatih medalj v dnevnem izzivu", "gold", 10, "medalj"),
  item("scarf", "zimski", "Zimski šal", "common", "Dvakrat premagaj roparico Zalo", "zalaWins", 2, "zmag"),
  item("scarf", "karirasta", "Karirasta ruta", "common", "Pet bronastih medalj v dnevnem izzivu", "bronze", 5, "medalj"),
  item("scarf", "cipka", "Idrijska čipka", "rare", "Osemkrat premagaj roparico Zalo", "zalaWins", 8, "zmag"),
  item("scarf", "burja", "Zalin šal", "legendary", "Petnajstkrat premagaj roparico Zalo", "zalaWins", 15, "zmag"),
  item("weapon", "fraca", "Frača", "common", "Skupaj 12 zmag v obračunih", "bossWins", 12, "zmag"),
  item("weapon", "zlica", "Lesena žlica", "common", "Zaključi 8 črk v eni igri", "bestLetters", 8, "črk"),
  item("weapon", "banana", "Banana", "common", "Deset srebrnih medalj v dnevnem izzivu", "silver", 10, "medalj"),
  item("weapon", "laso", "Laso", "rare", "Skupaj 30 zmag v obračunih", "bossWins", 30, "zmag"),
  item("weapon", "noz", "Lovski nož", "rare", "Zaključi 12 črk v eni igri", "bestLetters", 12, "črk"),
  item("weapon", "revolver", "Šerifov revolver", "rare", "Petkrat zmagaj v obračunu brez napake", "bossFlawless", 5, "zmag"),
  item("weapon", "zlati", "Zlati revolver", "legendary", "Skupaj 60 zmag v obračunih", "bossWins", 60, "zmag"),
  item("weapon", "kij", "Kij besed", "legendary", "Petnajst zlatih medalj v dnevnem izzivu", "gold", 15, "medalj")
];
export const MORE = [
  item("hair", "kiti", "Dve kiti s pentljama", "common", "Trikrat premagaj lopova Grogo", "grogaWins", 3, "zmag"),
  item("hair", "rep", "Konjski rep", "common", "Skupaj 3 dnevni izzivi", "days", 3, "dni"),
  item("hair", "figa", "Figa s svinčnikom", "rare", "Zaključi 6 črk v eni igri", "bestLetters", 6, "črk"),
  item("hair", "kodri", "Divji kodri", "rare", "Skupaj 20 zmag v obračunih", "bossWins", 20, "zmag"),
  item("hair", "vida", "Kiti Lepe Vide", "legendary", "Dvanajstkrat premagaj lopova Grogo", "grogaWins", 12, "zmag"),
  item("hat", "vencek", "Nageljnov venček", "common", "Trikrat premagaj poglavarja Naceta", "naceWins", 3, "zmag"),
  item("hat", "koncnica", "Panjska končnica", "legendary", "Niz 21 dnevnih izzivov", "bestStreak", 21, "dni"),
  item("hat", "avba", "Zlata avba", "legendary", "Dvanajstkrat premagaj poglavarja Naceta", "naceWins", 12, "zmag"),
  item("scarf", "pikapolonica", "Ruta s pikapolonico", "common", "Trikrat premagaj roparico Zalo", "zalaWins", 3, "zmag"),
  item("scarf", "ovratnik", "Klekljani ovratnik", "rare", "Osem srebrnih medalj v dnevnem izzivu", "silver", 8, "medalj"),
  item("scarf", "lect", "Lectovo srce", "rare", "Skupaj 10 dnevnih izzivov", "days", 10, "dni"),
  item("weapon", "ponev", "Ponev", "common", "Skupaj 8 zmag v obračunih", "bossWins", 8, "zmag"),
  item("weapon", "marela", "Marela", "rare", "Zaključi 10 črk v eni igri", "bestLetters", 10, "črk")
];
export const ITEMS = [...FIRST, ...MORE];
export const STARTERS = {
  kavboj: { hat: "Šerifov klobuk", moustache: "Klasični brki", scarf: "Rdeča ruta", weapon: "Brez orožja" },
  kavbojka: { hat: "Klobuk z nageljnom", hair: "Debela kita", scarf: "Rumena ruta", weapon: "Brez orožja" }
};
const byKey = new Map(ITEMS.map((entry) => [entry.key, entry]));
export const getItem = (key) => byKey.get(key);

// ---------------------------------------------------------------- storage
const EMPTY = {
  owned: [], fresh: [], who: "kavboj", outfit: {}, hers: {}, hatGone: false,
  beaten: [], // since the last chest with weapons
  bossWins: 0, grogaWins: 0, naceWins: 0, zalaWins: 0, bossFlawless: 0, bestLetters: 0,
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
  w.beaten = Object.keys(BOSSES).filter((id) => Array.isArray(source.beaten) && source.beaten.includes(id));
  if (source.grogaWins === undefined) w.grogaWins = w.bossWins; // once he was the only one
  w.hatGone = source.hatGone === true;
  if (source.who === "kavbojka") w.who = "kavbojka";
  for (const [who, name] of [["kavboj", "outfit"], ["kavbojka", "hers"]]) {
    for (const [slot] of slotsOf(who)) if (w.owned.includes(`${slot}_${source[name]?.[slot]}`)) w[name][slot] = source[name][slot];
  }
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

// A chest with the clothes of the beaten thief, and one with weapons as soon as
// all three of them have been beaten.
export function finishBoss(w, id, won, flawless) {
  w.hatGone = !won;
  if (!won) return { items: [], chests: [] };
  w.bossWins += 1;
  w[BOSSES[id].wins] += 1;
  if (flawless) w.bossFlawless += 1;
  const chests = [BOSSES[id].slot];
  if (!w.beaten.includes(id)) w.beaten.push(id);
  if (w.beaten.length === Object.keys(BOSSES).length) {
    w.beaten = [];
    chests.push("weapon");
  }
  return { items: collect(w), chests };
}

export function finishLetter(w, letters) {
  w.bestLetters = Math.max(w.bestLetters, letters);
  return collect(w);
}

// ---------------------------------------------------------------- the chest
// The chest with moustaches holds hair as well, whoever is playing.
const inChest = (entry, slot) => (entry.slot === "hair" ? "moustache" : entry.slot) === slot;

// First the rarity is drawn, then a missing item of it. Nothing comes twice: when
// all common things are there, rare ones take their place and the other way round,
// and then come points. Legendary things only ever come with their own odds.
const drawRarity = (random) => {
  let roll = random();
  return Object.keys(RARITIES).find((id) => (roll -= RARITIES[id].odds) < 0) || "common";
};

export function openChest(w, slot, random = Math.random) {
  const drawn = drawRarity(random);
  const missingOf = (id) => ITEMS.filter((entry) => inChest(entry, slot) && entry.rarity === id && !w.owned.includes(entry.key));
  const rarity = [drawn, "common", "rare"].find((id) => missingOf(id).length);
  if (!rarity) return { rarity: drawn, points: RARITIES[drawn].points };
  const missing = missingOf(rarity);
  const prize = missing[Math.floor(random() * missing.length)];
  own(w, prize.key);
  return { rarity, item: prize };
}

// ---------------------------------------------------------------- wearing
export const clothesOf = (w) => (w.who === "kavbojka" ? w.hers : w.outfit);

// Things only one of them can wear bring that one along.
export function wear(w, slot, id) {
  if (id && !w.owned.includes(`${slot}_${id}`)) return;
  w.who = ownerOf(slot) || w.who;
  if (id) clothesOf(w)[slot] = id;
  else delete clothesOf(w)[slot];
}

export function shuffleOutfit(w, random = Math.random) {
  for (const [slot] of slotsOf(w.who)) {
    const ids = [undefined, ...ITEMS.filter((entry) => entry.slot === slot && w.owned.includes(entry.key)).map(({ id }) => id)];
    const others = ids.filter((id) => id !== clothesOf(w)[slot]);
    if (others.length) wear(w, slot, others[Math.floor(random() * others.length)]);
  }
}

// Who is playing and in what: a newspaper hat for as long as a thief keeps the real one.
export const outfitOf = (w) => ({ who: w.who, ...clothesOf(w), ...(w.hatGone && { hat: "novice" }) });

// Ten cards for the wheel: the prize, and others in proportion to the odds.
const CARDS = { common: 7, rare: 2, legendary: 1 };
export function dealWheel(prize, slot, random = Math.random) {
  const shuffled = (list) => list.map((value) => [random(), value]).sort((a, b) => a[0] - b[0]).map(([, value]) => value);
  const rest = Object.entries(CARDS).flatMap(([rarity, count]) => {
    const kinds = shuffled(ITEMS.filter((entry) => inChest(entry, slot) && entry.rarity === rarity && entry !== prize.item)).map((item) => ({ rarity, item }));
    kinds.push({ rarity, points: RARITIES[rarity].points });
    return Array.from({ length: count - (prize.rarity === rarity ? 1 : 0) }, (_, i) => ({ ...kinds[i % kinds.length] }));
  });
  const cards = shuffled([prize, ...rest]);
  return { cards, win: cards.indexOf(prize) };
}
