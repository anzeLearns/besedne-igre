import { asset } from "../assets.js";
import {
  BackSide, BoxGeometry, Color, DirectionalLight, Group, HemisphereLight, Mesh, MeshBasicMaterial, NeutralToneMapping, PCFShadowMap,
  PerspectiveCamera, PlaneGeometry, PMREMGenerator, Scene, ShaderMaterial, ShadowMaterial, SphereGeometry,
  Vector3, WebGLRenderer, WebGLRenderTarget, GLTFLoader, MeshoptDecoder
} from "../../vendor/three.js";
import { Backdrop, dropSharp, hasSharp, loadPlate, loadSharp } from "./backdrop.js";
import { Chest } from "./chest.js";
import { Effects, Motes } from "./effects.js";
import { FRAMES, PAN, frameView, orientationOf } from "./framing.js";
import { size as grainSize } from "./grain.js";
import { Hangman, NO_INK, PART_ORDER, partsFor } from "./hangman.js";
import { prepareInk, prepareMaterials } from "./look.js";
import { Props } from "./props.js";
import { THIEVES } from "./thieves.js";
import { letterTile } from "./tiles.js";
import { Tweens, clamp, damp, ease } from "./tween.js";
import { CAMERA, SHOWN, WORLDS, pickItems } from "./worlds.js";

