import { asset } from "../assets.js";
import { getCurrentCategory, getSelectedCategories } from "../game/na-crko-engine.js";
import { MAX_LIVES, getLevelInfo } from "../game/na-crko-state.js";
import { solvedCount, weekday } from "../game/challenge.js";
import { isLocked, strands } from "../game/boss.js";
import { renderChallengeIntro, renderRules } from "./rules.js";
import { KNOCKS, hatPicture, renderChest, renderEarned, renderPrize, renderWardrobe } from "./wardrobe.js";

const KEYBOARD_ROWS = [
  ["Q", "W", "E", "R", "T", "Z", "U", "I", "O", "P", "Š", "Ž"],
  ["A", "S", "D", "F", "G", "H", "J", "K", "L", "Č"],
  ["Y", "X", "C", "V", "B", "N", "M"]
];

const HEART = '<svg viewBox="0 0 24 22" aria-hidden="true"><path d="M12 21 2.6 11.6A6 6 0 0 1 11 3l1 1 1-1a6 6 0 0 1 8.4 8.6Z"/></svg>';
const icon = (id) => asset(`icons/cat-${id}.webp`);

const TEMPLATE = `
  <main class="game">
    <header class="hud">
      <p class="brand">Vislice <span>Na črko</span></p>
      <div class="hearts" role="img" data-hearts></div>
      <dl class="stat points"><dt data-points-label>Točke</dt><dd data-points>0</dd></dl>
      <div class="level">
        <p><span>Stopnja <b data-level>1</b></span><span data-level-meta></span></p>
        <div class="level-bar"><i data-level-fill></i></div>
      </div>
      <dl class="stat extra"><dt>Ta igra</dt><dd data-run>0</dd></dl>
      <dl class="stat extra"><dt>Črke</dt><dd data-letters>0</dd></dl>
      <dl class="stat extra"><dt>Rekord</dt><dd data-best>0</dd></dl>
      <button class="mode-button" type="button" data-action="toggle-mode" data-mode-button>
        <img alt="" width="34" height="34" data-mode-icon /><span data-mode-label></span>
      </button>
      <button class="round-button hat-button" type="button" data-action="open-wardrobe" aria-label="Odpri omaro" title="Omara" data-hat-button></button>
      <button class="round-button" type="button" data-action="open-intro" aria-label="Odpri pravila igre" title="Pravila">?</button>
    </header>

    <section class="category" aria-label="Trenutna kategorija">
      <img class="category-icon" alt="" width="64" height="64" data-category-icon />
      <div class="category-copy">
        <h1 data-category></h1>
        <p><span class="lead" data-lead>Črka</span> <b data-letter></b><span data-step></span></p>
      </div>
      <ol class="steps" data-steps></ol>
    </section>

    <section class="stage" data-stage>
      <div class="mistakes" data-mistakes>
        <span>Napake <b data-mistake-text></b></span>
        <span class="pips" aria-hidden="true" data-pips></span>
      </div>
      <div class="rope" data-rope hidden>
        <span>Vrv popušča</span>
        <span class="strands" aria-hidden="true" data-strands></span>
      </div>
      <p class="shout" aria-hidden="true" data-shout hidden></p>
    </section>

    <section class="word" aria-label="Iskana beseda" data-word></section>

    <div class="assist">
      <p class="status" aria-live="polite" data-status></p>
      <button class="hint" type="button" data-action="hint" aria-label="Uporabi pomoč za razkritje ene črke">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 0-4 12.7c.7.6 1 1.3 1 2.3h6c0-1 .3-1.700 1-2.300A7 7 0 0 0 12 2Zm-3 17h6v1.200a1.800 1.800 0 0 1-1.800 1.800h-2.400A1.800 1.800 0 0 1 9 20.200Z"/></svg>
        Pomoč
      </button>
    </div>

    <section class="tray" data-tray>
      <div class="keyboard" role="group" aria-label="Tipkovnica" data-keyboard>
        ${KEYBOARD_ROWS.map((row) => `<div class="row">${row.map((k) => `<button class="key" type="button" data-key="${k}" aria-label="Ugibaj črko ${k}">${k}</button>`).join("")}</div>`).join("")}
      </div>
      <div class="result" aria-live="polite" data-result hidden>
        <div>
          <p class="result-title" data-result-title></p>
          <p class="result-text" data-result-text></p>
        </div>
        <button class="primary" type="button" data-action="advance"><b data-next></b><span data-countdown></span></button>
      </div>
    </section>
  </main>
  <div data-overlay></div>
`;

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
}

