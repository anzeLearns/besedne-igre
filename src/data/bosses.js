// The three thieves. One of them, never the same twice in a row, waits after
// every finished letter. Each guards a chest with one kind of clothes and has a
// trick: Groga steals a letter, Nace hides the category, Zala freezes the vowels.
export const BOSSES = {
  groga: {
    name: "Lopov Groga", of: "lopova Groge", slot: "moustache", wins: "grogaWins", world: "obracun",
    trick: "thief", shout: "Hop, moja je!"
  },
  nace: {
    name: "Poglavar Nace", of: "poglavarja Naceta", slot: "hat", wins: "naceWins", world: "postaja",
    trick: "dust", shout: "Fuj, para!"
  },
  zala: {
    name: "Roparica Zala", of: "roparice Zale", slot: "scarf", wins: "zalaWins", world: "prelaz",
    trick: "padlock", shout: "Zamrznjeno!"
  }
};

export function pickBoss(last, random = Math.random) {
  const ids = Object.keys(BOSSES).filter((id) => id !== last);
  return ids[Math.floor(random() * ids.length)];
}
