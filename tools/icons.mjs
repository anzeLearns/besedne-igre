// Turns the artwork into category badges, PWA icons and the native icon / splash
// sets.  node tools/icons.mjs <dir>  with head.png and full.png (tools/pictures.mjs)
// and, if they changed, cat-*.png (tools/blender/icons.py)
import sharp from "sharp";
import { existsSync, mkdirSync, readdirSync, renameSync } from "node:fs";

const src = process.argv[2];
mkdirSync("assets/icons", { recursive: true });

for (const id of ["hrana", "zival", "predmet", "drzava", "poklic", "mesto", "izziv"]) {
  if (existsSync(`${src}/cat-${id}.png`)) await sharp(`${src}/cat-${id}.png`).resize(192, 192).webp({ quality: 88 }).toFile(`assets/icons/cat-${id}.webp`);
}
await sharp(`${src}/full.png`).resize({ width: 440 }).webp({ quality: 88 }).toFile("assets/icons/hero.webp");

const backdrop = (size) => Buffer.from(`
  <svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 100 100">
    <defs><radialGradient id="g" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#ffd15c"/><stop offset=".55" stop-color="#ff8a4c"/><stop offset="1" stop-color="#b13a6a"/></radialGradient></defs>
    <rect width="100" height="100" fill="url(#g)"/>
    <g fill="#fff" opacity=".13">${Array.from({ length: 12 }, (_, i) => `<path transform="rotate(${i * 30} 50 46)" d="M50 46 43-60h14z"/>`).join("")}</g>
  </svg>`);

async function icon(size, scale = 0.94) {
  const head = await sharp(`${src}/head.png`).trim().resize(Math.round(size * scale), Math.round(size * scale), { fit: "inside" }).toBuffer();
  // The bust is cut off flat, so it always has to run out of the picture.
  return sharp(backdrop(size)).composite([{ input: head, gravity: "south" }]).removeAlpha().png();
}
const save = async (size, file, scale) => (await icon(size, scale)).toFile(file);

await save(192, "assets/icons/icon-192.png");
await save(512, "assets/icons/icon-512.png");
await save(512, "assets/icons/icon-maskable-512.png", 0.8);
await save(180, "assets/icons/apple-touch-icon.png");

async function splash(width, height, file) {
  const hero = await sharp(`${src}/full.png`).resize({ height: Math.round(Math.min(width, height) * 0.5) }).toBuffer();
  await sharp({ create: { width, height, channels: 3, background: "#2a1430" } }).composite([{ input: hero, gravity: "centre" }]).png({ compressionLevel: 9, palette: true, quality: 90 }).toFile(file);
}

const ios = "ios/App/App/Assets.xcassets";
if (existsSync(ios)) {
  await save(1024, `${ios}/AppIcon.appiconset/AppIcon-512@2x.png`);
  for (const f of readdirSync(`${ios}/Splash.imageset`).filter((n) => n.endsWith(".png"))) await splash(2732, 2732, `${ios}/Splash.imageset/${f}`);
}

const res = "android/app/src/main/res";
if (existsSync(res)) {
  for (const [name, k] of Object.entries({ mdpi: 1, hdpi: 1.5, xhdpi: 2, xxhdpi: 3, xxxhdpi: 4 })) {
    const dir = `${res}/mipmap-${name}`;
    const legacy = 48 * k;
    const layer = 108 * k;
    await save(legacy, `${dir}/ic_launcher.png`);
    const round = Buffer.from(`<svg width="${legacy}" height="${legacy}"><circle cx="${legacy / 2}" cy="${legacy / 2}" r="${legacy / 2}"/></svg>`);
    await sharp(await (await icon(legacy, 0.84)).toBuffer()).ensureAlpha().composite([{ input: round, blend: "dest-in" }]).png().toFile(`${dir}/ic_launcher_round.png`);
    // Launchers show the middle two thirds of this layer.
    const head = await sharp(`${src}/head.png`).trim().resize({ width: Math.round(layer * 0.6) }).toBuffer({ resolveWithObject: true });
    await sharp({ create: { width: layer, height: layer, channels: 4, background: "#0000" } })
      .composite([{ input: head.data, left: Math.round(layer * 0.2), top: Math.round(layer * 0.87) - head.info.height }]).png().toFile(`${dir}/ic_launcher_foreground.png`);
    await sharp(backdrop(layer)).png().toFile(`${dir}/ic_launcher_background.png`);
  }
  for (const dir of readdirSync(res).filter((d) => d.startsWith("drawable"))) {
    const file = `${res}/${dir}/splash.png`;
    if (!existsSync(file)) continue;
    const { width, height } = await sharp(file).metadata();
    await splash(width, height, file + ".tmp");
    renameSync(file + ".tmp", file);
  }
}