function setText(node, value) {
  const text = String(value);
  if (node.textContent !== text) node.textContent = text;
}

function plural(n, one, two, few, many) {
  const r = n % 100;
  return r === 1 ? one : r === 2 ? two : r === 3 || r === 4 ? few : many;
}

export class View {
  constructor(root) {
    this.root = root;
    root.innerHTML = TEMPLATE;
    this.$ = (name) => root.querySelector(`[data-${name}]`);
    this.game = root.querySelector(".game");
    this.keys = [...root.querySelectorAll("[data-key]")];
    this.overlay = this.$("overlay");
    this.overlayKind = "";
    this.wordKey = "";
  }

  stageRect() {
    const r = (this.overlay.querySelector("[data-free]") || this.$("stage")).getBoundingClientRect();
    return { x: r.left, y: r.top, width: r.width, height: r.height };
  }

  update(state) {
    const challenge = state.mode === "challenge";
    document.body.dataset.mode = challenge ? "challenge" : "normal";
    document.body.classList.toggle("preview", Boolean(state.preview));
    this.updateHud(state);
    this.updateCategory(state);
    this.updateMistakes(state);
    this.updateWord(state);
    this.updateKeys(state);
    this.updateStatus(state);
    this.updateResult(state);
  }

  updateHud({ run, round, profile, effects }) {
    const hearts = this.$("hearts");
    const maxLives = run.maxLives || MAX_LIVES;
    if (hearts.childElementCount !== maxLives) hearts.innerHTML = `<span class="heart">${HEART}</span>`.repeat(maxLives);
    [...hearts.children].forEach((heart, i) => {
      const full = i < run.lives;
      heart.className = `heart${full ? "" : " empty"}${effects.pulseLife && !full && i === run.lives ? " lost" : ""}${effects.pulseLife && full && i === run.lives - 1 && round.status === "letter-complete" ? " gained" : ""}`;
    });
    hearts.setAttribute("aria-label", `Življenja: ${run.lives} od ${maxLives}`);

    // After game over the run is already part of the profile total.
    const total = profile.totalPoints + (round.status === "game-over" && !run.maxLives ? 0 : run.runPoints);
    const level = getLevelInfo(total);
    setText(this.$("points"), total);
    setText(this.$("level"), level.currentLevel);
    setText(this.$("level-meta"), level.nextLevel ? `${level.progressValue} / ${level.progressMax}` : "Najvišja");
    this.$("level-fill").style.transform = `scaleX(${level.progressPercent / 100})`;
    setText(this.$("run"), run.runPoints);
    setText(this.$("letters"), run.completedLettersCount);
    setText(this.$("best"), profile.bestRunPoints);
  }

  updateCategory(state) {
    const category = getCurrentCategory(state);
    const { run, round } = state;
    const { boss } = round;
    const world = boss ? "obracun" : state.mode === "challenge" ? "izziv" : category.id;
    document.body.dataset.world = world;
    document.body.classList.toggle("fight", Boolean(boss));
    setText(this.$("category"), boss ? "Črni Brk" : category.label);
    const dusty = boss?.active && boss.trick === "dust";
    setText(this.$("lead"), boss ? `Obračun · ${dusty ? "?????" : category.label.toLocaleLowerCase("sl-SI")} na črko` : "Črka");
    setText(this.$("letter"), run.currentLetter);
    setText(this.$("step"), boss ? "" : `${run.currentCategoryIndex + 1}/${run.selectedCategoryIds.length}`);
    const image = this.$("category-icon");
    const picture = boss ? "obracun" : category.id;
    if (image.dataset.id !== picture) {
      image.dataset.id = picture;
      image.src = icon(picture);
      const box = this.game.querySelector(".category");
      box.classList.remove("enter");
      void box.offsetWidth;
      box.classList.add("enter");
    }

    const challenge = state.mode === "challenge";
    this.$("steps").classList.toggle("dots", challenge);
    const markup = challenge ? run.categoryResults.map((result, i) => {
      const kind = result !== "pending" ? result : i === run.currentCategoryIndex ? "current" : "locked";
      return `<li class="${kind}"></li>`;
    }).join("") : getSelectedCategories(state).map((c, i) => {
      const result = run.categoryResults[i];
      const current = i === run.currentCategoryIndex && round.status !== "letter-complete" && result === "pending";
      const kind = result === "solved" ? "solved" : result === "failed" ? "failed" : current ? "current" : "locked";
      const label = { solved: "Rešeno", failed: "Zgrešeno", current: "Trenutno", locked: "Zaklenjeno" }[kind];
      const mark = { solved: "✓", failed: "✕", current: "", locked: "" }[kind];
      return `<li class="${kind}" title="${escapeHtml(c.label)}: ${label}"><img src="${icon(c.id)}" alt="${escapeHtml(c.label)}: ${label}" width="28" height="28" />${mark ? `<b aria-hidden="true">${mark}</b>` : ""}</li>`;
    }).join("");
    if (this.stepsMarkup !== markup) {
      this.stepsMarkup = markup;
      this.$("steps").innerHTML = markup;
    }
  }

