// Captures one transparent picture per step of the drawing, used where WebGL is
// not available. node tools/stills.mjs [number of mistakes]  Needs `npm start` running and Playwright with Chromium.
import { createRequire } from "node:module";
import { mkdirSync } from "node:fs";
import sharp from "sharp";

const { chromium } = createRequire(import.meta.url)("playwright");
const width = 760;
const height = 900;

mkdirSync("assets/still", { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width, height } });
await page.route("**/blank.html", (route) => route.fulfill({ contentType: "text/html", body: "<body style='margin:0'><canvas style='display:block'></canvas>" }));
await page.goto("http://127.0.0.1:4173/blank.html");
await page.evaluate(async ([w, h]) => {
  const { Stage } = await import("./src/scene/stage.js");
  const { Color } = await import("./vendor/three.js");
  const stage = new Stage(document.querySelector("canvas"), { calm: true, full: true });
  await stage.load();
  stage.resize(w, h, { x: 0, y: 0, width: w, height: h });
  stage.world = "hrana";
  stage.light("hrana", 0);
  stage.backdrop.mesh.visible = false;
  stage.motes.points.visible = false;
  window.shoot = (wrong, max) => {
    stage.setProgress(wrong, max, { instant: true });
    for (let i = 0; i < 90; i += 1) { stage.now += 1 / 30; stage.hangman.update(1 / 30, stage.now); stage.tweens.update(1 / 30); }
    return ["#000", "#fff"].map((c) => {
      stage.scene.background = new Color(c);
      stage.step(0);
      return stage.canvas.toDataURL("image/png");
    });
  };
}, [width, height]);

const counts = process.argv.slice(2).map(Number);
for (const max of counts.length ? counts : [8]) {
  for (let wrong = 1; wrong <= max; wrong += 1) {
    const [black, white] = await Promise.all((await page.evaluate(([w, m]) => window.shoot(w, m), [wrong, max])).map((url) =>
      sharp(Buffer.from(url.split(",")[1], "base64")).removeAlpha().raw().toBuffer()));
    // Coverage is what differs between the picture on black and on white.
    const out = Buffer.alloc(width * height * 4);
    for (let i = 0; i < width * height; i += 1) {
      const a = 255 - Math.max(0, Math.min(255, white[i * 3 + 1] - black[i * 3 + 1]));
      for (let c = 0; c < 3; c += 1) out[i * 4 + c] = a ? Math.min(255, (black[i * 3 + c] * 255) / a) : 0;
      out[i * 4 + 3] = a;
    }
    await sharp(out, { raw: { width, height, channels: 4 } }).webp({ quality: 84 }).toFile(`assets/still/${max}-${wrong}.webp`);
  }
}
await browser.close();
