import {
  AdditiveBlending, BufferGeometry, CanvasTexture, Color, CylinderGeometry, DirectionalLight, DoubleSide, Float32BufferAttribute, Group, HemisphereLight,
  Mesh, MeshBasicMaterial, MeshStandardMaterial, PerspectiveCamera, PlaneGeometry, PointLight, Scene, ShadowMaterial, SRGBColorSpace, Vector3
} from "../../vendor/three.js";
import { addInk, prepareMaterials } from "./look.js";
import { letterTile } from "./tiles.js";
import { ease } from "./tween.js";

// The chest a thief leaves behind: three knocks, a wheel of cards and a prize.
// The prize is drawn before the chest opens; the wheel only shows it.
const CARDS = 10;
const STEP = (Math.PI * 2) / CARDS;
const RADIUS = 1.36;
const TURNS = Math.PI * 2 * 5;
const EYES = 1.62; // height the camera looks at
const PRIZE = 1.67; // size of the winning card

const wheel = (t) => 1 - (1 - t) ** 3.6;
const linear = (t) => t;

function rounded(c, fill) {
  c.beginPath();
  c.roundRect(8, 8, 240, 304, 30);
  if (fill) {
    c.fillStyle = fill;
    c.fill();
  }
}

function picture(draw) {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 320;
  const c = canvas.getContext("2d");
  c.textAlign = "center";
  draw(c);
  c.lineWidth = 11;
  c.strokeStyle = "#22101f";
  rounded(c);
  c.stroke();
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = 4;
  return texture;
}

// `card` is { name, color, image, cell: [x, y, width, height] } or, for points, { name, color, big }.
function front(card) {
  return picture((c) => {
    rounded(c, "#fff6e2");
    c.save();
    c.clip();
    c.fillStyle = card.color;
    c.fillRect(0, 0, 256, 214);
    c.fillStyle = "#ffffff30";
    c.beginPath();
    c.moveTo(0, 0);
    c.lineTo(256, 0);
    c.lineTo(0, 214);
    c.fill();
    c.restore();
    if (card.image) c.drawImage(card.image, ...card.cell, 18, 26, 220, 169);
    else {
      c.fillStyle = "#fff";
      c.font = '78px "Titan One", system-ui';
      c.fillText(card.big, 128, 140);
    }
    c.fillStyle = "#3a0b2a";
    let size = 34;
    do {
      c.font = `${size}px "Titan One", system-ui`;
      size -= 1;
    } while (c.measureText(card.name).width > 214);
    c.fillText(card.name, 128, 262);
    c.fillStyle = card.color;
    c.fillRect(70, 280, 116, 10);
  });
}

export class Chest {
  constructor({ tweens, lite, calm }) {
    this.tweens = tweens;
    this.calm = calm;
    this.scene = new Scene();
    this.camera = new PerspectiveCamera(28, 1, 0.1, 60);
    this.world = new Group();
    this.scene.add(this.world, new HemisphereLight("#ffe0c8", "#6a3a78", 2.1));
    const key = new DirectionalLight("#fff0d8", 2.5);
    key.position.set(-3, 6, 6);
    key.castShadow = true;
    key.shadow.mapSize.setScalar(lite ? 512 : 1024);
    Object.assign(key.shadow.camera, { left: -3, right: 3, top: 4, bottom: -2 });
    key.shadow.radius = 5;
    key.shadow.normalBias = 0.03;
    const rim = new DirectionalLight("#ff9a4a", 2.6);
    rim.position.set(3, 3, -5);
    this.scene.add(key, rim);
    this.glow = new PointLight("#ffd257", 0, 5, 1.6);
    this.glow.position.set(0, 1.15, 0.1);
    this.world.add(this.glow);
    const ground = new Mesh(new PlaneGeometry(30, 30), new ShadowMaterial({ color: "#2a0a24", opacity: 0.42 }));
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    this.scene.add(ground);

    this.lite = lite;
    this.models = {};
    this.box = new Group();
    this.world.add(this.box);

    this.rays = new Group();
    this.light = new MeshBasicMaterial({ color: "#ffc93c", transparent: true, opacity: 0, depthWrite: false, side: DoubleSide, blending: AdditiveBlending, toneMapped: false });
    for (let i = 0; i < 14; i += 1) {
      const a = (i / 14) * Math.PI * 2;
      const w = i % 2 ? 0.1 : 0.17;
      const ray = new BufferGeometry();
      ray.setAttribute("position", new Float32BufferAttribute([0, 0, 0, Math.cos(a - w) * 16, Math.sin(a - w) * 16, 0, Math.cos(a + w) * 16, Math.sin(a + w) * 16, 0], 3));
      this.rays.add(new Mesh(ray, this.light));
    }
    this.rays.position.set(0, 1.7, -2);
    this.world.add(this.rays);

    const coin = new CylinderGeometry(0.075, 0.075, 0.03, 18);
    const gold = new MeshStandardMaterial({ color: "#ffbe33", roughness: 0.4 });
    this.bits = Array.from({ length: lite ? 48 : 70 }, (_, i) => {
      const mesh = i % 3 ? new Mesh(coin, gold) : letterTile("ABEČIKOŠRŽ"[i % 10], 0.16);
      const size = mesh.scale.x;
      mesh.visible = false;
      this.world.add(mesh);
      return { mesh, size, v: new Vector3(), spin: new Vector3(), life: 0 };
    });
    this.nextBit = 0;

    this.ring = new Group();
    this.world.add(this.ring);
    this.plane = new PlaneGeometry(0.8, 1);
    this.cards = [];
    this.colour = new Color();
    this.slide = { x: 0, y: 0 };
    this.clock = 0;
  }