  updateMistakes(state) {
    const { round, effects } = state;
    this.$("rope").hidden = !round.boss;
    if (round.boss) {
      const { cut, total } = strands(state);
      const left = Array.from({ length: total }, (_, i) => `<i${i < cut ? ' class="cut"' : ""}></i>`).join("");
      if (this.strandsMarkup !== left) {
        this.strandsMarkup = left;
        this.$("strands").innerHTML = left;
      }
    }
    setText(this.$("mistake-text"), `${round.wrongGuessCount} / ${round.maxWrongGuesses}`);
    const pips = this.$("pips");
    const markup = Array.from({ length: round.maxWrongGuesses }, (_, i) => `<i${i < round.wrongGuessCount ? ' class="on"' : ""}></i>`).join("");
    if (this.pipsMarkup !== markup) {
      this.pipsMarkup = markup;
      pips.innerHTML = markup;
    }
    this.$("mistakes").classList.toggle("pulse", effects.pulseMistakes);
  }

  updateWord({ round, run, effects }) {
    const box = this.$("word");
    const key = `${round.answer}|${round.categoryId}|${run.completedLettersCount}`;
    if (key !== this.wordKey) {
      this.wordKey = key;
      let order = 0;
      box.innerHTML = round.answer.split(" ").map((word) =>
        `<span class="word-part">${[...word].map(() => `<span class="tile" style="--i:${order++}"><b></b></span>`).join("")}</span>`
      ).join("");
      this.fitWord();
    }

    const revealAll = !["playing", "word-solved", "boss-won"].includes(round.status);
    const letters = [...round.answer].filter((c) => c !== " ");
    const hitLetter = effects.correctLetter || effects.hintRevealedLetter;
    let hits = 0;
    box.querySelectorAll(".tile").forEach((tile, i) => {
      const letter = letters[i];
      const known = round.revealedLetters.has(letter);
      const visible = known || revealAll;
      const hit = visible && hitLetter === letter;
      const classes = ["tile"];
      if (visible) classes.push("open");
      if (visible && !known) classes.push("missed");
      if (known && letter === run.currentLetter) classes.push("clue");
      const stolen = !visible && round.boss?.stolen === letter;
      if (stolen) classes.push("stolen");
      if (hit) classes.push("hit");
      const name = classes.join(" ");
      if (tile.className !== name) tile.className = name;
      if (hit) tile.style.setProperty("--d", `${hits++ * 70}ms`);
      setText(tile.firstElementChild, visible ? letter : stolen ? "?" : "");
    });
    box.classList.toggle("solved", ["word-solved", "boss-won"].includes(round.status) || (round.status === "letter-complete" && letters.every((l) => round.revealedLetters.has(l))));
    box.setAttribute("aria-label", `Iskana beseda: ${[...round.answer].map((c) => (c === " " ? "," : round.revealedLetters.has(c) || revealAll ? c : "prazno")).join(" ")}`);
  }

