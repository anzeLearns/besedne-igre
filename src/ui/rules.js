const card = (image, title, items) => `
  <article class="rule">
    <img src="./assets/icons/${image}.webp" alt="" width="72" height="72" />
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
          <img src="./assets/icons/hero.webp" alt="" width="150" height="178" />
          <div>
            <h2 id="rules-title">Vislice <span>Na črko</span></h2>
            <p class="sheet-lead">Ugibaj besede po kategorijah in preživi čim dlje.</p>
          </div>
        </header>
        <div class="rules">
          ${card("cat-predmet", "Kako igraš?", [
            "Dobiš črko in kategorijo. Beseda se začne na prikazano črko.",
            "Ugibaj črke s tipkovnico. Ko uganeš besedo, greš na naslednjo kategorijo.",
            "Ko zaključiš vse kategorije pri isti črki, dobiš novo črko.",
            "Vsaka nova črka je težja: prva ima 3 kategorije, druga 4, tretja 5, od četrte naprej pa 6."
          ])}
          ${card("cat-zival", "Življenja in napake", [
            "Začneš s 5 življenji. Vsaka beseda ima omejeno število napak.",
            "Če besede ne rešiš, izgubiš 1 življenje.",
            "Ko zaključiš celo črko, dobiš +1 življenje, največ do 5.",
            "Pri vsaki črki lahko enkrat uporabiš pomoč."
          ])}
          ${card("cat-drzava", "Točke", [
            "Rešena beseda: +100 točk, manj napak pomeni več bonus točk.",
            "Zaključena črka: +250 točk.",
            "Popolna črka prinese dodaten bonus."
          ])}
        </div>
        <div class="sheet-actions">
          <button class="primary wide" type="button" data-action="accept-intro" data-autofocus>Začni igrati</button>
          <button class="link" type="button" data-action="dismiss-intro">${firstVisit ? "Prikaži pravila kasneje" : "Zapri pravila"}</button>
        </div>
      </section>
    </div>`;
}