  // Every kind of prize has a chest of its own; signL and signR are the ornament on its front.
  add(slot, model) {
    prepareMaterials(model, this.lite);
    const parts = {};
    for (const node of [...model.children]) {
      if (node.name !== "loot") addInk(node, 0.014);
      node.userData.home = node.position.clone();
      parts[node.name] = node;
    }
    this.models[slot] = parts;
    this.box.add(...Object.values(parts));
  }

  // -------------------------------------------------------- one opening
  // `cards` holds ten cards, `win` is the index of the prize. `hooks.label(k)` asks
  // for the text of the button after k knocks, `hooks.spin()` hides it and
  // `hooks.done()` shows the prize and returns the free space for the card.
  start(slot, cards, win, hooks) {
    this.stop();
    this.parts = this.models[slot];
    this.box.clear();
    this.box.add(...Object.values(this.parts));
    this.run = {};
    this.hooks = hooks;
    this.win = win;
    this.state = "idle";
    this.taps = 0;
    this.leak = 0;
    this.rate = 1;
    this.spin = 0;
    this.rayTo = 0;
    this.light.opacity = 0;
    this.light.color.set("#ffc93c");
    this.slide = { x: 0, y: 0 };
    this.prize = null;
    this.ring.visible = false;
    for (const node of Object.values(this.parts)) {
      node.position.copy(node.userData.home);
      node.rotation.set(0, 0, 0);
      node.visible = true;
    }
    this.back ||= picture((c) => {
      rounded(c, "#553a72");
      c.fillStyle = "#ffc93c";
      c.font = '150px "Titan One", system-ui';
      c.fillText("Č", 128, 215);
    });
    this.cards = cards.map((card, i) => {
      const node = new Group();
      const material = (map) => new MeshBasicMaterial({ map, transparent: true, alphaTest: 0.4, toneMapped: false });
      const back = new Mesh(this.plane, material(this.back));
      back.rotation.y = Math.PI;
      back.position.z = -0.01;
      node.add(new Mesh(this.plane, material(front(card))), back);
      this.ring.add(node);
      return { node, card, angle: i * STEP, free: false };
    });
    this.box.position.set(0, 2.5, 0);
    this.box.rotation.set(0, 0, 0);
    this.box.scale.setScalar(0.001);
    this.tween(0.55, (t) => {
      this.box.scale.setScalar(Math.max(t, 0.001));
      this.box.position.y = (1 - t) * 2.5;
    }, ease.back);
    this.resize();
  }

  stop() {
    this.run = null;
    this.prize = null; // or the next resize asks for a panel that is gone
    this.tweens.clear("chest");
    for (const { node } of this.cards) {
      node.removeFromParent();
      node.children.forEach((mesh) => {
        if (mesh.material.map !== this.back) mesh.material.map.dispose();
        mesh.material.dispose();
      });
    }
    this.cards = [];
    for (const bit of this.bits) bit.mesh.visible = false;
  }

  tween(seconds, fn, curve = ease.out) {
    const { run } = this;
    return new Promise((resolve) => {
      this.tweens.add({ tag: "chest", duration: this.calm ? seconds * 0.35 : seconds, fn: (t) => run === this.run && fn(curve(t)), done: () => run === this.run && resolve() });
    });
  }

  tap() {
    if (this.state === "idle" && this.taps < 3) this.knock();
    else if (this.state === "busy") this.eager = true; // knocks once more as soon as it can
    else if (this.state === "spin") this.rate = 4;
  }

