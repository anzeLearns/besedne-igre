// Takes the pictures of the wardrobe and the portraits of the thieves from the 3D
// models: assets/icons/items.webp, worn.webp, kavboj.webp, kavbojka.webp and cat-<thief>.webp.
// With a directory it also writes head.png and full.png there for tools/icons.mjs.
// Needs `npm start` running (another port: PORT=…) and Playwright with Chromium.
import { createRequire } from "node:module";
import sharp from "sharp";
import { BOSSES } from "../src/data/bosses.js";
import { CELL, ORDER } from "../src/ui/wardrobe.js";

const { chromium } = createRequire(import.meta.url)("playwright");
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage({ viewport: { width: 780, height: 780 } });
await page.route("**/blank.html", (route) => route.fulfill({ contentType: "text/html", body: "<body style='margin:0'><canvas style='display:block'></canvas>" }));
await page.goto(`http://127.0.0.1:${process.env.PORT || 4173}/blank.html`);
await page.evaluate(async () => {
  const { Stage } = await import("./src/scene/stage.js");
  const { Hangman } = await import("./src/scene/hangman.js");
  const { prepareMaterials } = await import("./src/scene/look.js");
  const { Box3, Color, GLTFLoader, Group, MeshoptDecoder, PerspectiveCamera, Vector3 } = await import("./vendor/three.js");
  const stage = new Stage(document.querySelector("canvas"), { calm: true, full: true });
  await stage.load();
  await stage.clothes;
  for (const id of ["groga", "nace", "zala"]) await stage.loadBoss(id);
  stage.resize(780, 780, { x: 0, y: 0, width: 780, height: 780 });
  stage.world = "hrana";
  stage.light("hrana", 0);
  for (const node of [stage.backdrop.mesh, stage.motes.points, stage.floor]) node.visible = false;
  stage.group.scale.setScalar(1);
  stage.group.position.setScalar(0);
  stage.placeLights();
  // Kavbojka: her parts in the places of his, with the things that only she can find.
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const load = async (name) => {
    const { scene } = await loader.loadAsync(`./assets/models/${name}.glb?pictures`);
    prepareMaterials(scene, false);
    return scene;
  };
  const [body, hers, clothes, fresh] = await Promise.all(["hangman", "heroine", "wardrobe", "wardrobe-new"].map(load));
  const swap = (scene, node) => {
    const old = scene.children.find((child) => child.name === node.name);
    if (old) scene.remove(old);
    scene.add(node);
  };
  for (const node of [...hers.children]) swap(node.name === "fist" ? clothes : body, node);
  for (const node of [...fresh.children]) swap(clothes, node);
  const he = stage.hangman;
  const she = new Hangman(body, { tweens: stage.tweens, fx: stage.fx, calm: true });
  stage.group.add(she.root);
  she.addWardrobe(clothes);
  let h = he;
  const { ORDER } = await import("./src/ui/wardrobe.js");
  // The first 38 pictures show him, those after them her.
  const choose = (key) => {
    h = stage.hangman = ORDER.indexOf(key) < 38 ? he : she;
    he.root.visible = h === he;
    she.root.visible = h === she;
  };
  const place = (slot) => (slot === "hair" ? "moustache" : slot);
  const camera = new PerspectiveCamera(12, 1, 1, 80);
  const shoot = (width, height, centre, high, az = 0, el = 0) => {
    stage.renderer.setSize(width, height, false);
    camera.aspect = width / height;
    const distance = high / 2 / Math.tan((camera.fov * Math.PI) / 360);
    camera.position.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(distance).add(centre);
    camera.lookAt(centre);
    camera.updateProjectionMatrix();
    return ["#000", "#fff"].map((c) => {
      stage.scene.background = new Color(c);
      stage.renderer.shadowMap.needsUpdate = true;
      stage.renderer.render(stage.scene, camera);
      return stage.canvas.toDataURL("image/png");
    });
  };
  const own = (slot) => h.nodes[slot === "weapon" ? "armLoR" : place(slot)].children.filter((child) => !Object.values(h.items).includes(child));
  const turned = { fraca: 1.1, zlica: 0.9, banana: 1.1, zlati: 1.1, kij: 1.1, ponev: 1.1, marela: 1.1 };
  window.alone = (key) => {
    choose(key);
    const [slot, id] = key.split("_");
    h.root.visible = false;
    const holder = new Group();
    const nodes = h.items[key] ? [h.items[key]] : own(slot);
    nodes.forEach((node) => holder.add(node.clone()));
    holder.traverse((node) => (node.visible = true));
    // Flat on the page, and the long ones across it.
    holder.rotation.z = turned[id] || 0;
    stage.group.add(holder);
    const box = new Box3().setFromObject(holder, true);
    const size = box.getSize(new Vector3());
    const pictures = shoot(780, 600, box.getCenter(new Vector3()), Math.max(size.y + size.z * 0.15, size.x / 1.3) * 1.12, { hat: 0.12, hair: 0.42 }[slot] || 0, { hat: 0.1, hair: 0.06 }[slot] || 0);
    holder.removeFromParent();
    return pictures;
  };
  window.worn = (key) => {
    choose(key);
    const [slot, id] = key.split("_");
    stage.pose(true);
    stage.group.scale.setScalar(1);
    stage.group.position.setScalar(0);
    h.dress(id ? { [slot]: id } : {});
    // Her hair, and things for the hand that the game does not know yet.
    if (slot === "hair" && id) {
      own(slot).forEach((child) => (child.visible = false));
      h.nodes.moustache.add(h.items[key]);
    }
    if (["ponev", "marela"].includes(id) && !h.held) {
      h.nodes.armLoL.children.forEach((child) => (child.visible = false));
      h.nodes.armLoL.add(h.items.fist, h.items[key]);
      h.held = [0.35, 0.79];
    }
    h.look.x = 0;
    h.look.y = 0;
    h.blink = 9;
    for (let i = 0; i < 60; i += 1) h.update(1 / 60, 1);
    if (h === she) h.nodes.moustache.rotation.z = 0;
    const head = h.nodes.head.getWorldPosition(new Vector3());
    return shoot(560, 560, head.add(new Vector3(0, slot === "hat" ? 0.75 : slot === "scarf" ? -0.2 : slot === "weapon" ? -0.3 : slot === "hair" ? 0.22 : 0.35, 0)), slot === "hat" ? 2.9 : slot === "weapon" ? 3.6 : slot === "hair" ? 2.7 : 2.3, 0.12, 0.02);
  };
  window.hero = (bust) => {
    window.worn("hat_");
    const at = h.nodes.head.getWorldPosition(new Vector3());
    return bust ? shoot(1024, 1024, at.add(new Vector3(0, 0.5, 0)), 2.75, -0.17, 0.03) : shoot(1100, 1300, at.add(new Vector3(0, 0.02, 0)), 3.7, -0.16, 0.03);
  };
  window.face = (who) => {
    window.worn(who === "kavboj" ? "hat_" : "hat_ona");
    return shoot(560, 560, h.nodes.head.getWorldPosition(new Vector3()).add(new Vector3(0, 0.52, 0)), 2.15, 0.12, 0.02);
  };
  window.portrait = (id) => {
    he.root.visible = she.root.visible = false;
    stage.fighting = true;
    const boss = stage.bosses[id];
    boss.enter({ instant: true });
    boss.pet.visible = false;
    for (let i = 0; i < 60; i += 1) boss.update(1 / 60, 1, { x: 1.2, y: 0 });
    const [up, high] = { groga: [0.86, 2.75], nace: [0.42, 2.3], zala: [0.45, 2.3] }[id];
    const pictures = shoot(560, 560, boss.nodes.head.getWorldPosition(new Vector3()).add(new Vector3(0, up, 0)), high);
    boss.leave();
    return pictures;
  };
});

