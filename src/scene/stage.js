import { asset } from "../assets.js";
import {
  BackSide, Box3, BoxGeometry, Color, DirectionalLight, Group, HemisphereLight, Mesh, MeshBasicMaterial, NeutralToneMapping, PCFShadowMap,
  PerspectiveCamera, PlaneGeometry, PMREMGenerator, Raycaster, Scene, ShaderMaterial, ShadowMaterial, SphereGeometry, Vector2,
  Vector3, WebGLRenderer, GLTFLoader, MeshoptDecoder
} from "../../vendor/three.js";
import { Backdrop, loadPlate } from "./backdrop.js";
import { Chest } from "./chest.js";
import { Effects, Motes } from "./effects.js";
import { Hangman, PART_ORDER, partsFor } from "./hangman.js";
import { prepareMaterials } from "./look.js";
import { THIEVES } from "./thieves.js";
import { Tweens, clamp, damp, ease } from "./tween.js";
import { CAMERA, PLATES, WORLDS, pickItems } from "./worlds.js";

const FIGHT_PARTS = new Set(PART_ORDER.filter((part) => part !== "face"));
const FADE = 1.25;
// What has to fit into the free area: from `left` to `right` and `low` to `low + height`.
// `room` is the width that is kept free, with a column of items on each side.
const FRAMES = {
  gallows: { left: -1.85, right: 1.95, low: 0, height: 4.62, room: 5.0 },
  fight: { left: -1.85, right: 3.6, low: 0, height: 5.8, room: 5.7 },
  wardrobe: { left: -0.98, right: 1.32, low: 0.62, height: 3.75, room: 2.7 }
};
const PAN = 0.22;

const idle = () => new Promise((resolve) => (window.requestIdleCallback ? requestIdleCallback(resolve, { timeout: 400 }) : setTimeout(resolve, 60)));

const gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

function sunPosition({ az, el }) {
  const a = (az * Math.PI) / 180;
  const e = (el * Math.PI) / 180;
  return new Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
}