  // Largest tile size at which the whole answer fits, wrapping between words.
  fitWord() {
    const box = this.$("word");
    const parts = [...box.querySelectorAll(".word-part")].map((p) => p.childElementCount);
    if (!parts.length) return;
    const width = box.clientWidth;
    const style = getComputedStyle(box);
    // Side by side with the stage the word gets whatever height is left (0).
    const maxHeight = parseFloat(style.getPropertyValue("--word-height")) || box.clientHeight;
    const biggest = parseFloat(style.getPropertyValue("--tile-max")) || 54;
    let size = biggest;
    for (; size > 13; size -= 1) {
      const gap = size * 0.12;
      const space = size * 0.55;
      let rows = 1;
      let x = 0;
      let fits = true;
      for (const n of parts) {
        const w = n * size + (n - 1) * gap;
        if (w > width) { fits = false; break; }
        if (x && x + space + w > width) { rows += 1; x = 0; }
        x += (x ? space : 0) + w;
      }
      if (fits && rows * size * 1.22 + (rows - 1) * size * 0.2 <= maxHeight) break;
    }
    box.style.setProperty("--tile", `${size}px`);
  }

  // Where a letter of the word is on the screen.
  tileCentre(letter) {
    const letters = [...this.wordKey.split("|")[0]].filter((c) => c !== " ");
    const r = this.$("word").querySelectorAll(".tile")[letters.indexOf(letter)].getBoundingClientRect();
    return [r.left + r.width / 2, r.top + r.height / 2];
  }

  // Big words over the stage: "REŠEN!", "Hop, moja je!"
  shout(text, kind = "", seconds = 1.8) {
    const node = this.$("shout");
    window.clearTimeout(this.shoutTimer);
    node.className = `shout ${kind}`;
    node.innerHTML = text;
    node.hidden = !text;
    if (text) this.shoutTimer = window.setTimeout(() => (node.hidden = true), seconds * 1000);
  }

  updateKeys(state) {
    const { round, run, effects } = state;
    const playing = round.status === "playing";
    for (const key of this.keys) {
      const letter = key.dataset.key;
      const right = round.revealedLetters.has(letter);
      const wrong = round.wrongLetters.has(letter);
      const classes = ["key"];
      if (right) classes.push(letter === run.currentLetter ? "clue" : "right");
      if (wrong) classes.push("wrong");
      const locked = playing && !right && !wrong && isLocked(state, letter);
      if (locked) classes.push("locked");
      if (playing && round.boss?.stolen === letter) classes.push("back");
      if (effects.wrongLetter === letter || effects.lockedLetter === letter) classes.push("shake");
      if (effects.correctLetter === letter) classes.push("bump");
      const name = classes.join(" ");
      if (key.className !== name) key.className = name;
      key.disabled = !playing || right || wrong;
    }
  }

  updateStatus({ round, run, effects }) {
    const hidden = [...new Set([...round.answer])].some((l) => l !== " " && l !== run.currentLetter && !round.revealedLetters.has(l));
    const hint = this.root.querySelector(".hint");
    hint.hidden = run.maxLives > 0 || Boolean(round.boss);
    hint.disabled = round.status !== "playing" || run.hintUsedForCurrentLetter || !run.hintAvailableForLetter || !hidden;

    const left = round.maxWrongGuesses - round.wrongGuessCount;
    let text = `Še ${left} ${plural(left, "napaka", "napaki", "napake", "napak")} do konca`;
    let tone = "";
    const { boss } = round;
    const untouched = boss && round.revealedLetters.size === 1 && !round.wrongLetters.size;
    if (round.status !== "playing") text = "";
    else if (boss?.active) {
      tone = "trap";
      text = {
        thief: `Jaka je ukradel črko ${boss.stolen}. Ugani jo še enkrat!`,
        dust: `Prah je zakril kategorijo. Še ${boss.dust} ${plural(boss.dust, "prava črka", "pravi črki", "prave črke", "pravih črk")}!`,
        padlock: "Samoglasniki so zaklenjeni. Najprej ugani soglasnik!"
      }[boss.trick];
    } else if (untouched) text = "Vsaka prava črka prereže eno nit vrvi.";
    else if (effects.hintRevealedLetter) { text = `Pomoč je razkrila črko ${effects.hintRevealedLetter}.`; tone = "good"; }
    else if (effects.hintUnavailable) text = "V tej besedi ni več skritih črk za pomoč.";
    else if (effects.wrongLetter) { text = `Črke ${effects.wrongLetter} ni v besedi.`; tone = "bad"; }
    const node = this.$("status");
    setText(node, text);
    node.dataset.tone = tone;
  }

