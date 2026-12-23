import { asset } from "../assets.js";
import {
  BackSide, Box3, BoxGeometry, Color, DirectionalLight, Group, HemisphereLight, Mesh, MeshBasicMaterial, NeutralToneMapping, PCFShadowMap,
  PerspectiveCamera, PlaneGeometry, PMREMGenerator, Raycaster, Scene, ShaderMaterial, ShadowMaterial, SphereGeometry, Vector2,
  Vector3, WebGLRenderer, WebGLRenderTarget, GLTFLoader, MeshoptDecoder
} from "../../vendor/three.js";
import { Backdrop, loadPlate } from "./backdrop.js";
import { Chest } from "./chest.js";
import { Effects, Motes } from "./effects.js";
import { Hangman, PART_ORDER, partsFor } from "./hangman.js";
import { prepareInk, prepareMaterials } from "./look.js";
import { THIEVES } from "./thieves.js";
import { letterTile } from "./tiles.js";
import { Tweens, clamp, damp, ease } from "./tween.js";
import { CAMERA, PLATES, WORLDS, pickItems } from "./worlds.js";

const FIGHT_PARTS = new Set(PART_ORDER.filter((part) => part !== "face"));
const FADE = 1.25;
// What has to fit into the free area: from `left` to `right` and `low` to `low + height`.
// `room` is the width that is kept free, with a column of items on each side.
const FRAMES = {
  gallows: { left: -1.85, right: 1.95, low: 0, height: 5.32, room: 5.0 },
  fight: { left: -1.85, right: 3.6, low: 0, height: 6.45, room: 5.7 },
  wardrobe: { left: -0.98, right: 1.32, low: 0, height: 3.75, room: 2.7 }
};
const PAN = 0.22;
// More pixels than this cost time and show nothing: the picture is soft and all text is drawn by the browser.
const PIXELS = 2.3e6;
const WEAK_PIXELS = 0.32e6; // without a graphics card
const SHORTEST = 9.5; // ms between two pictures; screens with 120 or more a second get every other one
const RESTING = 30; // the same while nobody plays and only the gentle swaying is left
const PATIENCE = 10000; // ms without a touch, a key or an animation until then
const QUIET = 900; // ms after a move during which nothing heavy may happen

const idle = () => new Promise((resolve) => (window.requestIdleCallback ? requestIdleCallback(resolve, { timeout: 400 }) : setTimeout(resolve, 60)));

const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

function sunPosition({ az, el }) {
  const a = (az * Math.PI) / 180;
  const e = (el * Math.PI) / 180;
  return new Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
}