export class Stage {
  constructor(canvas, { lite = false, calm = false } = {}) {
    this.canvas = canvas;
    this.lite = lite;
    this.calm = calm;
    this.renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.renderer.toneMapping = NeutralToneMapping;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = PCFShadowMap;
    // Above 1.5 a phone screen shows no difference, but draws almost twice the pixels.
    this.ratio = Math.min(window.devicePixelRatio || 1, lite ? 1.5 : 2);
    this.renderer.shadowMap.autoUpdate = false;

    this.scene = new Scene();
    this.camera = new PerspectiveCamera();
    this.camera.matrixAutoUpdate = true;
    this.tweens = new Tweens();
    this.backdrop = new Backdrop(lite);
    this.scene.add(this.backdrop.mesh);

    this.sun = new DirectionalLight("#fff", 3);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.setScalar(lite ? 768 : 2048);
    this.sun.shadow.bias = -0.0006;
    this.sun.shadow.normalBias = 0.02;
    this.sun.shadow.radius = 5;
    this.rim = new DirectionalLight("#fff", 2);
    this.fill = new HemisphereLight("#fff", "#888", 0.35);
    this.scene.add(this.sun, this.sun.target, this.rim, this.rim.target, this.fill);

    this.floor = new Mesh(new PlaneGeometry(60, 40), new ShadowMaterial({ opacity: 0.42, color: "#0b0714" }));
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
    document.addEventListener("visibilitychange", () => this.run(!document.hidden));
    canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); this.run(false); });
    canvas.addEventListener("webglcontextrestored", () => this.run(true));
  }

  async load() {
    const file = await gltf.loadAsync(asset("models/hangman.glb"));
    this.hangman = new Hangman(file.scene, { lite: this.lite, tweens: this.tweens, fx: this.fx, calm: this.calm });
    this.group.add(this.hangman.root);
    if (this.world) this.hangman.setTufts(WORLDS[this.world].tufts);
    const wardrobe = await gltf.loadAsync(asset("models/wardrobe.glb"));
    prepareMaterials(wardrobe.scene, this.lite);
    this.hangman.outfit = this.outfit;
    this.hangman.addWardrobe(wardrobe.scene);
    this.warmUp();
    if (this.posing) this.pose(true);
    else if (this.progress) this.setProgress(...this.progress, { instant: true });
  }

  // Each thief is fetched while the word before the fight is played, and so is the chest.
  loadBoss(id) {
    return this.once(`models/${id}.glb`, (scene) => {
      const boss = new THIEVES[id](scene, this.options());
      this.bosses[id] = boss;
      this.group.add(boss.parts);
      this.warmUp(boss.parts);
    });
  }

  loadChest(slot) {
    return this.once(`models/chest-${slot}.glb`, (scene) => {
      this.chest ||= new Chest(this.options());
      this.chest.add(slot, scene);
      if (this.size) this.chest.resize(this.size.width, this.size.height);
      this.renderer.compile(this.chest.scene, this.chest.camera);
    });
  }

  options() {
    return { lite: this.lite, tweens: this.tweens, fx: this.fx, calm: this.calm };
  }

  once(path, use) {
    if (!this.files.has(path)) {
      const file = gltf.loadAsync(asset(path)).then(async ({ scene }) => {
        await idle();
        use(scene);
      });
      file.catch(() => this.files.delete(path));
      this.files.set(path, file);
    }
    return this.files.get(path);
  }

  // Draw every part once behind the loading screen. Otherwise the first drop of
  // each part would stall while its shader compiles and its mesh is uploaded.
  warmUp(root = this.scene) {
    const hidden = [];
    root.traverse((node) => {
      if (node.visible || node === this.backdrop.mesh) return;
      node.visible = true;
      hidden.push(node);
    });
    const frustum = [];
    root.traverse((node) => {
      if (!node.isMesh || !node.frustumCulled) return;
      node.frustumCulled = false;
      frustum.push(node);
    });
    this.renderer.shadowMap.needsUpdate = true;
    this.renderer.render(this.scene, this.camera);
    hidden.forEach((node) => (node.visible = false));
    frustum.forEach((node) => (node.frustumCulled = true));
    if (root !== this.scene) this.step(0); // the player must not see the rehearsal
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
    const jolt = this.calm ? 0 : h * h * 0.05;
    const dx = this.pan.x * k + Math.sin(this.now * 0.23) * 0.05 * (this.calm ? 0 : 1);
    const dy = -this.pan.y * k * 0.35 + Math.sin(this.now * 0.31) * 0.02 * (this.calm ? 0 : 1);
    const sx = Math.sin(this.now * 61) * jolt;
    const sy = Math.cos(this.now * 53) * jolt;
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
    const target = this.pmrem.fromScene(scene, 0.02).texture;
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
    const to = { sun: new Color(w.sun.color), rim: new Color(w.rim.color), sky: new Color(w.env.top), low: new Color(w.env.ground) };
    let swapped = false;
    const apply = (t) => {
      this.sun.color.lerpColors(from.sun, to.sun, t);
      this.sun.intensity = from.sp + (w.sun.power - from.sp) * t;
      this.sun.position.lerpVectors(from.dir, dir, t);
      this.rim.color.lerpColors(from.rim, to.rim, t);
      this.rim.intensity = from.rp + (w.rim.power - from.rp) * t;
      this.fill.color.lerpColors(from.sky, to.sky, t);
      this.fill.groundColor.lerpColors(from.low, to.low, t);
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
          const plate = await loadPlate(id, this.orientation || "L");
          for (const texture of [plate.color, plate.depth]) {
            await idle();
            this.renderer.initTexture(texture);
          }
          await idle();
          this.environment(id);
          await this.loadItems(id);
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
      const promise = gltf.loadAsync(asset(`models/items-${id}${this.lite ? "-lite" : ""}.glb`)).then(({ scene }) => {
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
    this.hangman?.dress(outfit);
  }

  // In the wardrobe he stands on the planks, without the gallows, close to the viewer.
  pose(on) {
    this.posing = on;
    this.setFrame(on ? "wardrobe" : this.fighting ? "fight" : "gallows", on ? 0.45 : 0);
    this.itemGroup.visible = !on;
    const h = this.hangman;
    if (!h) return;
    h.standing = !on;
    h.posing = on;
    h.face(!on && Boolean(this.fighting));
    h.stand(on, { instant: true });
    if (on) h.setParts(new Set(["head", "torso", "arms", "legs"]), { instant: true });
    else if (this.fighting) {
      h.setParts(FIGHT_PARTS, { instant: true });
      h.stand(Boolean(this.boss?.beaten), { instant: true });
    }
    else if (this.progress) this.setProgress(...this.progress, { instant: true });
    if (this.boss && this.fighting) this.boss.parts.visible = !on;
  }

  cheer() {
    this.hangman?.setMood("happy", 1.1, this.now);
  }

  // ------------------------------------------------------------ the fight
  // `strain` is the share of the rope that is cut; `ownHat` the hat the thief wears of his.
  async startFight(id, { strain = 0, hatGone = false, ownHat, won = false, instant = false } = {}) {
    this.fighting = true;
    this.setFrame("fight", instant ? 0 : 0.9);
    const h = this.hangman;
    // He is already on the rope when the town appears.
    const ready = () => {
      if (!this.fighting || !h) return;
      h.face(!this.posing);
      h.stand(false);
      h.setStrain(strain);
      h.setParts(FIGHT_PARTS, { instant: true });
      if (instant) return;
      this.fx.puff(this.group.localToWorld(new Vector3(0.2, 0.9, 0.7)), 1.3, 12);
      h.push(1, 0.4, 1, -2);
      h.setMood("scared", 3, this.now);
    };
    if (instant) ready();
    else this.tweens.add({ tag: "ready", delay: 0.45, duration: 0.01, fn() {}, done: ready });
    this.boss?.leave();
    this.boss = null;
    this.rival = id;
    await this.loadBoss(id);
    if (!this.fighting || this.rival !== id) return;
    this.boss = this.bosses[id];
    this.boss.enter({ instant });
    if (hatGone && this.hangman) this.boss.wearHat(this.hangman.hatClone(ownHat));
    if (won) {
      this.hangman?.stand(true, { instant: true });
      this.boss.lose();
    }
    if (this.posing) this.pose(true);
  }

  endFight() {
    if (!this.fighting) return;
    this.fighting = false;
    this.boss?.leave();
    this.boss = null;
    this.hangman?.face(false);
    this.hangman?.stand(false);
    this.hangman?.setStrain(0);
    this.setFrame("gallows", 0.9);
  }

  setStrain(strain) {
    this.hangman?.setStrain(strain);
    if (this.boss) this.boss.worry = strain > 0.6 ? 1 : 0;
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
    if (!h) return;
    h.setStrain(1);
    h.stand(true);
    h.setMood("happy", 60, this.now);
    this.fx.confetti(this.group.localToWorld(new Vector3(0.6, 3.7, 0.4)), 1.3);
    if (!this.boss) return this.setOutfit(outfit);
    if (this.boss.stolenHat) {
      this.boss.returnHat((v) => h.nodes.head.localToWorld(v.copy(h.home.hat)), () => this.setOutfit(outfit));
    } else this.setOutfit(outfit);
    this.boss.lose();
  }

  loseFight(outfit) {
    const h = this.hangman;
    if (!h) return;
    h.setMood("scared", 4, this.now);
    h.push(1, 0.4, 1.5, -2);
    if (this.boss && !this.boss.stolenHat) this.boss.takeHat(h.hatClone(this.outfit.hat), h.nodes.hat.getWorldPosition(new Vector3()));
    this.setOutfit(outfit);
    h.dropHat();
  }

  // ------------------------------------------------------------ the chest
  async openChest(slot, cards, win, hooks) {
    await this.loadChest(slot);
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
    if (kind === "wrong" && h.mood !== "panic" && h.mood !== "ko") {
      h.setMood("scared", 1.6, this.now);
      h.push(0.8 * (Math.random() < 0.5 ? -1 : 1), 0.3, 0.4);
    } else if (kind === "correct") {
      if (h.standing) return; // already free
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
    const raw = (time - this.last) / 1000;
    this.last = time;
    const dt = clamp(raw, 0, 0.1);
    this.step(dt);
    this.tune(raw);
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
    // The shadow is a second drawing of the model; phones refresh it every other frame.
    this.tick = (this.tick || 0) + 1;
    if (this.chestOn) this.chest.update(dt * this.chest.rate);
    else if (!this.lite || this.tick % 2) this.renderer.shadowMap.needsUpdate = true;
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

  // Lowers the resolution when the device cannot keep up. If that does not help,
  // the limit is somewhere else (low power mode runs at 30 frames), so it goes back.
  tune(raw) {
    if (raw <= 0 || raw > 0.5 || this.now < 2 || this.tuned) return;
    const t = (this.timing ||= { sum: 0, n: 0 });
    t.sum += raw;
    t.n += 1;
    if (t.n < 45) return;
    const average = t.sum / t.n;
    this.timing = null;
    const apply = (ratio) => {
      this.ratio = ratio;
      if (this.rect) this.fitTo(this.size.width, this.size.height, this.rect);
    };
    if (this.before && average > this.before.average * 0.9) {
      this.tuned = true;
      apply(this.before.ratio);
      return;
    }
    if (average < 0.022) return;
    if (this.ratio <= 0.8) {
      this.tuned = true;
      return;
    }
    this.before = { average, ratio: this.ratio };
    apply(Math.max(0.75, this.ratio * 0.78));
  }
}