  updateResult({ round, run }) {
    const box = this.$("result");
    const tray = this.$("tray");
    const content = {
      "word-solved": () => ["good", "Pravilno!", `+${round.pointsAwardedLastStep} točk`],
      "word-failed": () => ["bad", "Ni uspelo", `Beseda je bila ${round.answer}.`],
      "letter-complete": () => ["reward", `Črka ${run.currentLetter} je zaključena`, [
        `+${round.lastLetterBonus} točk`,
        round.lastPerfectBonus ? `+${round.lastPerfectBonus} bonus` : "",
        round.lastLifeGained ? "+1 življenje" : ""
      ].filter(Boolean).join(" · ")],
      "boss-won": () => ["good", "Kavboj je rešen!", `+${round.pointsAwardedLastStep} točk in skrinja Črnega Brka`],
      "boss-lost": () => ["bad", "Črni Brk zmaga", `Beseda je bila ${round.answer}. Življenja ne izgubiš, klobuk pa ima zdaj on.`]
    }[round.status]?.();
    tray.classList.toggle("show-result", Boolean(content));
    this.$("keyboard").inert = Boolean(content);
    box.hidden = !content;
    if (!content) return;
    box.dataset.tone = content[0];
    setText(this.$("result-title"), content[1]);
    setText(this.$("result-text"), content[2]);
    setText(this.$("next"), { "letter-complete": "Na obračun!", "boss-won": round.boss?.opened ? "" : "Odpri skrinjo" }[round.status] || "Naprej");
  }

  // Shows where the button leads, and a mark while today's attempt is unused.
  setModeButton(challenge, status) {
    const button = this.$("mode-button");
    const label = challenge ? "Običajna igra" : "Dnevni izziv";
    if (button.dataset.label !== label) {
      button.dataset.label = label;
      button.setAttribute("aria-label", label);
      button.title = label;
      this.$("mode-icon").src = challenge ? asset("icons/icon-192.png") : icon("izziv");
      setText(this.$("mode-label"), label);
    }
    button.classList.toggle("fresh", !challenge && status !== "done");
  }

  // Shows the hat he wears, and a dot when something new waits in the wardrobe.
  setWardrobe(w) {
    const button = this.$("hat-button");
    const id = w.hatGone ? "novice" : w.outfit.hat;
    if (button.dataset.hat !== `${id}`) {
      button.dataset.hat = `${id}`;
      button.innerHTML = hatPicture(id);
    }
    button.classList.toggle("fresh", w.fresh.length > 0);
  }

  drawWardrobe(w, tab) {
    const box = this.overlay.querySelector("[data-items]");
    const { scrollTop } = box || {};
    const focus = box && document.activeElement?.closest("[data-action]")?.dataset;
    this.overlay.innerHTML = renderWardrobe(w, tab);
    if (!box) return this.overlay.querySelector("[data-autofocus]").focus({ preventScroll: true });
    this.overlay.querySelector("[data-items]").scrollTop = scrollTop;
    const same = [...this.overlay.querySelectorAll("[data-action]")].find((node) => focus && ["action", "item", "tab"].every((k) => node.dataset[k] === focus[k]));
    same?.focus({ preventScroll: true });
  }

  // k knocks so far; -1 while the wheel turns.
  setKnocks(k) {
    const button = this.overlay.querySelector("[data-knock]");
    if (!button) return;
    button.hidden = k < 0;
    if (k >= 0) setText(button, KNOCKS[k]);
  }

  // Shows the prize and returns the space that is left for its card.
  showPrize(prize) {
    const foot = this.overlay.querySelector("[data-chest-foot]");
    if (!foot.querySelector("[data-prize]")) {
      foot.innerHTML = renderPrize(prize);
      foot.querySelector("[data-autofocus]").focus({ preventScroll: true });
    }
    const p = foot.querySelector("[data-prize]").getBoundingClientRect();
    const top = this.overlay.querySelector("h2").getBoundingClientRect().bottom;
    const beside = p.left > window.innerWidth * 0.4;
    return beside ? { x: 0, y: top, width: p.left, height: window.innerHeight - top } : { x: 0, y: top, width: window.innerWidth, height: p.top - top };
  }

