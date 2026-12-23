import { BOSSES } from "../data/bosses.js";
import { ITEMS, RARITIES, SLOTS, STARTERS, getItem, progressOf } from "../game/wardrobe.js";

// Pictures of all items lie in two atlases of 7 x 6 cells: on their own and worn.
export const ORDER = [...ITEMS.map(({ key }) => key), "hat_", "moustache_", "scarf_", "hat_novice", "weapon_"];
export const CELL = { width: 312, height: 240, columns: 7, rows: 6 };
export const cellOf = (key) => {
  const i = Math.max(0, ORDER.indexOf(key));
  return [i % CELL.columns, Math.floor(i / CELL.columns)];
};
const picture = (key, kind = "items") => {
  const [x, y] = cellOf(key);
  return `<i class="pic${kind === "worn" ? " worn" : ""}" style="background-position:${(x / (CELL.columns - 1)) * 100}% ${(y / (CELL.rows - 1)) * 100}%" aria-hidden="true"></i>`;
};
export const hatPicture = (id = "") => picture(`hat_${id}`);

const NEW = { hat: "Nov klobuk!", moustache: "Novi brki!", scarf: "Nova ruta!", weapon: "Novo orožje!" };
const TICK = '<b class="tick" aria-hidden="true">✓</b>';
const tag = (rarity) => `<span class="tag" style="--r:${RARITIES[rarity].color}">${RARITIES[rarity].label}</span>`;

export function renderWardrobe(w, tab) {
  const worn = w.outfit[tab] || "";
  const card = (id, name) => `
    <button class="item${worn === id ? " worn" : ""}" type="button" data-action="wear" data-item="${id}" aria-pressed="${worn === id}">
      ${picture(`${tab}_${id}`)}<span>${name}</span>${worn === id ? TICK : ""}${w.fresh.includes(`${tab}_${id}`) ? '<b class="new">novo</b>' : ""}
    </button>`;
  const locked = (entry) => {
    const have = progressOf(w, entry);
    return `
    <div class="item locked">
      ${picture(entry.key)}<span>${entry.how}</span>
      <small>${have} / ${entry.need} ${entry.unit}</small>
      <i class="bar"><i style="width:${(have / entry.need) * 100}%"></i></i>
    </div>`;
  };
  const list = ITEMS.filter(({ slot }) => slot === tab);
  const owned = list.filter(({ key }) => w.owned.includes(key));
  const missing = list.filter(({ key }) => !w.owned.includes(key));
  return `
    <div class="wardrobe" role="dialog" aria-modal="true" aria-labelledby="wardrobe-title">
      <h2 id="wardrobe-title">Omara</h2>
      <button class="round-button wardrobe-close" type="button" data-action="close-wardrobe" aria-label="Zapri omaro" data-autofocus>×</button>
      <div class="wardrobe-view" data-free data-pose></div>
      <button class="round-button wardrobe-mix" type="button" data-action="mix" aria-label="Naključna oprava" title="Naključna oprava">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h4l9 10h5M3 17h4l3-3.300M13.500 9.700 16 7h5M18 4l3 3-3 3M18 14l3 3-3 3"/></svg>
      </button>
      <section class="wardrobe-sheet">
        <div class="tabs" role="tablist">${SLOTS.map(([slot, name]) => `
          <button type="button" role="tab" aria-selected="${slot === tab}" data-action="tab" data-tab="${slot}">${name}${w.fresh.some((key) => key.startsWith(slot)) && slot !== tab ? '<b class="dot"></b>' : ""}</button>`).join("")}
        </div>
        ${tab === "hat" && w.hatGone ? '<p class="wardrobe-note">Klobuk so ti vzeli v obračunu. Zmagaj v naslednjem in spet bo tvoj.</p>' : ""}
        <div class="items" data-items>
          ${card("", STARTERS[tab])}${owned.map(({ id, name }) => card(id, name)).join("")}${missing.map(locked).join("")}
        </div>
      </section>
    </div>`;
}

export function renderEarned(key) {
  const entry = getItem(key);
  return `
    <div class="overlay" role="dialog" aria-modal="true" aria-labelledby="earned-title">
      <section class="sheet small earned">
        ${tag(entry.rarity)}
        <h2 id="earned-title">${NEW[entry.slot]}</h2>
        <div class="earned-pic" style="--r:${RARITIES[entry.rarity].color}">${picture(entry.key, "worn")}</div>
        <p class="earned-name">${entry.name}</p>
        <p class="sheet-lead">${entry.how}.</p>
        <div class="sheet-actions">
          <button class="primary wide" type="button" data-action="wear-earned" data-autofocus>Nosi zdaj</button>
          <button class="link" type="button" data-action="store-earned">Pospravi v omaro</button>
        </div>
      </section>
    </div>`;
}

export const KNOCKS = ["Odpri skrinjo", "Še enkrat!", "Skoraj!", "…"];

// `slot` says what is inside, `id` who has been beaten.
export function renderChest(slot, id) {
  return `
    <div class="chest" data-slot="${slot}" role="dialog" aria-modal="true" aria-labelledby="chest-title">
      <h2 id="chest-title">${slot === "weapon" ? "Skrinja z orožjem" : `Skrinja ${BOSSES[id].of}`}</h2>
      <div class="chest-foot" data-chest-foot>
        <button class="primary" type="button" data-action="knock" data-knock data-autofocus>${KNOCKS[0]}</button>
      </div>
    </div>`;
}

export function renderPrize(prize) {
  const { color } = RARITIES[prize.rarity];
  const body = prize.item
    ? `${picture(prize.item.key, "worn")}${tag(prize.rarity)}<p class="prize-name">${prize.item.name}</p><p>Tako mu pristaja.</p>
       <button class="primary wide" type="button" data-action="wear-prize" data-autofocus>Nosi zdaj</button>
       <button class="link" type="button" data-action="close-chest">Pospravi v omaro</button>`
    : `${tag(prize.rarity)}<p class="prize-name">+${prize.points} točk</p><p>Vse iz te skrinje že imaš.</p>
       <button class="primary wide" type="button" data-action="close-chest" data-autofocus>Naprej</button>`;
  return `<section class="prize${prize.item ? "" : " points"}" style="--r:${color}" aria-live="polite" data-prize>${body}</section>`;
}

// What the 3D wheel paints on its cards.
export function wheelCards(cards, image) {
  return cards.map(({ rarity, item, points }) => {
    const { color, ray } = RARITIES[rarity];
    const power = { common: 14, rare: 26, legendary: 46 }[rarity];
    if (!item) return { name: `${points} točk`, big: `+${points}`, color, ray, power };
    const [x, y] = cellOf(item.key);
    return { name: item.name, color, ray, power, image, cell: [x * CELL.width, y * CELL.height, CELL.width, CELL.height] };
  });
}