  async knock() {
    this.taps += 1;
    const k = this.taps;
    const from = this.leak;
    const { lid, signL, signR } = this.parts;
    this.state = "busy";
    this.eager = false;
    this.burst(3 * k, 0.9, 2.2 + k * 0.5);
    this.hooks.label(k);
    await this.tween(0.42, (t) => {
      const w = Math.sin(t * Math.PI);
      const q = 1 - t;
      this.box.position.y = w * (0.1 + 0.07 * k);
      this.box.scale.set(1 + 0.07 * Math.sin(t * 12) * q, 1 - 0.11 * Math.sin(t * 12) * q, 1);
      this.box.rotation.z = Math.sin(t * 22) * 0.05 * k * q;
      this.leak = from + (k / 3 - from) * t;
      lid.rotation.x = -0.05 * k * (1 + 0.8 * w);
      signL.rotation.z = Math.sin(t * 20) * 0.12 * q;
      signR.rotation.z = -signL.rotation.z;
    }, linear);
    this.state = "idle";
    if (k === 3) this.open();
    else if (this.eager) this.knock();
  }

  async open() {
    this.state = "open";
    this.hooks.spin();
    const { lid, lock, signL, signR } = this.parts;
    const { win, box, ring } = this;
    await this.tween(0.75, (t) => {
      box.rotation.z = Math.sin(t * 55) * 0.035 * t;
      box.scale.set(1 - 0.05 * t, 1 + 0.05 * t, 1);
      lid.rotation.x = -0.15 - 0.06 * Math.sin(t * 40) * t;
    }, linear);

    this.burst(46, 1.1, 5);
    this.rayTo = 0.38;
    box.rotation.z = 0;
    const L = lock.userData.home;
    this.tween(0.9, (t) => {
      lock.position.set(L.x + t * 1.7, L.y + t * 2.6 - t * t * 4.2, L.z + t * 1.2);
      lock.rotation.set(t * 7, 0, -t * 9);
      if (t === 1) lock.visible = false;
    }, linear);
    const M = signR.userData.home;
    this.tween(1, (t) => {
      signR.position.set(M.x + 0.25 * t, Math.max(M.y - 0.52 * t * t, 0.14), M.z + 0.25 * t);
      signR.rotation.set(-1.1 * t * t, 0, -0.5 * t);
      signL.rotation.z = 0.55 * ease.back(t);
    }, linear);
    this.tween(0.7, (t) => (lid.rotation.x = -0.15 - 1.75 * t), ease.back);
    this.tween(0.5, (t) => box.scale.set(0.95 + 0.05 * t + 0.12 * Math.sin(t * Math.PI), 1.05 - 0.05 * t - 0.14 * Math.sin(t * Math.PI), 1));

    ring.visible = true;
    ring.position.set(0, 0.9, 0);
    ring.scale.setScalar(0.01);
    this.state = "spin";
    const goal = -win * STEP - TURNS;
    const end = goal + (Math.random() - 0.5) * STEP * 0.55;
    const begin = end + TURNS + 0.4;
    this.tween(0.8, (t) => {
      ring.scale.setScalar(Math.max(t, 0.01));
      ring.position.y = 0.9 + 1.62 * t;
    }, ease.back);
    let place = Math.round(begin / STEP);
    await this.tween(5, (t) => {
      this.spin = begin + (end - begin) * t;
      if (place === (place = Math.round(this.spin / STEP))) return;
      this.hooks.tick?.(); // another card is in front
    }, wheel);
    this.rate = 1;
    this.state = "show";
    await this.tween(0.35, (t) => (this.spin = end + (goal - end) * t), ease.inOut);

    const prize = this.cards[win];
    this.colour.set(prize.card.ray);
    this.rayTo = 0.5;
    this.burst(prize.card.power, 2.2, prize.card.power > 40 ? 4.5 : 3);
    const from = prize.node.position.clone();
    const to = new Vector3(0, 0.02, RADIUS + 0.75);
    for (const other of this.cards) {
      other.free = true;
      if (other === prize) continue;
      const p = other.node.position.clone();
      this.tween(0.55, (t) => {
        other.node.position.set(p.x * (1 - t), p.y - 1.6 * t, p.z * (1 - t));
        other.node.scale.setScalar(1 - 0.95 * t);
        if (t === 1) other.node.visible = false;
      }, (t) => t * t);
    }
    await this.tween(0.75, (t) => {
      prize.node.position.lerpVectors(from, to, t);
      prize.node.scale.setScalar(1.12 + (PRIZE - 1.12) * t);
      prize.node.rotation.set(0, Math.PI * 2 * t, 0);
    }, ease.back);
    this.state = "done";
    this.free = this.hooks.done();
    this.prize = prize;
    this.since = this.clock;
    const target = this.seat();
    this.tween(0.45, (t) => {
      this.slide = { x: target.x * t, y: target.y * t };
      prize.node.scale.setScalar(PRIZE * (1 + (target.size - 1) * t));
      this.aim();
    }, ease.inOut);
  }