  setCountdown(autoAdvance) {
    const button = this.root.querySelector(".primary[data-action='advance']");
    const seconds = autoAdvance ? Math.max(0, Math.ceil((autoAdvance.endsAt - Date.now()) / 1000)) : null;
    setText(this.$("countdown"), seconds === null ? "" : ` (${seconds})`);
    const running = Boolean(autoAdvance);
    if (button.classList.contains("counting") !== running || (running && button.dataset.start !== String(autoAdvance.startedAt))) {
      button.classList.remove("counting");
      if (running) {
        void button.offsetWidth;
        button.dataset.start = autoAdvance.startedAt;
        button.style.setProperty("--time", `${autoAdvance.delay}ms`);
        button.classList.add("counting");
      }
    }
  }

  showOverlay(kind, state, firstVisit) {
    if (this.overlayKind === kind) return;
    this.overlayKind = kind;
    this.game.inert = Boolean(kind);
    document.body.classList.toggle("has-overlay", Boolean(kind));
    document.body.classList.toggle("no-game", ["wardrobe", "chest", "boss-intro"].includes(kind));
    if (kind === "wardrobe") return; // drawn by drawWardrobe
    if (kind.startsWith("earned:")) this.overlay.innerHTML = renderEarned(kind.slice(7));
    else this.overlay.innerHTML = {
      chest: () => renderChest(),
      "boss-intro": () => '<div class="showdown" data-action="skip-intro"><p>Obračun!</p><div data-free></div></div>',
      rules: () => renderRules(firstVisit),
      "game-over": () => this.renderGameOver(state),
      "challenge-intro": () => renderChallengeIntro(weekday(state.run.day), state.preview),
      "challenge-over": () => this.renderChallengeOver(state)
    }[kind]?.() || "";
    this.overlay.querySelector("[data-autofocus]")?.focus({ preventScroll: true });
  }

  setNextChallenge(ms) {
    const node = this.overlay.querySelector("[data-next-challenge]");
    if (!node) return;
    const minutes = Math.max(1, Math.ceil(ms / 60000));
    setText(node, minutes >= 60 ? `${Math.floor(minutes / 60)} h ${minutes % 60} min` : `${minutes} min`);
  }

  renderChallengeOver(state) {
    const { run, round, words } = state;
    const solved = solvedCount(state);
    const lead = run.lives > 0 ? "Danes ni več besed. Kavboj je preživel." : state.unknownWord ? "Jutri te čakajo nove besede." : `Zadnja beseda je bila <b>${escapeHtml(round.answer)}</b>.`;
    return `
      <div class="overlay" role="dialog" aria-modal="true" aria-labelledby="over-title">
        <section class="sheet small">
          <h2 id="over-title">${solved === words.length ? "Izziv premagan" : "Konec izziva"}</h2>
          <p class="sheet-lead">${lead}</p>
          <ol class="outcome" aria-label="Rešene besede: ${solved} od ${words.length}">${run.categoryResults.map((r) => `<li class="${r}"></li>`).join("")}</ol>
          <dl class="summary">
            <div><dt>Rešene besede</dt><dd>${solved} / ${words.length}</dd></div>
            <div><dt>Točke</dt><dd>${run.runPoints}</dd></div>
          </dl>
          <p class="next">Naslednji izziv čez <b data-next-challenge></b></p>
          <button class="primary wide" type="button" data-action="toggle-mode" data-autofocus>Običajna igra</button>
        </section>
      </div>`;
  }

  renderGameOver({ round, profile }) {
    const s = round.finalSummary;
    const record = s.beatBestRun || s.beatBestLetters;
    return `
      <div class="overlay" role="dialog" aria-modal="true" aria-labelledby="over-title">
        <section class="sheet small">
          <h2 id="over-title">Konec igre</h2>
          <p class="sheet-lead">Zadnja beseda je bila <b>${escapeHtml(round.answer)}</b>.${record ? " Dosežen je nov osebni rekord!" : ""}</p>
          <dl class="summary">
            <div><dt>Točke v tej igri</dt><dd>${s.runPoints}</dd></div>
            <div><dt>Zaključene črke</dt><dd>${s.completedLetters}</dd></div>
            <div><dt>Najboljša igra</dt><dd>${profile.bestRunPoints}</dd></div>
            <div><dt>Največ črk</dt><dd>${profile.bestCompletedLetters}</dd></div>
          </dl>
          <button class="primary wide" type="button" data-action="restart" data-autofocus>Nova igra</button>
        </section>
      </div>`;
  }
}