// Coverage is what differs between the picture on black and on white.
async function cut([a, b], width, height) {
  const [black, white] = await Promise.all([a, b].map((url) => sharp(Buffer.from(url.split(",")[1], "base64")).removeAlpha().raw().toBuffer({ resolveWithObject: true })));
  const { info } = black;
  const out = Buffer.alloc(info.width * info.height * 4);
  for (let i = 0; i < info.width * info.height; i += 1) {
    const alpha = 255 - Math.max(0, Math.min(255, white.data[i * 3 + 1] - black.data[i * 3 + 1]));
    for (let c = 0; c < 3; c += 1) out[i * 4 + c] = alpha ? Math.min(255, (black.data[i * 3 + c] * 255) / alpha) : 0;
    out[i * 4 + 3] = alpha;
  }
  return sharp(out, { raw: { width: info.width, height: info.height, channels: 4 } }).resize(width, height).png().toBuffer();
}

async function atlas(kind, width, height, file) {
  const cells = [];
  for (const [i, key] of ORDER.entries()) {
    const input = await cut(await page.evaluate(([k, name]) => window[k](name), [kind, key]), width, height);
    cells.push({ input, left: (i % CELL.columns) * width, top: Math.floor(i / CELL.columns) * height });
  }
  await sharp({ create: { width: width * CELL.columns, height: height * CELL.rows, channels: 4, background: "#0000" } }).composite(cells).webp({ quality: 84 }).toFile(file);
}
await atlas("alone", CELL.width, CELL.height, "assets/icons/items.webp");
await atlas("worn", 224, 224, "assets/icons/worn.webp");

const dir = process.argv[2];
if (dir) {
  await sharp(await cut(await page.evaluate(() => window.hero(true)), 1024, 1024)).toFile(`${dir}/head.png`);
  await sharp(await cut(await page.evaluate(() => window.hero(false)), 1100, 1300)).toFile(`${dir}/full.png`);
}

const round = (inner) => Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192">${inner}</svg>`);
for (const who of ["kavboj", "kavbojka"]) {
  await sharp(await cut(await page.evaluate((name) => window.face(name), who), 192, 192))
    .composite([{ input: round('<circle cx="96" cy="96" r="95"/>'), blend: "dest-in" }]).png().toBuffer()
    .then((face) => sharp(face).resize(128, 128).webp({ quality: 90 }).toFile(`assets/icons/${who}.webp`));
}
const COLOURS = { groga: ["#8f3a10", "#ffb02e", "#a8305a"], nace: ["#6d4712", "#e8b04a", "#1f6f66"], zala: ["#7d1730", "#e2415a", "#3f76b8"] };
for (const id of Object.keys(BOSSES)) {
  const [edge, ring, back] = COLOURS[id];
  const face = await sharp(await cut(await page.evaluate((name) => window.portrait(name), id), 192, 192))
    .composite([{ input: round('<circle cx="96" cy="96" r="86"/>'), blend: "dest-in" }]).png().toBuffer();
  await sharp(round(`<circle cx="96" cy="99" r="93" fill="${edge}"/><circle cx="96" cy="94" r="93" fill="${ring}"/><circle cx="96" cy="94" r="84" fill="${back}"/>`))
    .composite([{ input: face, top: 0, left: 0 }]).webp({ quality: 88 }).toFile(`assets/icons/cat-${id}.webp`);
}
await browser.close();
