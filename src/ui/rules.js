import { asset } from "../assets.js";
import { WORDS_PER_DAY } from "../game/challenge.js";
import { MAX_MISTAKES } from "../game/na-crko-state.js";
import { SETS } from "./sound.js";

const card = (image, title, items) => `
  <article class="rule">
    <img src="${asset(`icons/${image}.webp`)}" alt="" width="72" height="72" />
    <div>
      <h3>${title}</h3>
      <ul>${items.map((item) => `<li>${item}</li>`).join("")}</ul>
    </div>
  </article>`;

export function renderRules(firstVisit) {
  return `
    <div class="overlay" role="dialog" aria-modal="true" aria-labelledby="rules-title" data-intro-overlay>
      <section class="sheet">
        <button class="round-button close" type="button" data-action="dismiss-intro" aria-label="Zapri pravila">×</button>
        <header class="sheet-head">
          <img src="${asset("icons/hero.webp")}" alt="" width="150" height="178" />
          <div>
            <h2 id="rules-title">Vislice <span>Na črko</span></h2>
            <p class="sheet-lead">Ugibaj besede po kategorijah in preživi čim dlje.</p>
          </div>
        </header>
        <div class="sounds" role="group" aria-labelledby="sounds-title">
          <h3 id="sounds-title">Zvok</h3>
          ${[...SETS, ["", "Brez"]].map(([id, name]) => `<button type="button" data-action="choose-sound" data-sound="${id}">${name}</button>`).join("")}
        </div>
        <div class="rules">
          ${card("cat-predmet", "Kako igraš?", [
            "Dobiš črko in kategorijo. Beseda se začne na prikazano črko.",
            "Ugibaj črke s tipkovnico. Ko uganeš besedo, greš na naslednjo kategorijo.",
            "Ko zaključiš vse kategorije pri isti črki, dobiš novo črko.",
            "Vsaka nova črka je težja: prva ima 3 kategorije, druga 4, tretja 5, od četrte naprej pa 6.",
            "Besede so vse težje: iz kategorije v kategorijo in iz črke v črko."
          ])}
          ${card("cat-zival", "Napake", [
            "Vsaka napačna črka postavi en del vislic, nato pa še kavboja ali kavbojko.",
            `Pri ${MAX_MISTAKES}. napaki junak obvisi in igre je konec.`,
            "Pri vsaki novi besedi začneš brez napak."
          ])}
          ${card("cat-drzava", "Točke", [
            "Rešena beseda: +100 točk, manj napak pomeni več bonus točk.",
            "Zaključena črka: +250 točk.",
            "Črka brez ene same napake: še +150 točk."
          ])}
          ${card("cat-groga", "Obračun in omara", [
            "Po vsaki zaključeni črki te z eno besedo čaka lopov Groga, poglavar Nace ali roparica Zala. Tvoj junak stoji na kupu desk in vsaka napaka izmakne eno.",
            "Po prvi napaki pride zvijača: Groga ukrade črko, Nace skrije kategorijo, Zala zamrzne samoglasnike. Od tretje črke naprej lahko pride dvakrat.",
            "Če zmagaš, dobiš +300 točk in skrinjo: pri Grogi so v njej brki in frizure, pri Nacetu klobuki, pri Zali rute. Če izgubiš, ti vzame samo klobuk in igra gre naprej.",
            "Ko premagaš vse tri, odpreš še skrinjo z orožjem. Orožje je samo za okras.",
            "Vse, kar dobiš iz skrinj ali z dosežki, te čaka v omari. Tam izbereš tudi, ali igra kavboj ali kavbojka."
          ])}
          ${card("cat-izziv", "Dnevni izziv", [
            "Gumb z lobanjo odpre 12 težkih besed. Vedno igraš vseh 12, šteje pa, koliko besed rešiš. Na dan imaš en sam poskus."
          ])}
        </div>
        <div class="sheet-actions">
          <button class="primary wide" type="button" data-action="accept-intro" data-autofocus>Začni igrati</button>
          <button class="link" type="button" data-action="dismiss-intro">${firstVisit ? "Prikaži pravila kasneje" : "Zapri pravila"}</button>
        </div>
      </section>
    </div>`;
}

const DAYS = ["Ponedeljek", "Torek", "Sreda", "Četrtek", "Petek", "Sobota", "Nedelja"];

export function renderChallengeIntro(day, unused) {
  return `
    <div class="overlay" role="dialog" aria-modal="true" aria-labelledby="challenge-title">
      <section class="sheet small">
        <img class="sheet-badge" src="${asset("icons/cat-izziv.webp")}" alt="" width="120" height="120" />
        <h2 id="challenge-title">Dnevni izziv</h2>
        <p class="sheet-lead">${DAYS[day]}, težavnost ${day + 1} od 7</p>
        <p class="threat" aria-hidden="true">${DAYS.map((_, i) => `<i${i <= day ? ' class="on"' : ""}></i>`).join("")}</p>
        <ul class="terms">
          <li><b>${WORDS_PER_DAY} težkih besed</b>, vsaka težja od prejšnje. Vsak dan so nove, od ponedeljka do nedelje vse težje.</li>
          <li><b>${MAX_MISTAKES} napak na besedo.</b> Vedno igraš vseh ${WORDS_PER_DAY} besed, šteje pa, koliko jih rešiš.</li>
          <li><b>En sam poskus na dan.</b> Če igro zapreš, danes nadaljuješ na istem mestu.</li>
        </ul>
        <div class="sheet-actions">
          ${unused
            ? `<button class="primary wide" type="button" data-action="start-challenge" data-autofocus>Začni izziv</button>
          <button class="link" type="button" data-action="toggle-mode">Nazaj na običajno igro</button>`
            : '<button class="primary wide" type="button" data-action="dismiss-intro" data-autofocus>Nadaljuj izziv</button>'}
        </div>
      </section>
    </div>`;
}