export class Stage {
  constructor(canvas, { lite = false, calm = false, full = false } = {}) {
    this.canvas = canvas;
    this.calm = calm;
    // Nothing shines through the picture, and an opaque one is less work for the browser.
    const context = full ? undefined : canvas.getContext("webgl2", { alpha: false, antialias: true, powerPreference: "high-performance" });
    this.renderer = new WebGLRenderer({ canvas, context, antialias: true, powerPreference: "high-performance" });
    this.renderer.toneMapping = NeutralToneMapping;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = PCFShadowMap;
    // The browser draws without a graphics card when it is switched off or not supported.
    const gl = this.renderer.getContext();
    const card = gl.getExtension("WEBGL_debug_renderer_info");
    this.weak = !full && /swiftshader|llvmpipe|software|basic render/i.test(card ? gl.getParameter(card.UNMASKED_RENDERER_WEBGL) : "");
    this.lite = lite || this.weak;
    this.quality = 1; // lowered by tune()
    this.hangmanThere = new Promise((resolve) => (this.arrived = resolve));
    this.lit = new Promise((resolve) => (this.lightsOn = resolve));
    this.pause = this.pause.bind(this);
    this.renderer.shadowMap.autoUpdate = false;

    this.scene = new Scene();
    this.camera = new PerspectiveCamera();
    this.camera.matrixAutoUpdate = true;
    this.tweens = new Tweens();
    this.backdrop = new Backdrop();
    this.scene.add(this.backdrop.mesh);

    this.sun = new DirectionalLight("#fff", 3);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.setScalar(this.lite ? 768 : 1536);
    this.sun.shadow.bias = -0.0006;
    this.sun.shadow.normalBias = 0.02;
    this.sun.shadow.radius = 5;
    this.rim = new DirectionalLight("#fff", 2);
    this.fill = new HemisphereLight("#fff", "#888", 0.35);
    this.scene.add(this.sun, this.sun.target, this.rim, this.rim.target, this.fill);

    this.floor = new Mesh(new PlaneGeometry(1, 1), new ShadowMaterial({ opacity: 0.42, color: "#0b0714" }));
    this.floor.rotation.x = -Math.PI / 2;
    this.floor.receiveShadow = true;
    this.floor.renderOrder = -5;
    this.scene.add(this.floor);

    this.group = new Group();
    this.itemGroup = new Group();
    this.group.add(this.itemGroup);
    this.scene.add(this.group);
    this.fx = new Effects(this.scene, calm);
    this.motes = new Motes(this.scene);

    this.pmrem = new PMREMGenerator(this.renderer);
    this.envs = new Map();
    this.itemSets = new Map();
    this.items = [];
    this.files = new Map();
    this.bosses = {};
    this.world = null;
    this.rect = null;
    this.frameName = "gallows";
    this.box = { ...FRAMES.gallows };
    this.outfit = {};
    this.pan = { x: 0, y: 0, tx: 0, ty: 0 };
    this.now = 0;
    this.last = 0;
    this.frame = this.frame.bind(this);
    this.raycaster = new Raycaster();

    window.addEventListener("pointermove", (e) => {
      this.pan.tx = (e.clientX / window.innerWidth) * 2 - 1;
      this.pan.ty = (e.clientY / window.innerHeight) * 2 - 1;
    }, { passive: true });
    for (const type of ["pointermove", "pointerdown", "keydown"]) window.addEventListener(type, () => (this.touched = performance.now()), { passive: true });
    for (const type of ["pointerdown", "keydown"]) window.addEventListener(type, () => (this.moved = performance.now()), { passive: true });
    document.addEventListener("visibilitychange", () => this.run(!document.hidden));
    canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); this.run(false); });
    canvas.addEventListener("webglcontextrestored", () => this.run(true));
  }

  async load() {
    this.clothes = this.character("wardrobe").then(({ scene }) => this.loadWardrobe(scene));
    this.moreClothes = this.clothes.then(() => this.character("wardrobe-new")).then(({ scene }) => this.loadWardrobe(scene));
    for (const some of [this.clothes, this.moreClothes]) some.catch(() => {}); // they then wear their own
    const file = await this.character("hangman");
    this.hangman = new Hangman(file.scene, { lite: this.lite, tweens: this.tweens, fx: this.fx, calm: this.calm });
    this.group.add(this.hangman.root);
    if (this.world) {
      this.hangman.setTufts(WORLDS[this.world].tufts);
      this.hangman.paint.towards(this.world)(1);
    }
    this.arrived();
    if (this.outfit.who === "kavbojka") await this.loadHeroine();
    this.hangman.dress(this.outfit);
    // The shaders depend on the lights and the reflections, so those have to be there first.
    await Promise.race([this.lit, new Promise((resolve) => setTimeout(resolve, 5000))]);
    this.warmUp();
    if (this.posing) this.pose(true);
    else if (this.progress) this.setProgress(...this.progress, { instant: true });
    // Nobody waits for clothes that he does not wear.
    for (const some of [this.clothes, this.moreClothes]) {
      const missing = ([slot, id]) => slot !== "who" && id && !this.hangman.items?.[`${slot}_${id}`];
      if (Object.entries(this.outfit).some(missing)) await some;
    }
  }

  // Without a graphics card every triangle counts, so there are lighter versions.
  character(name) {
    const usual = () => this.model(name);
    return this.weak ? this.model(`${name}-low`).catch(usual) : usual();
  }

  // Fetched at once, but unpacked only when nobody is in the middle of a move.
  async model(name) {
    const url = asset(`models/${name}.glb`);
    const file = await fetch(url);
    if (!file.ok) throw new Error(`${url}: ${file.status}`);
    const data = await file.arrayBuffer();
    await this.pause();
    return gltf.parseAsync(data, "");
  }

  // She is fetched when somebody opens the wardrobe, or at the start when she is playing.
  loadHeroine() {
    return this.once("kavbojka", () => this.character("heroine"), async (scene) => {
      prepareMaterials(scene, this.lite);
      await prepareInk(scene.children.filter(({ name }) => !/^(eye|pupil|lid|ko)/.test(name)), this.lite ? 0.02 : 0.017, this.pause);
      await this.hangmanThere;
      await this.prepare(scene);
      this.hangman.addFigure("kavbojka", scene);
    });
  }

  async loadWardrobe(scene) {
    prepareMaterials(scene, this.lite);
    await prepareInk(scene.children, this.lite ? 0.02 : 0.017, this.pause);
    await this.hangmanThere;
    await this.prepare(scene);
    scene.items = [...scene.children];
    this.hangman.addWardrobe(scene);
    for (const item of scene.items) {
      const { name } = item;
      const slot = name.split("_")[0];
      if (!["hat", "moustache", "hair"].includes(slot)) continue;
      await this.pause();
      this.hangman.outline(slot === "hair" ? "moustache" : slot, item);
    }
    if (this.posing) this.pose(true);
  }

  // Each thief is fetched while the word before the fight is played, and so is the chest.
  loadBoss(id) {
    return this.once(id, () => this.character(id), async (scene) => {
      await prepareInk(THIEVES[id].inked(scene), THIEVES[id].ink(this.lite), this.pause);
      const boss = new THIEVES[id](scene, this.options());
      boss.parts.add(...(this.samples ||= [letterTile("A")])); // for the loot that flies about
      await this.prepare(boss.parts);
      boss.parts.remove(...this.samples);
      this.bosses[id] = boss;
      this.group.add(boss.parts);
    });
  }

  loadChest(slot) {
    return this.once(slot, () => this.model(`chest-${slot}`), async (scene) => {
      await prepareInk(scene.children.filter(({ name }) => name !== "loot"), 0.014, this.pause);
      this.chest ||= new Chest(this.options());
      this.chest.add(slot, scene);
      if (this.size) this.chest.resize(this.size.width, this.size.height);
      await this.prepare(this.chest.scene, this.chest.scene);
    });
  }

  options() {
    return { lite: this.lite, tweens: this.tweens, fx: this.fx, calm: this.calm };
  }

  once(name, load, use) {
    if (!this.files.has(name)) {
      const file = load().then(async ({ scene }) => {
        await this.pause();
        await use(scene);
      });
      file.catch(() => this.files.delete(name));
      this.files.set(name, file);
    }
    return this.files.get(name);
  }

  // Waits for a moment in which nothing moves and nobody plays. Decoding a model or
  // compiling its shader takes a phone a tenth of a second, and that would show.
  async pause() {
    const late = performance.now() + 15000;
    for (;;) {
      if (this.hurry) return new Promise((resolve) => setTimeout(resolve));
      await idle();
      if (!this.running || this.calmNow() || performance.now() > late) return null;
      await new Promise((resolve) => setTimeout(resolve, 100));
    }
  }

  calmNow() {
    return !this.tweens.list.length && performance.now() - (this.moved || 0) > QUIET;
  }

  // Somebody waits for this, so it may not wait for a quiet moment.
  async hurried(work) {
    this.hurry = (this.hurry || 0) + 1;
    try {
      return await work;
    } finally {
      this.hurry -= 1;
    }
  }

  // Draw every part once behind the loading screen. Otherwise the first drop of
  // each part would stall while its shader compiles and its mesh is uploaded.
  warmUp() {
    const hidden = [];
    const empty = [];
    this.scene.traverse((node) => {
      if (node.isInstancedMesh && !node.count) {
        node.count = 1;
        empty.push(node);
      }
      if (node.visible || node === this.backdrop.mesh) return;
      node.visible = true;
      hidden.push(node);
    });
    const frustum = [];
    this.scene.traverse((node) => {
      if (!node.isMesh || !node.frustumCulled) return;
      node.frustumCulled = false;
      frustum.push(node);
    });
    // Twice, because the first shadow is drawn before the lights are counted, with another shader.
    for (let i = 0; i < 2; i += 1) {
      this.renderer.shadowMap.needsUpdate = true;
      this.renderer.render(this.scene, this.camera);
    }
    hidden.forEach((node) => (node.visible = false));
    empty.forEach((node) => (node.count = 0));
    frustum.forEach((node) => (node.frustumCulled = true));
  }

  // The same for things that arrive during the game: the shaders are compiled in
  // the background and the meshes go to the graphics card a few at a time.
  async prepare(root, scene = this.scene) {
    const { renderer } = this;
    // One material at a time: all shaders of a thief at once would take too long.
    const materials = new Map();
    root.traverse((node) => node.isMesh && !materials.has(node.material) && materials.set(node.material, node));
    for (const node of materials.values()) {
      await this.pause();
      const alone = node.clone(false); // without what hangs on it
      await renderer.compileAsync(alone, this.camera, scene).catch(() => {});
    }
    this.dock ||= { target: new WebGLRenderTarget(1, 1), scene: new Scene(), material: new MeshBasicMaterial() };
    const { dock } = this;
    const shapes = new Set();
    root.traverse((node) => node.isMesh && !node.isInstancedMesh && shapes.add(node.geometry));
    const list = [...shapes];
    while (list.length) {
      await this.pause();
      for (let corners = 0; list.length && corners < (this.lite ? 24000 : 60000);) {
        const geometry = list.pop();
        corners += geometry.index?.count || 0;
        const mesh = new Mesh(geometry, dock.material);
        mesh.frustumCulled = false;
        dock.scene.add(mesh);
      }
      renderer.setRenderTarget(dock.target);
      renderer.render(dock.scene, this.camera);
      renderer.setRenderTarget(null);
      dock.scene.clear();
    }
  }

  run(on) {
    if (on === this.running) return;
    this.running = on;
    if (on) {
      this.last = performance.now();
      this.raf = requestAnimationFrame(this.frame);
    } else {
      cancelAnimationFrame(this.raf);
    }
  }

  // ------------------------------------------------------------ layout
  // `rect` is the free area of the interface, in CSS pixels, where the gallows go.
  // The view glides to another frame, for example when a thief needs his place.
  setFrame(name, seconds = 0.9) {
    if (this.frameName === name) return;
    this.frameName = name;
    this.tweens.clear("frame");
    const from = { ...this.box };
    const fit = (t) => {
      for (const key of Object.keys(from)) this.box[key] = from[key] + (FRAMES[name][key] - from[key]) * t;
      if (this.rect) this.fitTo(this.size.width, this.size.height, this.rect);
    };
    if (!seconds) fit(1);
    else this.tweens.add({ tag: "frame", duration: seconds, fn: (t) => fit(ease.inOut(t)) });
  }

  // The same window, another free area: the camera glides there.
  glide(rect, seconds = 0.8) {
    if (!this.rect) return;
    const from = { ...this.rect };
    this.tweens.clear("glide");
    this.tweens.add({ tag: "glide", duration: seconds, fn: (t) => {
      const k = ease.inOut(t);
      const at = Object.fromEntries(["x", "y", "width", "height"].map((key) => [key, from[key] + (rect[key] - from[key]) * k]));
      this.fitTo(this.size.width, this.size.height, at);
    } });
  }

  resize(width, height, rect) {
    this.tweens.clear("glide");
    this.fitTo(width, height, rect);
  }

  fitTo(width, height, rect) {
    const orientation = width / height < 0.86 ? "P" : "L";
    const changed = orientation !== this.orientation;
    this.orientation = orientation;
    this.size = { width, height };
    this.rect = rect;
    // Setting the size throws the drawing buffer away, even if nothing changed.
    const most = this.weak ? WEAK_PIXELS : PIXELS;
    // Above 1.5 a phone screen shows no difference, but draws almost twice the pixels.
    this.ratio = Math.min(window.devicePixelRatio || 1, this.lite ? 1.5 : 2, Math.sqrt(most / (width * height))) * this.quality;
    const buffer = `${width}x${height}@${this.ratio}`;
    if (this.buffer !== buffer) {
      this.buffer = buffer;
      this.renderer.setPixelRatio(this.ratio);
      this.renderer.setSize(width, height, false);
    }
    this.motes.uniforms.px.value = 0;

    const plate = PLATES[orientation];
    const margin = PAN * 0.9;
    const pw = plate.x1 - plate.x0 - margin * 2;
    const ph = plate.y1 - plate.y0 - margin;
    const px = Math.max(width / pw, height / ph);
    const { box } = this;
    const centre = (box.left + box.right) / 2;
    const fit = Math.min((rect.height * 0.9) / (box.height * px), rect.width / (box.room * px));
    const footX = rect.x + rect.width / 2;
    const footY = rect.y + rect.height * 0.93 + box.low * fit * px;
    const viewW = width / px;
    const viewH = height / px;
    const left = clamp(centre - footX / px, plate.x0 + margin, plate.x1 - margin - viewW);
    const top = clamp(footY / px, plate.y0 + viewH + margin * 0.5, plate.y1 - margin * 0.5);
    this.view = { left, right: left + viewW, top, bottom: top - viewH, plate, px };

    // Stand on the ground exactly where the free area wants the feet.
    const y = Math.min(top - footY / px, CAMERA.height - 0.9);
    const depth = (CAMERA.height * CAMERA.distance) / (CAMERA.height - y);
    const persp = CAMERA.distance / depth;
    const scale = fit / persp;
    this.group.scale.setScalar(scale);
    this.group.position.set((left + footX / px) / persp - centre * scale, 0, CAMERA.distance - depth);
    // Only as much ground as the shadows can reach.
    this.floor.scale.set(24 * scale, 15 * scale, 1);
    this.floor.position.set(this.group.position.x + 0.5 * scale, 0, this.group.position.z - 3.5 * scale);
    this.fx.scale = scale;
    this.unitPx = px * fit;

    const u = this.backdrop.uniforms;
    const W = plate.x1 - plate.x0;
    const H = plate.y1 - plate.y0;
    u.crop.value.set((left - plate.x0) / W, (this.view.bottom - plate.y0) / H, viewW / W, viewH / H);
    this.motes.uniforms.px.value = (height * this.ratio * CAMERA.distance) / viewH;

    const reach = 5.5 * scale;
    const cam = this.sun.shadow.camera;
    Object.assign(cam, { left: -reach, right: reach, top: reach, bottom: -reach, near: 1, far: 40 });
    cam.updateProjectionMatrix();
    this.placeLights();
    this.layoutItems();
    this.chest?.resize(width, height);

    if (changed && this.world) loadPlate(this.world, orientation).then((p) => this.orientation === orientation && this.backdrop.show(p)).catch(() => {});
  }

  updateCamera() {
    const v = this.view;
    if (!v) return;
    const k = this.calm ? 0 : PAN;
    const h = this.hangman?.shake || 0;
    const jolt = this.calm ? 0 : h * h * 0.04;
    const dx = this.pan.x * k + Math.sin(this.now * 0.23) * 0.05 * (this.calm ? 0 : 1);
    const dy = -this.pan.y * k * 0.35 + Math.sin(this.now * 0.31) * 0.02 * (this.calm ? 0 : 1);
    const sx = Math.sin(this.now * 37) * jolt;
    const sy = Math.cos(this.now * 31) * jolt;
    this.camera.position.set(dx, CAMERA.height + dy, CAMERA.distance);
    const near = 1;
    const s = near / CAMERA.distance;
    this.camera.projectionMatrix.makePerspective(
      (v.left + sx - dx) * s, (v.right + sx - dx) * s, (v.top + sy - CAMERA.height - dy) * s, (v.bottom + sy - CAMERA.height - dy) * s, near, 60
    );
    this.camera.projectionMatrixInverse.copy(this.camera.projectionMatrix).invert();
    const u = this.backdrop.uniforms;
    const W = v.plate.x1 - v.plate.x0;
    const H = v.plate.y1 - v.plate.y0;
    u.shift.value.set(dx / W, dy / H);
    u.crop.value.x = (v.left + sx - v.plate.x0) / W;
    u.crop.value.y = (v.bottom + sy - v.plate.y0) / H;
  }

  // ------------------------------------------------------------ worlds
  environment(id) {
    if (this.envs.has(id)) return this.envs.get(id);
    const { env, sun, rim } = WORLDS[id];
    const scene = new Scene();
    const sky = new Mesh(new SphereGeometry(20, 48, 24), new ShaderMaterial({
      side: BackSide,
      uniforms: { a: { value: new Color(env.top) }, b: { value: new Color(env.horizon) }, c: { value: new Color(env.ground) } },
      vertexShader: "varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: "uniform vec3 a, b, c; varying vec3 p; void main(){ gl_FragColor = vec4(p.y > 0.0 ? mix(b, a, smoothstep(0.0, 0.7, p.y)) : mix(b, c, smoothstep(0.0, 0.25, -p.y)), 1.0); }"
    }));
    scene.add(sky);
    const card = (color, power, direction, w, h) => {
      const mesh = new Mesh(new BoxGeometry(w, h, 0.1), new MeshBasicMaterial({ color: new Color(color).multiplyScalar(power) }));
      mesh.position.copy(direction).multiplyScalar(11);
      mesh.lookAt(0, 0, 0);
      scene.add(mesh);
    };
    card(sun.color, 7, sunPosition(sun), 6, 6);
    card(rim.color, 4, new Vector3(0.75, 0.35, -0.55).normalize(), 3, 9);
    card("#ffffff", 1.6, new Vector3(0.6, 0.25, 0.8).normalize(), 5, 7);
    const target = this.pmrem.fromScene(scene, 0.02, 0.1, 100, { size: this.lite ? 64 : 128 }).texture;
    this.envs.set(id, target);
    return target;
  }

  placeLights() {
    if (!this.world || !this.group) return;
    const w = WORLDS[this.world];
    const mid = new Vector3(0.3, 1.8, 0).multiplyScalar(this.group.scale.x).add(this.group.position);
    this.sun.target.position.copy(mid);
    this.sun.position.copy(sunPosition(w.sun)).multiplyScalar(18).add(mid);
    this.rim.target.position.copy(mid);
    this.rim.position.set(w.sun.az < 0 ? 9 : -9, 6, -9).add(mid);
    this.sun.target.updateMatrixWorld();
    this.rim.target.updateMatrixWorld();
  }

  light(id, seconds) {
    const w = WORLDS[id];
    const from = {
      sun: this.sun.color.clone(), sp: this.sun.intensity, rim: this.rim.color.clone(), rp: this.rim.intensity,
      ex: this.renderer.toneMappingExposure, sky: this.fill.color.clone(), low: this.fill.groundColor.clone(), dir: this.sun.position.clone()
    };
    this.placeLights();
    const dir = this.sun.position.clone();
    const paint = this.hangman?.paint.towards(id);
    const to = { sun: new Color(w.sun.color), rim: new Color(w.rim.color), sky: new Color(w.env.top), low: new Color(w.env.ground) };
    let swapped = false;
    const apply = (t) => {
      paint?.(t);
      this.sun.color.lerpColors(from.sun, to.sun, t);
      this.sun.intensity = from.sp + (w.sun.power - from.sp) * t;
      this.sun.position.lerpVectors(from.dir, dir, t);
      this.rim.color.lerpColors(from.rim, to.rim, t);
      this.rim.intensity = from.rp + (w.rim.power - from.rp) * t;
      this.fill.color.lerpColors(from.sky, to.sky, t);
      this.fill.groundColor.lerpColors(from.low, to.low, t);
      this.fx.light(this.sun.color, this.sun.intensity, this.fill.color, w.env.power);
      this.renderer.toneMappingExposure = from.ex + (w.exposure - from.ex) * t;
      const dip = seconds ? Math.abs(t * 2 - 1) : 1;
      this.scene.environmentIntensity = w.env.power * (0.55 + 0.45 * dip);
      this.motes.uniforms.fade.value = dip;
      if (!swapped && t >= 0.5) {
        swapped = true;
        this.scene.environment = this.environment(id);
        this.motes.set(w.particles);
        this.hangman?.setTufts(w.tufts);
      }
    };
    this.lightsOn();
    if (!seconds) return apply(1);
    this.tweens.finish("light");
    this.tweens.add({ tag: "light", duration: seconds, fn: apply });
  }

  async setWorld(id, answer) {
    if (this.world === id) {
      this.setItems(id, answer);
      return;
    }
    const first = !this.world;
    this.world = id;
    this.clearItems();
    const plate = await loadPlate(id, this.orientation || "L");
    if (this.world !== id) return;
    if (first) this.backdrop.show(plate);
    else this.backdrop.fadeTo(plate, this.tweens, FADE);
    this.light(id, first ? 0 : FADE);
    this.setItems(id, answer, first ? 0.2 : FADE * 0.55);
  }

  // Everything a world needs, prepared one piece at a time between frames so
  // that nothing is left to do during the change itself.
  preload(ids) {
    this.queue = (this.queue || Promise.resolve()).then(async () => {
      for (const id of ids) {
        try {
          await this.pause();
          const plate = await loadPlate(id, this.orientation || "L");
          for (const texture of [plate.color, plate.depth]) {
            await this.pause();
            this.renderer.initTexture(texture);
          }
          await this.pause();
          this.environment(id);
          const set = await this.loadItems(id);
          if (this.ready?.has(id)) continue;
          (this.ready ||= new Set()).add(id);
          for (const item of Object.values(set)) await this.prepare(item);
        } catch (error) {
          // Tried again when the world is shown.
        }
      }
    });
  }

  // ------------------------------------------------------------ category items
  loadItems(id) {
    if (!Object.keys(WORLDS[id].items).length) return Promise.resolve({});
    if (!this.itemSets.has(id)) {
      const promise = gltf.loadAsync(asset(`models/items-${id}.glb`)).then(({ scene }) => {
        prepareMaterials(scene, this.lite);
        return Object.fromEntries([...scene.children].map((child) => {
          // Every item fills the same space, whatever its proportions.
          const size = new Box3().setFromObject(child).getSize(new Vector3());
          child.scale.setScalar(1.12 / Math.max(size.x, size.y * 0.95, size.z * 0.9));
          child.traverse((n) => (n.castShadow = false));
          return [child.name, child];
        }));
      });
      promise.catch(() => this.itemSets.delete(id));
      this.itemSets.set(id, promise);
    }
    return this.itemSets.get(id);
  }

  clearItems() {
    this.itemToken = {};
    for (const item of this.items) {
      item.leaving = true;
      const from = item.pop;
      this.tweens.add({
        duration: 0.35,
        fn: (t) => (item.pop = from * (1 - ease.inOut(t))),
        done: () => {
          this.itemGroup.remove(item.node);
          this.items = this.items.filter((other) => other !== item);
        }
      });
    }
  }

  async setItems(id, answer, delay = 0) {
    this.clearItems();
    const token = this.itemToken;
    const set = await this.loadItems(id);
    if (this.itemToken !== token) return;
    pickItems(id, answer, 6).forEach((name, i) => {
      const node = new Group();
      const model = set[name].clone();
      node.add(model);
      this.itemGroup.add(node);
      const item = { node, model, name, index: i, pop: 0, spin: 0, phase: Math.random() * 6, turn: Math.random() < 0.5 ? -1 : 1 };
      this.items.push(item);
      this.tweens.add({ delay: delay + 0.13 * i, duration: 0.65, fn: (t) => (item.pop = Math.max(0, ease.back(t))) });
    });
    this.layoutItems();
  }

  // Items keep to the sides of the gallows; wider screens get wider columns.
  layoutItems() {
    if (!this.rect || !this.unitPx) return;
    const half = this.rect.width / 2 / this.unitPx;
    const centre = (this.box.left + this.box.right) / 2;
    const roomy = half > 3.1;
    const size = roomy ? 1.05 : clamp(half - 1.6, 0.7, 0.92);
    const edge = Math.max(half - size * 0.6, 1.85);
    const slots = roomy
      ? [[-Math.min(edge, 3.0), 3.2], [Math.min(edge, 3.0), 3.4], [-Math.min(edge, 2.7), 1.5], [Math.min(edge, 3.1), 1.3], [-Math.min(edge, 4.4), 2.55], [Math.min(edge, 4.4), 2.4]]
      : [[-edge, 2.85], [edge, 3.3], [-edge, 1.35], [edge, 1.15], [0, 0], [0, 0]];
    const count = half > 4.6 ? 6 : 4;
    for (const item of this.items) {
      if (item.leaving) continue;
      const [x, y] = slots[item.index];
      item.home = new Vector3(centre + x, y, -0.5);
      item.size = size;
      item.node.visible = item.index < count;
    }
  }

  tap(clientX, clientY) {
    if (this.chestOn) return this.chest.tap();
    if (this.posing) return this.cheer();
    if (!this.size) return;
    const p = new Vector2((clientX / this.size.width) * 2 - 1, 1 - (clientY / this.size.height) * 2);
    this.raycaster.setFromCamera(p, this.camera);
    for (const item of this.items) {
      if (!item.node.visible || !item.home) continue;
      const c = item.node.getWorldPosition(new Vector3());
      if (this.raycaster.ray.distanceToPoint(c) < item.size * 0.55 * this.group.scale.x) {
        item.spin += Math.PI * 2 * item.turn;
        item.hop = 1;
        return;
      }
    }
    if (this.hangman?.visible.has("rope") && !this.hangman.standing) this.hangman.push((p.x > 0 ? -1 : 1) * 1.2, 0.4, 1.5, -1.5);
  }

  // ------------------------------------------------------------ game events
  setProgress(wrong, max, options) {
    this.progress = [wrong, max];
    if (this.fighting || this.posing) return;
    this.hangman?.setParts(partsFor(wrong, max), options);
  }

  setOutfit(outfit) {
    this.outfit = outfit;
    if (outfit.who === "kavbojka" && this.hangman && !this.hangman.figures.kavbojka) {
      this.hurried(this.loadHeroine()).then(() => this.hangman.dress(this.outfit)).catch(() => {});
    } else this.hangman?.dress(outfit);
  }

  // In the wardrobe he stands without the gallows, close to the viewer, and can be turned.
  pose(on) {
    this.posing = on;
    this.setFrame(on ? "wardrobe" : this.fighting ? "fight" : "gallows", on ? 0.45 : 0);
    this.itemGroup.visible = !on;
    const h = this.hangman;
    if (!h) return;
    if (on) this.loadHeroine().catch(() => {});
    h.face(!on && Boolean(this.fighting));
    h.pose(on);
    if (on) h.setParts(new Set(["head", "torso", "arms", "legs"]), { instant: true });
    else if (this.fighting) this.takeStand();
    else if (this.progress) this.setProgress(...this.progress, { instant: true });
    if (this.boss && this.fighting) this.boss.parts.visible = !on && !this.boss.gone;
  }

  // Dragged sideways by so many pixels: he turns slowly, and back after a while.
  turn(dx) {
    if (!this.posing) return;
    this.hangman?.turn(dx);
    this.touched = performance.now();
  }

  turnTo(angle) {
    if (this.posing) this.hangman?.turnTo(angle);
  }

  cheer() {
    this.hangman?.setMood("happy", 1.1, this.now);
  }

  // ------------------------------------------------------------ the fight
  // He stands on the boards that are left, the noose loose around his neck, or
  // free on the ground once the fight is won.
  takeStand() {
    this.hangman.setParts(FIGHT_PARTS, { instant: true });
    this.hangman.fight(this.boards.left, { free: this.boards.won });
  }

  // `hatGone`: the thief wears his hat already, `ownHat` is which one. `won` and `lost`
  // are for a fight that is over and is only opened again.
  async startFight(id, { boards = { left: 8, total: 8 }, hatGone = false, ownHat, won = false, lost = false, instant = false } = {}) {
    this.fighting = true;
    this.boards = { ...boards, won, there: false };
    this.setFrame("fight", instant ? 0 : 0.9);
    const h = this.hangman;
    // He is already on the boards when the town appears.
    const ready = () => {
      if (!this.fighting || !h) return;
      this.boards.there = true;
      h.face(!this.posing);
      if (this.posing) return;
      this.takeStand();
      h.setMood(won ? "happy" : "idle", won ? 60 : 0, this.now);
      if (instant) return;
      h.feet += 0.32;
      this.fx.puff(this.group.localToWorld(new Vector3(0.2, 0.9, 0.7)), 1.3, 12);
      h.push(0.6, 0.2, 1);
      h.setMood("scared", 3, this.now);
    };
    this.tweens.clear("ready");
    if (instant) ready();
    else this.tweens.add({ tag: "ready", delay: 0.45, duration: 0.01, fn() {}, done: ready });
    this.boss?.leave();
    this.boss = null;
    this.rival = id;
    await this.hurried(this.loadBoss(id));
    if (!this.fighting || this.rival !== id) return;
    this.boss = this.bosses[id];
    this.boss.enter({ instant });
    this.boss.gone = lost;
    if (lost) this.boss.leave();
    else if (hatGone && this.hangman) this.boss.wearHat(this.hangman.hatClone(ownHat));
    if (won) this.boss.lose();
    if (this.posing) this.pose(true);
  }

  endFight() {
    if (!this.fighting) return;
    this.fighting = false;
    this.tweens.clear("ready");
    this.boss?.leave();
    this.boss = null;
    this.hangman?.face(false);
    if (!this.posing) this.hangman?.leaveFight();
    this.setFrame("gallows", 0.9);
  }

  // `close` is the share of the word that is found: near the end the thief gets nervous.
  setBoards(left, total, close = 0) {
    if (!this.fighting) return;
    const fewer = left < this.boards.left;
    this.boards.left = left;
    this.boards.total = total;
    if (this.boss) this.boss.worry = close > 0.6 ? 1 : 0;
    if (!this.boards.there || this.posing || !fewer) return;
    this.hangman?.pull(left);
    this.boss?.tug();
  }

  // `x` and `y` say where the letter stands on the screen.
  steal(letter, x, y) {
    if (!this.boss || !this.view) return;
    const p = new Vector3((x / this.size.width) * 2 - 1, 1 - (y / this.size.height) * 2, 0.5).unproject(this.camera).sub(this.camera.position);
    const z = this.group.position.z + 1.2 * this.group.scale.x;
    p.multiplyScalar((z - this.camera.position.z) / p.z).add(this.camera.position);
    this.boss.letterGiven = letter;
    this.boss.steal(letter, this.group.worldToLocal(p));
  }

  giveBack() {
    this.boss?.giveBack();
  }

  winFight(outfit) {
    const h = this.hangman;
    this.boards.won = true;
    if (!h) return;
    h.release();
    h.setMood("happy", 60, this.now);
    this.fx.confetti(this.group.localToWorld(new Vector3(0.6, 3.7, 0.4)), 1.3);
    if (!this.boss) return this.setOutfit(outfit);
    if (this.boss.stolenHat) {
      this.boss.returnHat((v) => h.nodes.head.localToWorld(v.copy(h.home.hat)), () => this.setOutfit(outfit));
    } else this.setOutfit(outfit);
    this.boss.lose();
  }

  // The last board is gone (setBoards), he stands on the planks and is fine, but his hat goes.
  loseFight(outfit) {
    const h = this.hangman;
    if (!h) return;
    h.setMood("scared", 4, this.now);
    if (this.boss) {
      const news = !this.boss.stolenHat;
      if (news) this.boss.takeHat(h.hatClone(this.outfit.hat), h.nodes.hat.getWorldPosition(new Vector3()));
      this.boss.gone = true;
      this.boss.escape(news ? 2.3 : 1.2);
    }
    this.setOutfit(outfit);
    h.dropHat(this.boss ? 1.15 : 0);
  }

  // ------------------------------------------------------------ the chest
  async openChest(slot, cards, win, hooks) {
    await this.hurried(this.loadChest(slot));
    this.chestOn = true;
    this.chest.resize(this.size.width, this.size.height);
    this.chest.start(slot, cards, win, hooks);
    this.tweens.clear("veil");
    this.tweens.add({ tag: "veil", duration: 0.7, fn: (t) => (this.backdrop.uniforms.veil.value = t * 0.86) });
  }

  closeChest() {
    this.chestOn = false;
    this.chest?.stop();
    this.tweens.clear("veil");
    this.backdrop.uniforms.veil.value = 0;
  }

  react(kind) {
    const h = this.hangman;
    if (!h) return;
    const top = this.group.localToWorld(new Vector3(0.3, 1.4, 0.6));
    if (this.fighting && kind === "wrong") this.boss?.setMood("gloat", 1.5, this.now);
    this.moved = performance.now();
    if (kind === "wrong" && h.mood !== "panic" && h.mood !== "ko") {
      h.setMood("scared", 1.6, this.now);
      if (!h.standing) h.push(0.8 * (Math.random() < 0.5 ? -1 : 1), 0.3, 0.4);
    } else if (kind === "correct") {
      if (h.free) return;
      h.setMood("happy", 0.9, this.now);
      h.push(0, 0, 0, 1.2);
    } else if (kind === "solved") {
      h.setMood("happy", 2.6, this.now);
      this.fx.confetti(top, 1);
      h.push(1, 0, 1.6, 2);
    } else if (kind === "complete") {
      h.setMood("happy", 4, this.now);
      this.fx.confetti(top, 1.6);
      h.push(-1, 0, -1.8, 2);
    }
  }

  // ------------------------------------------------------------ frame
  frame(time) {
    if (!this.running) return;
    this.raf = requestAnimationFrame(this.frame);
    this.resting = this.quiet(time);
    if (time - this.last < (this.resting ? RESTING : SHORTEST)) return;
    const raw = (time - this.last) / 1000;
    this.last = time;
    // A single late picture must not make everything jump: the movement goes on from
    // where it was, at most a little faster than the usual pace of this device.
    this.pace = damp(this.pace || 0.017, Math.min(raw, 0.1), 3, Math.min(raw, 0.1));
    this.step(clamp(raw, 0, Math.max(0.034, this.pace * 1.5)));
    if (this.resting) this.times = [];
    else this.tune(raw);
  }

  quiet(time) {
    const busy = this.chestOn || this.tweens.list.length || this.items.some((item) => item.hop > 0.02) || (this.hangman && (this.hangman.mood !== "idle" || Math.abs(this.hangman.turnV) > 0.02));
    if (busy) this.touched = time;
    return time - (this.touched ||= time) > PATIENCE;
  }

  step(dt) {
    this.now += dt;
    this.tweens.update(dt * (this.chestOn ? this.chest.rate : 1));
    this.pan.x = damp(this.pan.x, this.pan.tx, 3, dt);
    this.pan.y = damp(this.pan.y, this.pan.ty, 3, dt);
    if (this.hangman) {
      const wander = Math.sin(this.now * 0.5) * 0.5;
      this.hangman.look.x = damp(this.hangman.look.x, clamp(this.pan.tx * 1.1 - 0.1 + wander * 0.6, -1, 1), 4, dt);
      this.hangman.look.y = damp(this.hangman.look.y, clamp(-this.pan.ty + 0.1, -1, 1), 4, dt);
      this.hangman.update(dt, this.now);
      this.boss?.update(dt, this.now, this.hangman.look);
    }
    for (const item of this.items) {
      if (!item.home) continue;
      const t = this.now + item.phase;
      const k = this.calm ? 0.25 : 1;
      item.spin = damp(item.spin, 0, 3.2, dt);
      item.hop = damp(item.hop || 0, 0, 3, dt);
      item.node.position.copy(item.home);
      item.node.position.y += Math.sin(t * 1.3) * 0.09 * k + item.hop * 0.25;
      item.node.rotation.set(Math.sin(t * 0.8) * 0.08 * k, Math.sin(t * 0.55) * 0.5 * k + item.spin, Math.sin(t * 0.9) * 0.07 * k);
      item.node.scale.setScalar(Math.max(0.0001, item.pop * item.size));
    }
    this.storm(dt);
    this.fx.update(dt, this.now);
    // The shadow is a second drawing of the model; every other frame is enough.
    this.tick = (this.tick || 0) + 1;
    if (this.chestOn) this.chest.update(dt * this.chest.rate);
    else if (this.tick % 2 || this.resting) this.renderer.shadowMap.needsUpdate = true;
    this.motes.uniforms.time.value = this.calm ? 0 : this.now;
    this.updateCamera();
    for (const node of [this.group, this.floor, this.fx.dust.mesh, this.fx.paper.mesh]) node.visible = !this.chestOn;
    this.renderer.render(this.scene, this.camera);
    if (!this.chestOn) return;
    // The chest has a stage of its own in front of the darkened town.
    this.renderer.shadowMap.needsUpdate = true;
    this.renderer.autoClear = false;
    this.renderer.clearDepth();
    this.renderer.render(this.chest.scene, this.chest.camera);
    this.renderer.autoClear = true;
  }

  // Distant lightning: one soft flash every now and then, none for reduced motion.
  storm(dt) {
    this.flash = Math.max(0, (this.flash || 0) - dt * 2.2);
    if (!this.calm && WORLDS[this.world]?.storm) {
      this.nextFlash = (this.nextFlash ?? 5) - dt;
      if (this.nextFlash < 0) {
        this.nextFlash = 7 + Math.random() * 9;
        this.flash = 1;
      }
    }
    this.backdrop.uniforms.dim.value = 1 + 0.55 * this.flash ** 2;
  }

  // Lowers the resolution when the device cannot keep up. The middle value of many
  // frames counts, so one hiccup changes nothing. Screens show pictures in fixed
  // steps, so one step down may not help yet: only after two without any gain is the
  // limit somewhere else (low power mode runs at 30 frames), and it goes back.
  tune(raw) {
    // A new size throws the picture away for a moment, so that waits until nothing moves.
    if (this.wish) {
      if (!this.calmNow()) return;
      this.quality = this.wish;
      this.wish = 0;
      if (this.rect) this.fitTo(this.size.width, this.size.height, this.rect);
      return;
    }
    if (this.tuned || this.now < 1 || raw > 1) return;
    this.times ||= [];
    this.times.push(raw);
    if (this.times.length < 24) return;
    const middle = this.times.sort((a, b) => a - b)[12];
    this.times = [];
    const set = (quality) => (this.wish = quality);
    this.steps ||= [];
    const { steps } = this;
    if (steps.length > 1 && middle > steps.at(-2).middle * 0.88) {
      this.tuned = true;
      return set(steps.at(-2).quality);
    }
    if (middle < 0.0215) return;
    if (this.ratio < 0.55) { // any less looks broken
      this.tuned = true;
      return;
    }
    steps.push({ middle, quality: this.quality });
    set(this.quality * (middle > 0.045 ? 0.65 : 0.8));
  }
}