const FIGHT_PARTS = new Set(PART_ORDER.filter((part) => part !== "face"));
const FADE = 1.25;
// So many pixels are drawn at most. It starts with the first number, and as long as the
// pictures come in time it goes on to the next, up to a sharp picture on a 4K screen.
const PIXELS = [2.6e6, 4.2e6, 6.6e6];
const WEAK_PIXELS = 0.32e6; // without a graphics card
const SOFT = 2500; // pixels across a world, above which its usual picture is not sharp enough
const SHORTEST = 9.5; // ms between two pictures; screens with 120 or more a second get every other one
const RESTING = 30; // the same while nobody plays and only the gentle swaying is left
const CLOTHES = ["wardrobe", "wardrobe-new"];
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
    this.level = 0; // raised by tune()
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
    this.sun.shadow.mapSize.setScalar(this.lite ? 768 : 2048);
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
    this.scene.add(this.group);
    this.fx = new Effects(this.scene, calm);
    this.motes = new Motes(this.scene);

    this.pmrem = new PMREMGenerator(this.renderer);
    this.envs = new Map();
    this.props = new Props(this.renderer);
    this.things = []; // what stands in this world now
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

    window.addEventListener("pointermove", (e) => {
      this.pan.tx = (e.clientX / window.innerWidth) * 2 - 1;
      this.pan.ty = (e.clientY / window.innerHeight) * 2 - 1;
    }, { passive: true });
    for (const type of ["pointermove", "pointerdown", "keydown"]) window.addEventListener(type, () => (this.touched = performance.now()), { passive: true });
    for (const type of ["pointerdown", "keydown"]) window.addEventListener(type, () => (this.moved = performance.now()), { passive: true });
    document.addEventListener("visibilitychange", () => this.run(!document.hidden));
    canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); this.run(false); });
    canvas.addEventListener("webglcontextrestored", () => { this.props.renew(); this.run(true); });
  }

  // The player may be playing already, so everything is done in small pieces.
  async load() {
    const { scene } = await this.character("hangman");
    await prepareInk(scene.children.filter(({ name }) => !NO_INK.test(name)), this.lite ? 0.02 : 0.017, this.breathe());
    await this.pause();
    this.hangman = new Hangman(scene, { lite: this.lite, tweens: this.tweens, fx: this.fx, calm: this.calm });
    this.group.add(this.hangman.root);
    if (this.world) {
      this.hangman.setTufts(WORLDS[this.world].tufts);
      this.hangman.paint.towards(this.world)(1);
    }
    this.arrived();
    if (this.outfit.who === "kavbojka") await this.loadHeroine();
    // Nobody waits for clothes that he does not wear.
    const missing = () => Object.entries(this.outfit).some(([slot, id]) => slot !== "who" && id && !this.hangman.items?.[`${slot}_${id}`]);
    for (const some of CLOTHES) if (missing()) await this.loadSome(some).catch(() => {}); // he then wears his own
    this.hangman.dress(this.outfit);
    // The shaders depend on the lights and the reflections, so those have to be there first.
    await Promise.race([this.lit, new Promise((resolve) => setTimeout(resolve, 5000))]);
    await this.prepare(this.group);
    await this.warmUp();
    if (this.posing) this.pose(true);
    else if (this.progress) this.setProgress(...this.progress, { instant: true });
  }

  loadSome(name) {
    return this.once(name, () => this.character(name), (scene) => this.loadWardrobe(scene));
  }

  // The rest of the clothes. The wardrobe asks for them, or they come in a free moment.
  async loadClothes() {
    for (const some of CLOTHES) await this.loadSome(some);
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

  // The same after every bit of work, however small the pieces are.
  breathe(work = 8) {
    let since = performance.now();
    return async () => {
      if (performance.now() - since < work) return;
      await this.pause();
      since = performance.now();
    };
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

  // Draws every part once before the stage is shown, a few at a time. Otherwise the first
  // drop of each part would stall while its shader compiles and its mesh is uploaded.
  async warmUp() {
    const nodes = [];
    this.scene.traverse((node) => nodes.push({ node, visible: node.visible, frustumCulled: node.frustumCulled, count: node.count }));
    const solid = nodes.map(({ node }) => node).filter((node) => (node.isMesh || node.isPoints) && node !== this.backdrop.mesh);
    for (const { node, count } of nodes) {
      if (node !== this.backdrop.mesh) node.visible = true;
      node.frustumCulled = false;
      if (node.isInstancedMesh && !count) node.count = 1;
    }
    for (const node of solid) node.layers.set(1); // not drawn
    // It is only about the shaders and the meshes, so a corner of the picture is enough.
    this.renderer.setScissorTest(true);
    this.renderer.setScissor(0, 0, 8, 8);
    while (solid.length) {
      await this.pause();
      const some = solid.splice(0, 16);
      for (const node of some) node.layers.set(0);
      // Twice, because the first shadow is drawn before the lights are counted, with another shader.
      for (let i = 0; i < 2; i += 1) {
        this.renderer.shadowMap.needsUpdate = true;
        this.renderer.render(this.scene, this.camera);
      }
      for (const node of some) node.layers.set(1);
      await this.drawn();
    }
    this.renderer.setScissorTest(false);
    for (const { node, visible, frustumCulled, count } of nodes) {
      Object.assign(node, { visible, frustumCulled });
      if (node.isInstancedMesh) node.count = count;
      node.layers.set(0);
    }
  }

  // Waits until the graphics card is through with it. Otherwise the page stands still at the next picture.
  async drawn() {
    const gl = this.renderer.getContext();
    const mark = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    gl.flush();
    const late = performance.now() + 1500;
    do await new Promise((resolve) => setTimeout(resolve, 8));
    while (performance.now() < late && !gl.isContextLost() && gl.getSyncParameter(mark, gl.SYNC_STATUS) !== gl.SIGNALED);
    gl.deleteSync(mark);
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
      this.sharpen();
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
    const orientation = orientationOf(width, height);
    const changed = orientation !== this.orientation;
    this.orientation = orientation;
    this.size = { width, height };
    this.rect = rect;
    // Setting the size throws the drawing buffer away, even if nothing changed.
    // Above 1.5 the small screen of a phone shows no difference, but draws almost twice the pixels.
    const screen = window.devicePixelRatio || 1;
    const sharp = Math.min(screen, this.lite && Math.min(width, height) < 600 ? 1.5 : 2);
    const most = this.weak ? WEAK_PIXELS : PIXELS[this.level];
    const enough = Math.sqrt(most / (width * height));
    this.ratio = Math.min(sharp, enough) * this.quality;
    this.wanting = enough < sharp; // more would be better
    const buffer = `${width}x${height}@${this.ratio}`;
    if (this.buffer !== buffer) {
      this.buffer = buffer;
      this.renderer.setPixelRatio(this.ratio);
      this.renderer.setSize(width, height, false);
    }
    this.motes.uniforms.px.value = 0;

    const view = frameView(width, height, rect, this.box);
    const { left, top, plate, px, fit, centre, footX, footY } = view;
    this.view = view;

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
    grainSize.value = scale;
    this.unitPx = px * fit;

    const u = this.backdrop.uniforms;
    const W = plate.x1 - plate.x0;
    const H = plate.y1 - plate.y0;
    u.crop.value.set((left - plate.x0) / W, (view.bottom - plate.y0) / H, (view.right - left) / W, (top - view.bottom) / H);
    this.motes.uniforms.px.value = this.ratio * CAMERA.distance * px;

    const reach = 5.5 * scale;
    const cam = this.sun.shadow.camera;
    Object.assign(cam, { left: -reach, right: reach, top: reach, bottom: -reach, near: 1, far: 40 });
    cam.updateProjectionMatrix();
    this.placeLights();
    this.chest?.resize(width, height);

    if (changed && this.world) loadPlate(this.world, orientation).then((plate) => {
      if (this.orientation !== orientation) return;
      this.props.lay(plate, this.things);
      this.backdrop.show(plate);
    }).catch(() => {});
    this.sharpen();
  }

  // On a large screen the world is shown first and then once more in greater detail.
  // The figures are sharp anyhow, they are drawn anew for every picture.
  async sharpen() {
    const { view, world, orientation } = this;
    if (this.sharpening || this.soft || this.lite || !this.running || !view || !world || !hasSharp(world, orientation) || navigator.connection?.saveData) return;
    if ((view.plate.x1 - view.plate.x0) * view.px * this.ratio < SOFT) return;
    this.sharpening = true;
    try {
      const plate = await loadPlate(world, orientation);
      if (plate.sharp) return;
      const sharp = await loadSharp(plate);
      await this.pause();
      this.renderer.initTexture(sharp.texture);
      await this.pause();
      const there = this.world === world && this.orientation === orientation;
      plate.sharp = sharp;
      if (!there) return dropSharp(plate);
      this.tweens.finish("backdrop");
      this.tweens.finish("things");
      this.props.lay(plate, this.things);
      this.backdrop.show(plate);
      if (this.detailed) dropSharp(this.detailed);
      this.detailed = plate;
    } catch (error) {
      this.soft = true; // not to be had now
    } finally {
      this.sharpening = false;
      if (!this.soft && this.world !== world) this.sharpen();
    }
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
    const target = this.pmrem.fromScene(scene, 0.02, 0.1, 100, { size: this.lite ? 64 : 256 }).texture;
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
    const first = !this.backdrop.mesh.visible;
    if (this.world === id && !first) return this.answer === answer ? null : this.changeThings(id, answer);
    this.world = id;
    this.answer = answer;
    this.things = pickItems(id, answer, SHOWN);
    const plate = await loadPlate(id, this.orientation || "L");
    if (this.world !== id) return;
    this.tweens.finish("things");
    this.props.lay(plate, this.things);
    if (first) this.backdrop.show(plate);
    else this.backdrop.fadeTo(plate, this.tweens, FADE);
    this.light(id, first ? 0 : FADE);
    this.soft = false;
    this.sharpen();
  }

  // Another word in the same world: other things. If only the one that would give the
  // word away went, that would give it away as well.
  async changeThings(id, answer) {
    this.answer = answer;
    const things = (this.things = pickItems(id, answer, SHOWN));
    const plate = await loadPlate(id, this.orientation || "L");
    if (this.things !== things) return;
    this.tweens.finish("things");
    this.tweens.add({ tag: "things", duration: 0.6, fn: (t) => this.props.lay(plate, things, t) });
  }

  // Everything a world needs, prepared one piece at a time between frames so
  // that nothing is left to do during the change itself.
  preload(ids) {
    return (this.queue = (this.queue || Promise.resolve()).then(async () => {
      for (const id of ids) {
        try {
          await this.pause();
          const plate = await loadPlate(id, this.orientation || "L");
          for (const texture of [plate.color.texture, plate.depth.texture]) {
            await this.pause();
            this.renderer.initTexture(texture);
          }
          await this.pause();
          this.environment(id);
        } catch (error) {
          // Tried again when the world is shown.
        }
      }
    }));
  }

  tap(clientX) {
    if (this.chestOn) return this.chest.tap();
    if (this.posing) return this.cheer();
    if (!this.size) return;
    if (this.hangman?.visible.has("rope") && !this.hangman.standing) this.hangman.push((clientX > this.size.width / 2 ? -1 : 1) * 1.2, 0.4, 1.5, -1.5);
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
  pose(on, instant = !on) {
    this.posing = on;
    this.setFrame(on ? "wardrobe" : this.fighting ? "fight" : "gallows", instant ? 0 : 0.45);
    const h = this.hangman;
    if (!h) return;
    if (on) this.hurried(Promise.all([this.loadHeroine(), this.loadClothes()])).catch(() => {});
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
    // Before it is drawn, because a new size empties the picture.
    if (this.resting) this.times = [];
    else this.tune(raw);
    this.step(clamp(raw, 0, Math.max(0.034, this.pace * 1.5)));
  }

  quiet(time) {
    const busy = this.chestOn || this.tweens.list.length || (this.hangman && (this.hangman.mood !== "idle" || Math.abs(this.hangman.turnV) > 0.02));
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
    // A new size takes a moment, so that waits until nothing moves.
    if (this.wish) {
      if (!this.calmNow()) return;
      Object.assign(this, this.wish); // quality or level
      this.wish = null;
      if (this.rect) this.fitTo(this.size.width, this.size.height, this.rect);
      return;
    }
    if (this.tuned || this.now < 1 || raw > 1) return;
    this.times ||= [];
    this.times.push(raw);
    if (this.times.length < 24) return;
    const middle = this.times.sort((a, b) => a - b)[12];
    this.times = [];
    const set = (quality) => (this.wish = { quality });
    this.steps ||= [];
    const { steps } = this;
    if (steps.length > 1 && middle > steps.at(-2).middle * 0.88) {
      this.tuned = true;
      return set(steps.at(-2).quality);
    }
    // Sharper as long as there is time left, and one step back as soon as there is none.
    this.good = middle < 0.0185 ? (this.good || 0) + 1 : 0;
    if (this.good > 2 && this.wanting && !this.weak && !steps.length && !this.highest && this.level < PIXELS.length - 1) {
      this.good = 0;
      this.wish = { level: this.level + 1 };
      return;
    }
    if (middle < 0.0215) return;
    if (this.level) {
      this.highest = true;
      this.wish = { level: this.level - 1 };
      return;
    }
    if (this.ratio < 0.55) { // any less looks broken
      this.tuned = true;
      return;
    }
    steps.push({ middle, quality: this.quality });
    set(this.quality * (middle > 0.045 ? 0.65 : 0.8));
  }
}
