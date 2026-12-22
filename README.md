# Vislice Na črko

Slovenska besedna igra v 3D za brskalnik, iOS in Android. Igra nima zaledja: spletna stran so statične datoteke z relativnimi potmi, zato deluje na GitHub Pages in Cloudflare Pages tudi v podmapi. Isti kod v aplikaciji ovije [Capacitor](https://capacitorjs.com).

## Lokalni zagon

```bash
npm start
```

Igra je na <http://127.0.0.1:4173>. Neposredno odpiranje `index.html` ne deluje, ker brskalnik modulov ne naloži iz `file://`. Za igranje in objavo na spletu `npm install` ni potreben, potreben je za teste, orodja in aplikaciji.

```bash
npm install
npm test
```

## Zgradba

| Pot | Vsebina |
| --- | --- |
| `src/game/`, `src/data/` | Pravila, stanje, shranjevanje in besede. Ta del ob prenovi ni bil spremenjen. |
| `src/main.js` | Poveže pravila, vmesnik in 3D-prizor. |
| `src/ui/` | Vmesnik, pravila igre in slikovni način za naprave brez WebGL. |
| `src/scene/` | 3D-prizor: vislice in kavboj, svetovi kategorij, predmeti, delci. |
| `assets/worlds/` | Ozadja kategorij: `L` ležeče, `P` pokončno, `-depth` globina za paralakso in prehod. |
| `assets/models/` | 3D-modeli. `hangman-lite.glb` je za telefone, `hangman.glb` za računalnike. |
| `assets/still/` | Slike korakov za naprave brez WebGL. |
| `vendor/` | three.js in vtičniki Capacitor, združeni z `npm run vendor`. |
| `sw.js`, `manifest.webmanifest` | Igranje brez povezave in namestitev s spleta. |
| `tools/`, `tools/blender/` | Izdelava grafike, ikon in paketa. |
| `android/`, `ios/` | Izvorna projekta za trgovini. |

Ob vsaki objavi, ki spremeni datoteke v `assets/` ali `vendor/`, povečaj številko `CACHE` v `sw.js`. Sicer obiskovalci dobijo stare različice iz predpomnilnika.

## Predmeti v ozadju

`src/scene/worlds.js` za vsako kategorijo določa luč, delce in plavajoče predmete. Ob vsakem predmetu so naštete besede, ki bi jih izdal. Ko je iskana ena od njih, se predmet ne prikaže.

## Objava v App Store in Google Play

Potrebuješ Node 22, za Android [Android Studio](https://developer.android.com/studio), za iOS pa Mac z Xcode 26 ali novejšim.

1. **Zamenjaj začasni ID aplikacije.** `com.example.vislice` je le začasna oznaka, Google Play je ne sprejme. Po prvi objavi ID-ja ni več mogoče spremeniti.

   ```bash
   npm run app-id -- si.mojadomena.vislice
   ```

2. **Pripravi projekta.** Ukaza sestavita mapo `www/`, jo prekopirata v projekt in ga odpreta. Ponovi ju po vsaki spremembi igre.

   ```bash
   npm run android
   ```

   ```bash
   npm run ios
   ```

3. **Podpiši in izvozi.** Android Studio: *Build → Generate Signed App Bundle* (`.aab`). Xcode: izberi svojo ekipo pod *Signing & Capabilities*, nato *Product → Archive*. Ključ za podpis shrani zunaj repozitorija.

4. **Ob vsaki novi različici** povečaj `versionCode` in `versionName` v `android/app/build.gradle` ter `CURRENT_PROJECT_VERSION` in `MARKETING_VERSION` v projektu Xcode.

Za vnos v trgovini pripravi še:

- posnetke zaslona za telefon in tablico,
- naslov strani s politiko zasebnosti (igra v aplikaciji ne zbira podatkov in ne kliče strežnikov, spletna različica pa uporablja Cloudflare Web Analytics),
- vprašalnik o starosti. Igra prikazuje risano obešanje, zato na vprašanja o risanem nasilju odgovori pritrdilno.

## Ponovna izdelava grafike

Vsi modeli in ozadja nastanejo s skriptami za Blender 5 (`pip install bpy`), brez zunanjih datotek.

```bash
python tools/blender/hangman.py build/hangman.glb
```

```bash
python tools/blender/items.py build/items
```

```bash
node tools/optimize-models.mjs build/hangman.glb build/items
```

```bash
python tools/blender/worlds.py build/plates hrana,zival,predmet,drzava,poklic,mesto LP .85 72
```

```bash
python tools/blender/plates.py build/plates assets/worlds hrana,zival,predmet,drzava,poklic,mesto
```

```bash
python tools/blender/icons.py build/hangman.glb build/icons
```

```bash
node tools/icons.mjs build/icons
```

Če se spremenijo vislice, med zagnanim `npm start` posnemi še slike korakov (potrebuje Playwright):

```bash
node tools/stills.mjs
```
