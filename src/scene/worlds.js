// One world per category: camera window of the pre-rendered plates, light that
// matches them, ambient particles and the things that can stand in the picture
// (their places are in tools/blender/spots.py).

export const CAMERA = { distance: 17, height: 2.1 };

// Visible rectangle of each plate on the plane that goes through the stage.
export const PLATES = {
  L: { x0: -3.52, x1: 8.21, y0: -1.32, y1: 5.28 },
  P: { x0: -2.8125, x1: 2.8125, y0: -4.5, y1: 5.5 }
};

// At most so many things of a world are there at a time. At least one is always away,
// so that a missing one says nothing about the answer.
export const SHOWN = 5;

// Each item lists the words that it would give away; the item is then skipped.
export const WORLDS = {
  hrana: {
    sun: { az: -38, el: 42, color: "#fff0cf", power: 3.0 },
    env: { top: "#7cc8f2", horizon: "#e6f5f6", ground: "#9fcf7a", power: 0.75 },
    rim: { color: "#ffd9ea", power: 1.4 },
    exposure: 1.0,
    tufts: true,
    particles: { colors: ["#ff7ab0", "#ffd23f", "#ffffff", "#7ad8ff"], count: 34, size: 0.055, fall: 0.07, sway: 0.4, glow: 0 },
    items: {
      burger: ["HAMBURGER"],
      pizza: ["PICA", "SALAMA"],
      apple: ["JABOLKO", "JABOLČNI ZAVITEK", "JABOLČNI SOK"],
      icecream: ["SLADOLED", "VANILIJA"],
      cheese: ["SIR", "OCVRTI SIR", "PARMEZAN", "EMENTALEC", "MOCARELA"],
      carrot: ["KORENJE", "KORENČEK"],
      donut: ["KROF"],
      melon: ["LUBENICA"]
    }
  },
  zival: {
    sun: { az: -30, el: 44, color: "#a9d4ff", power: 2.1 },
    env: { top: "#0d3a52", horizon: "#2b8f95", ground: "#0f3b3a", power: 0.85 },
    rim: { color: "#5dffd8", power: 3.2 },
    exposure: 1.02,
    tufts: true,
    particles: { colors: ["#fff59a", "#b4ffda", "#8affea"], count: 48, size: 0.075, fall: -0.02, sway: 0.8, glow: 1 },
    items: {
      bee: ["ČEBELA", "ČMRLJ"],
      owl: ["SOVA"],
      frog: ["ŽABA", "KRASTAČA"],
      snail: ["POLŽ"],
      fish: ["RIBA", "ZLATA RIBICA"],
      bear: ["MEDVED", "RJAVI MEDVED", "BELI MEDVED", "GRIZLI"],
      ladybird: ["PIKAPOLONICA"]
    }
  },
  predmet: {
    sun: { az: 62, el: 38, color: "#ffe0b0", power: 2.7 },
    env: { top: "#e8d3b0", horizon: "#ffe9c8", ground: "#9a5f34", power: 0.7 },
    rim: { color: "#ffd08a", power: 2.0 },
    exposure: 0.98,
    tufts: false,
    particles: { colors: ["#fff2c8", "#ffe0a0"], count: 40, size: 0.04, fall: -0.012, sway: 0.5, glow: 1 },
    items: {
      umbrella: ["DEŽNIK", "SONČNIK"],
      bulb: ["ŽARNICA", "LUČ", "NAMIZNA SVETILKA"],
      key: ["KLJUČ", "KLJUČAVNICA"],
      clock: ["BUDILKA", "URA", "ŽEPNA URA", "SONČNA URA", "ROČNA URA", "STENSKA URA"],
      book: ["KNJIGA", "UČBENIK", "ENCIKLOPEDIJA", "KNJIŽNA POLICA"],
      ball: ["ŽOGA", "NOGOMETNA ŽOGA", "KOŠARKARSKA ŽOGA"],
      pencil: ["SVINČNIK", "ŠILČEK", "RADIRKA", "BARVICA", "PISALO", "BARVNI SVINČNIK", "PERESNICA"],
      cup: ["SKODELICA", "LONČEK"]
    }
  },
  drzava: {
    sun: { az: -58, el: 30, color: "#ffc9a0", power: 2.6 },
    env: { top: "#8a5fae", horizon: "#ffb08c", ground: "#7d8a55", power: 0.8 },
    rim: { color: "#ff9a6b", power: 3.0 },
    exposure: 1.0,
    tufts: true,
    particles: { colors: ["#ffd9e6", "#ffb9a0", "#ffffff"], count: 28, size: 0.06, fall: 0.05, sway: 0.8, glow: 0 },
    items: {
      globe: [],
      eiffel: ["FRANCIJA"],
      pyramid: ["EGIPT"],
      torii: ["JAPONSKA"],
      windmill: ["NIZOZEMSKA"],
      bigben: ["ZDRUŽENO KRALJESTVO"],
      maple: ["KANADA"],
      balloon: []
    }
  },
  poklic: {
    sun: { az: -44, el: 38, color: "#ffeecd", power: 3.0 },
    env: { top: "#6cc4dc", horizon: "#e6f7f2", ground: "#cfa777", power: 0.72 },
    rim: { color: "#fff1c9", power: 1.4 },
    exposure: 1.0,
    tufts: false,
    particles: { colors: ["#ffffff", "#ffd23f", "#ff7a5a"], count: 18, size: 0.05, fall: 0.06, sway: 0.6, glow: 0 },
    items: {
      chefhat: ["KUHAR", "PEK", "SLAŠČIČAR", "KUHARICA"],
      hardhat: ["ZIDAR", "RUDAR", "INŽENIR", "GRADBINEC"],
      stetho: ["ZDRAVNIK", "KARDIOLOG", "PEDIATER", "DRUŽINSKI ZDRAVNIK", "MEDICINSKA SESTRA", "MEDICINSKI TEHNIK"],
      firehat: ["GASILEC", "POKLICNI GASILEC"],
      palette: ["SLIKAR", "PLESKAR", "ILUSTRATOR", "UMETNIK"],
      camera: ["FOTOGRAF", "SNEMALEC", "FOTOREPORTER"],
      hammer: ["MEHANIK", "AVTOMEHANIK", "MIZAR", "TESAR", "MONTER", "SERVISER"]
    }
  },
  mesto: {
    sun: { az: -48, el: 34, color: "#ffc3a4", power: 2.0 },
    env: { top: "#3a4a9c", horizon: "#d98f86", ground: "#4c4766", power: 0.85 },
    rim: { color: "#ffb45e", power: 3.2 },
    exposure: 1.04,
    tufts: false,
    particles: { colors: ["#ffd98a", "#ffb45e", "#fff0c4"], count: 38, size: 0.07, fall: -0.03, sway: 0.6, glow: 1 },
    items: {
      castle: [],
      lamp: [],
      dragon: ["LJUBLJANA"],
      bridge: [],
      tram: []
    }
  },
  // the daily challenge
  izziv: {
    sun: { az: -34, el: 40, color: "#ffb08a", power: 2.3 },
    env: { top: "#241a4a", horizon: "#8a2f2a", ground: "#2a1420", power: 0.8 },
    rim: { color: "#ff5a2a", power: 4.2 },
    exposure: 1.04,
    tufts: false,
    storm: true,
    particles: { colors: ["#ff7a2a", "#ffb347", "#ff4a1f"], count: 44, size: 0.06, fall: -0.09, sway: 0.7, glow: 1 },
    items: { skull: [], pumpkin: [], bat: [], candle: [], hourglass: [], goblet: [] }
  },
  // the fight with lopov Groga
  obracun: {
    sun: { az: -35, el: 36, color: "#ffd9a8", power: 2.9 },
    env: { top: "#7a2f6a", horizon: "#ff8a5a", ground: "#a8483a", power: 0.85 },
    rim: { color: "#ff9a3a", power: 3.6 },
    exposure: 1.02,
    tufts: false,
    particles: { colors: ["#ffd98a", "#ffb45e", "#ffe9c0"], count: 36, size: 0.06, fall: -0.02, sway: 0.9, glow: 1 },
    items: {}
  },
  // with poglavar Nace
  postaja: {
    sun: { az: -36, el: 34, color: "#ffeccc", power: 2.9 },
    env: { top: "#1c5a78", horizon: "#3a9a98", ground: "#1c4a50", power: 0.9 },
    rim: { color: "#ffdc90", power: 3.2 },
    exposure: 1.06,
    tufts: false,
    particles: { colors: ["#ffd98a", "#ffe9b0", "#bfe8dc"], count: 32, size: 0.055, fall: -0.03, sway: 0.8, glow: 1 },
    items: {}
  },
  // with roparica Zala
  prelaz: {
    sun: { az: -42, el: 32, color: "#ffe2c4", power: 2.8 },
    env: { top: "#4f7cc8", horizon: "#c9d8f2", ground: "#7f9fd6", power: 0.85 },
    rim: { color: "#ffc08a", power: 3.0 },
    exposure: 1.0,
    tufts: false,
    particles: { colors: ["#ffffff", "#e6f1ff", "#cfe2ff"], count: 64, size: 0.055, fall: 0.14, sway: 0.7, glow: 0 },
    items: {}
  }
};

export function pickItems(categoryId, answer, count, random = Math.random) {
  const items = Object.entries(WORLDS[categoryId].items);
  const pool = items
    .filter(([, answers]) => !answers.includes(answer))
    .map(([name]) => name);

  for (let i = pool.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [pool[i], pool[j]] = [pool[j], pool[i]];
  }

  return pool.slice(0, Math.min(count, items.length - 1));
}