  // -------------------------------------------------------- framing
  resize(width = this.width, height = this.height) {
    this.width = width;
    this.height = height;
    if (this.prize) {
      this.free = this.hooks.done();
      const target = this.seat();
      this.slide = { x: target.x, y: target.y };
      this.prize.node.scale.setScalar(PRIZE * target.size);
    }
    this.aim();
  }

  aim() {
    const { camera, width, height } = this;
    if (!width) return;
    camera.aspect = width / height;
    const t = Math.tan((camera.fov * Math.PI) / 360);
    const distance = Math.max(3.75 / 2 / (t * camera.aspect), 5.5 / 2 / t) + 1.2;
    camera.position.set(0, EYES + Math.sin(0.2) * distance, Math.cos(0.2) * distance);
    camera.lookAt(0, EYES, 0);
    camera.setViewOffset(width, height, this.slide.x, this.slide.y, width, height);
    camera.updateMatrixWorld();
  }

  // How far the picture moves, and how much the card shrinks, to sit in the free space.
  seat() {
    this.slide = { x: 0, y: 0 };
    this.aim();
    const { free, width, height } = this;
    const px = (y) => {
      const v = new Vector3(0, 2.54 + y, RADIUS + 0.75).project(this.camera);
      return [((v.x + 1) / 2) * width, ((1 - v.y) / 2) * height];
    };
    const [x, y] = px(0);
    const high = px(-0.86)[1] - px(0.86)[1];
    return {
      x: x - (free.x + free.width / 2),
      y: y - (free.y + free.height / 2),
      size: Math.min(1, (free.height - 20) / high, (free.width - 20) / (high * 0.8))
    };
  }

  burst(count, y, power) {
    for (let i = 0; i < (this.calm ? Math.ceil(count / 3) : count); i += 1) {
      const bit = this.bits[(this.nextBit = (this.nextBit + 1) % this.bits.length)];
      const a = Math.random() * Math.PI * 2;
      const r = Math.random();
      bit.mesh.visible = true;
      bit.mesh.scale.setScalar(bit.size * (0.7 + Math.random() * 0.7));
      bit.mesh.position.set((Math.random() - 0.5) * 1.2, y, (Math.random() - 0.5) * 0.5);
      bit.v.set(Math.cos(a) * r * power * 0.55, power * (0.7 + Math.random() * 0.6), Math.sin(a) * r * power * 0.3 + 0.5);
      bit.spin.set(Math.random() * 9, Math.random() * 9, Math.random() * 9);
      bit.life = 2.4;
    }
  }

  // -------------------------------------------------------- per frame
  update(dt) {
    this.clock += dt;
    const { clock, box, calm } = this;
    if (this.state === "idle" && !this.tweens.list.some(({ tag }) => tag === "chest") && !calm) {
      const beat = clock % 2.6;
      box.scale.y = 1 + Math.sin(clock * 2.4) * 0.012;
      box.rotation.z = beat < 0.5 ? Math.sin(beat * 40) * 0.025 * (1 - beat * 2) : 0;
    }
    this.glow.intensity = this.state === "idle" || this.state === "busy" ? this.leak * 6 : 9;
    if (this.ring.visible) {
      let nearest = null;
      for (const item of this.cards) {
        const { node } = item;
        if (item.free) {
          if (item === this.prize) node.position.y = 0.02 + Math.sin((clock - this.since) * 2) * 0.04;
          continue;
        }
        const a = item.angle + this.spin;
        node.position.set(Math.sin(a) * RADIUS, 0, Math.cos(a) * RADIUS);
        node.rotation.set(0, a, 0);
        const facing = Math.max(0, Math.cos(a)) ** 14;
        node.scale.setScalar(0.92 + 0.2 * facing);
        if (facing > 0.6) nearest = item;
      }
      if (this.state === "spin" && nearest) this.colour.set(nearest.card.ray);
      this.light.color.lerp(this.colour, Math.min(1, dt * 7));
    }
    this.light.opacity += (this.rayTo - this.light.opacity) * Math.min(dt * 5, 1);
    if (!calm) this.rays.rotation.z += dt * 0.22;
    for (const bit of this.bits) {
      if (!bit.mesh.visible) continue;
      const { mesh, v, spin } = bit;
      bit.life -= dt;
      v.y -= 9 * dt;
      mesh.position.addScaledVector(v, dt);
      if (mesh.position.y < 0.06 && v.y < 0) {
        mesh.position.y = 0.06;
        v.set(v.x * 0.45, -v.y * 0.45, v.z * 0.45);
        spin.multiplyScalar(0.5);
      }
      mesh.rotation.x += spin.x * dt;
      mesh.rotation.y += spin.y * dt;
      mesh.rotation.z += spin.z * dt;
      if (bit.life < 0.4) mesh.scale.multiplyScalar(Math.exp(-7 * dt));
      if (bit.life < 0) mesh.visible = false;
    }
  }
}
