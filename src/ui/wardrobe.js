import { asset } from "../assets.js";
import { BOSSES } from "../data/bosses.js";
import { FIRST, ITEMS, MORE, RARITIES, STARTERS, WHO, clothesOf, getItem, ownerOf, progressOf, slotsOf } from "../game/wardrobe.js";

// Pictures of all items lie in two atlases of 7 x 8 cells: on their own and worn.
// What the two came with is there as well, hers with `ona` where he has the same kind.
export const ORDER = [
  ...FIRST.map(({ key }) => key), "hat_", "moustache_", "scarf_", "hat_novice", "weapon_",
  ...MORE.map(({ key }) => key), "hair_", "hat_ona", "scarf_ona"
];
export const CELL = { width: 312, height: 240, columns: 7, rows: 8 };
const starter = (who, slot) => (who === "kavbojka" && ["hat", "scarf"].includes(slot) ? `${slot}_ona` : `${slot}_`);
export const cellOf = (key) => {
  const i = Math.max(0, ORDER.indexOf(key));
  return [i % CELL.columns, Math.floor(i / CELL.columns)];
};
const picture = (key, kind = "items") => {
  const [x, y] = cellOf(key);
  return `<i class="pic${kind === "worn" ? " worn" : ""}" style="background-position:${(x / (CELL.columns - 1)) * 100}% ${(y / (CELL.rows - 1)) * 100}%" aria-hidden="true"></i>`;
};
export const hatPicture = ({ who, hat }) => picture(hat ? `hat_${hat}` : starter(who, "hat"));
const face = (who) => `<img src="${asset(`icons/${who}.webp`)}" alt="" width="30" height="30" />`;
const forWhom = (slot) => {
  const only = ownerOf(slot);
  return `<p class="for">${only ? face(only) : Object.keys(WHO).map(face).join("")}${{ kavboj: "Za kavboja", kavbojka: "Za kavbojko" }[only] || "Za oba"}</p>`;
};

const NEW = { hat: "Nov klobuk!", moustache: "Novi brki!", hair: "Nova frizura!", scarf: "Nova ruta!", weapon: "Novo orožje!" };
const TICK = '<b class="tick" aria-hidden="true">✓</b>';
const tag = (rarity) => `<span class="tag" style="--r:${RARITIES[rarity].color}">${RARITIES[rarity].label}</span>`;

// One page of the wardrobe: what they came with, what they have and what can still be earned.
function renderPage(w, who, tab) {
  const card = (id, name) => `
    <button class="item" type="button" data-action="wear" data-item="${id}">
      ${picture(id ? `${tab}_${id}` : starter(who, tab))}<span>${name}</span>${TICK}${w.fresh.includes(`${tab}_${id}`) ? '<b class="new">novo</b>' : ""}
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
        <div class="items" role="tabpanel" data-items="${tab}" data-who="${who}" hidden>
          ${card("", STARTERS[who][tab])}${owned.map(({ id, name }) => card(id, name)).join("")}${missing.map(locked).join("")}
        </div>`;
}

const TURN = '<svg viewBox="0 0 64 26" aria-hidden="true"><path d="M12 6C4 9 3 14 11 18c10 5 32 5 42 0 8-4 7-9-1-12M12 6l-7-1M12 6l-1 7M52 6l7-1M52 6l1 7"/></svg>';

// All pages are there from the start, so that changing between them loads nothing.
export function renderWardrobe(w) {
  return `
    <div class="wardrobe" role="dialog" aria-modal="true" aria-labelledby="wardrobe-title">
      <h2 id="wardrobe-title">Omara</h2>
      <button class="round-button wardrobe-close" type="button" data-action="close-wardrobe" aria-label="Zapri omaro" data-autofocus>×</button>
      <div class="wardrobe-view" data-free data-pose><span class="turn-hint" data-turn-hint>${TURN}Povleci in zavrti</span></div>
      <button class="round-button wardrobe-mix" type="button" data-action="mix" aria-label="Naključna oprava" title="Naključna oprava">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h4l9 10h5M3 17h4l3-3.300M13.500 9.700 16 7h5M18 4l3 3-3 3M18 14l3 3-3 3"/></svg>
      </button>
      <section class="wardrobe-sheet">
        <div class="who" role="group" aria-label="Kdo igra">${Object.entries(WHO).map(([who, name]) => `
          <button type="button" data-action="who" data-who="${who}">${face(who)}${name}</button>`).join("")}
        </div>
        ${Object.keys(WHO).map((who) => `<div class="tabs" role="tablist" data-tabs data-who="${who}" hidden>${slotsOf(who).map(([slot, name]) => `
          <button type="button" role="tab" data-action="tab" data-tab="${slot}">${name}<b class="dot" hidden></b></button>`).join("")}
        </div>`).join("")}
        <p class="wardrobe-note" data-hat-note hidden>Klobuk so ti vzeli v obračunu. Zmagaj v naslednjem in spet bo tvoj.</p>
        ${Object.keys(WHO).flatMap((who) => slotsOf(who).map(([slot]) => renderPage(w, who, slot))).join("")}
      </section>
    </div>`;
}

export function syncWardrobe(root, w, tab) {
  for (const button of root.querySelectorAll("[data-action=who]")) button.setAttribute("aria-pressed", button.dataset.who === w.who);
  for (const tabs of root.querySelectorAll("[data-tabs]")) tabs.hidden = tabs.dataset.who !== w.who;
  for (const button of root.querySelectorAll("[data-tab]")) {
    const { tab: slot } = button.dataset;
    button.setAttribute("aria-selected", slot === tab);
    button.querySelector(".dot").hidden = slot === tab || !w.fresh.some((key) => key.startsWith(slot));
  }
  root.querySelector("[data-hat-note]").hidden = tab !== "hat" || !w.hatGone;
  for (const page of root.querySelectorAll("[data-items]")) {
    const { items: slot } = page.dataset;
    page.hidden = slot !== tab || page.dataset.who !== w.who;
    if (page.hidden) continue;
    for (const button of page.querySelectorAll("[data-item]")) {
      const worn = (clothesOf(w)[slot] || "") === button.dataset.item;
      button.classList.toggle("worn", worn);
      button.setAttribute("aria-pressed", worn);
    }
  }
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
        ${forWhom(entry.slot)}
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
      <ul class="odds" aria-label="Možnosti">${Object.values(RARITIES).map(({ label, color, odds }) => `<li style="--r:${color}">${label} <b>${Math.round(odds * 100)} %</b></li>`).join("")}</ul>
      <div class="chest-foot" data-chest-foot>
        <button class="primary" type="button" data-action="knock" data-knock data-autofocus>${KNOCKS[0]}</button>
      </div>
    </div>`;
}

export function renderPrize(prize) {
  const { color } = RARITIES[prize.rarity];
  const body = prize.item
    ? `${picture(prize.item.key, "worn")}${tag(prize.rarity)}<p class="prize-name">${prize.item.name}</p>${forWhom(prize.item.slot)}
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
