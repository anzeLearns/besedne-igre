import { Group, MathUtils, MeshStandardMaterial, Vector3 } from "../../vendor/three.js";
import { clamp, damp, ease } from "./tween.js";

// Same build order as the original drawing, for 6, 5 and 4 allowed mistakes.
const STAGES = {
  6: [["base"], ["pole", "beam", "support"], ["rope"], ["head"], ["torso", "arms"], ["legs", "face"]],
  5: [["base"], ["pole", "beam", "support"], ["rope", "head"], ["torso", "arms"], ["legs", "face"]],
  4: [["base", "pole"], ["beam", "support", "rope"], ["head", "torso"], ["arms", "legs", "face"]]
};
export const PART_ORDER = ["base", "pole", "beam", "support", "rope", "head", "torso", "arms", "legs", "face"];

export function partsFor(wrong, max) {
  return new Set((STAGES[max] || STAGES[6]).slice(0, wrong).flat());
}

const HOOK = new Vector3(0.29, 3.9, -0.12);
const ROPE = 1.32;
const FACE = ["hat", "eyeL", "eyeR", "pupilL", "pupilR", "lidL", "lidR", "browL", "browR", "moustache", "mouth", "koL", "koR"];

export function prepareMaterials(root, lite) {
  const cache = new Map();
  root.traverse((node) => {
    if (!node.isMesh) return;
    node.castShadow = true;
    node.receiveShadow = true;
    let material = cache.get(node.material);
    if (!material) {
      material = node.material;
      const emit = Number(/_e(\d+)_/.exec(material.name)?.[1] || 0) / 100;
      if (lite && material.isMeshPhysicalMaterial) {
        material = new MeshStandardMaterial({
          name: material.name,
          vertexColors: true,
          roughness: material.roughness * 0.8,
          metalness: material.metalness,
          transparent: material.transparent,
          opacity: material.opacity
        });
      }
      if (emit) {
        material.emissive.set(0xffffff);
        material.emissiveIntensity = Math.min(emit, 1.6);
        material.onBeforeCompile = (shader) => {
          shader.fragmentShader = shader.fragmentShader.replace(
            "#include <emissivemap_fragment>",
            "totalEmissiveRadiance *= vColor.rgb;"
          );
        };
      }
      if (material.transparent) material.depthWrite = false;
      cache.set(node.material, material);
    }
    if (material.transparent) node.castShadow = false;
    node.material = material;
  });
}

export class Hangman {
  constructor(gltfScene, { lite, tweens, fx, calm }) {
    this.root = new Group();
    this.tweens = tweens;
    this.fx = fx;
    this.calm = calm;
    this.visible = new Set();
    this.mood = "idle";
    this.moodUntil = 0;
    this.look = { x: 0, y: 0 };
    this.shake = 0;
    this.blink = 2;
    this.trap = 0;
    this.trapTarget = 0;
    this.trapV = 0;
    this.ko = false;
    prepareMaterials(gltfScene, lite);

    const n = (this.nodes = {});
    [...gltfScene.children].forEach((child) => (n[child.name] = child));

    // gallows
    for (const name of ["base", "tufts", "trapL", "trapR", "pole", "beam", "support"]) this.root.add(n[name]);

    // hook -> swing -> rope end -> neck -> body
    this.swing = new Group();
    this.swing.position.copy(HOOK);
    this.root.add(this.swing);
    this.swing.add(n.ropeLine);
    this.end = new Group();
    this.swing.add(this.end);
    this.end.add(n.nooseOpen);
    this.neck = new Group();
    this.neck.position.set(0, -0.45, 0.27);
    this.end.add(this.neck);
    this.neck.add(n.nooseNeck);

    const neckY = n.head.position.y;
    const hang = (parent, child, origin) => {
      child.position.sub(origin);
      parent.add(child);
    };
    const neckOrigin = new Vector3(0, neckY, 0);
    for (const name of FACE) hang(n.head, n[name], n.head.position.clone());
    hang(this.neck, n.head, neckOrigin);
    const torsoAt = n.torso.position.clone();
    for (const side of ["L", "R"]) {
      hang(n[`armUp${side}`], n[`armLo${side}`], n[`armUp${side}`].position.clone());
      hang(n[`legUp${side}`], n[`legLo${side}`], n[`legUp${side}`].position.clone());
      hang(n.torso, n[`armUp${side}`], torsoAt);
      hang(n.torso, n[`legUp${side}`], torsoAt);
    }
    hang(this.neck, n.torso, neckOrigin);

    this.home = {};
    for (const [name, node] of Object.entries(n)) this.home[name] = node.position.clone();
    this.offset = { base: 0, pole: 0, head: 0, hat: 0 };
    this.grow = { beam: 1, support: 1, rope: 1, torso: 1, arms: 1, legs: 1 };
    this.beamTilt = 0;

    this.s = { z: 0, vz: 0, x: 0, vx: 0, tw: 0, vtw: 0, st: 0, vst: 0 };
    this.limbs = {};
    for (const key of ["armUpL", "armUpR", "armLoL", "armLoR", "legUpL", "legUpR", "legLoL", "legLoR", "torso", "head"]) {
      this.limbs[key] = { z: 0, vz: 0, x: 0, vx: 0 };
    }
    this.f = { lid: -46, brow: 0, browTilt: 0, mouth: 0.55 };
    this.applyVisibility();
  }

  setTufts(on) {
    this.tufts = on;
    this.applyVisibility();
  }

  applyVisibility() {
    const v = this.visible;
    const n = this.nodes;
    n.base.visible = n.trapL.visible = n.trapR.visible = v.has("base");
    n.tufts.visible = v.has("base") && Boolean(this.tufts);
    n.pole.visible = v.has("pole");
    n.beam.visible = v.has("beam");
    n.support.visible = v.has("support");
    n.ropeLine.visible = v.has("rope");
    n.nooseOpen.visible = v.has("rope") && !this.noosed;
    n.nooseNeck.visible = v.has("rope") && Boolean(this.noosed);
    n.head.visible = v.has("head");
    n.torso.visible = v.has("torso");
    for (const side of ["L", "R"]) {
      n[`armUp${side}`].visible = v.has("arms");
      n[`legUp${side}`].visible = v.has("legs");
      n[`ko${side}`].visible = this.ko;
      n[`pupil${side}`].visible = !this.ko;
    }
  }

  push(z = 0, x = 0, tw = 0, st = 0) {
    const add = (value, by, max) => clamp(value + by, -max, max);
    this.s.vz = add(this.s.vz, z * 0.6, 1.0);
    this.s.vx = add(this.s.vx, x * 0.6, 0.6);
    this.s.vtw = add(this.s.vtw, tw, 3);
    this.s.vst = add(this.s.vst, st, 9);
  }

  setMood(mood, seconds, now) {
    this.mood = mood;
    this.moodUntil = seconds ? now + seconds : Infinity;
  }

  // ---------------------------------------------------------- build / dismantle
  setParts(target, { instant = false } = {}) {
    // `goal` also covers parts whose entrance is still queued.
    const goal = this.goal || new Set();
    const gone = PART_ORDER.filter((p) => goal.has(p) && !target.has(p));
    const fresh = PART_ORDER.filter((p) => target.has(p) && !goal.has(p));
    this.goal = new Set(target);

    if (instant) {
      this.tweens.clear("hangman");
      this.visible = new Set(target);
      this.noosed = target.has("head");
      this.ko = target.has("face");
      Object.keys(this.offset).forEach((k) => (this.offset[k] = 0));
      Object.keys(this.grow).forEach((k) => (this.grow[k] = 1));
      this.beamTilt = 0;
      this.trapTarget = this.ko ? 1 : 0;
      this.applyVisibility();
      return;
    }

    if (gone.length) this.dismantle(gone);
    let delay = gone.length ? 0.25 : 0;
    for (const part of fresh) {
      this.build(part, delay);
      delay += part === "head" ? 0.4 : 0.17;
    }
  }

  dismantle(gone) {
    this.tweens.finish("hangman");
    if (this.ko) {
      this.ko = false;
      this.fx.stars(null);
    }
    this.trapTarget = 0;
    const p = new Vector3();
    for (const part of [...gone].reverse()) {
      this.visible.delete(part);
      const node = { head: "head", torso: "torso", arms: "armUpL", legs: "legUpL", rope: "nooseOpen" }[part] || part;
      if (!this.nodes[node]) continue;
      this.nodes[node].getWorldPosition(p);
      if (part === "beam") p.x += 0.9;
      if (part === "pole") p.y += 1.6;
      if (part === "base") p.y += 0.3;
      this.fx.puff(p, part === "base" ? 1.5 : 0.8, part === "base" ? 12 : 7);
    }
    this.noosed = this.visible.has("head");
    this.setMood("idle", 0, 0);
    this.applyVisibility();
  }

  build(part, delay) {
    const add = (duration, fn, done) => this.tweens.add({ tag: "hangman", delay, duration, fn, done });
    const show = () => {
      if (!this.visible.has(part)) {
        this.visible.add(part);
        if (part === "head") this.noosed = true;
        this.applyVisibility();
      }
    };
    const thud = (x, y, z, size, count, shake) => {
      const p = this.root.localToWorld(new Vector3(x, y, z));
      this.fx.puff(p, size, count, true);
      this.shake = Math.max(this.shake, shake);
    };

    if (part === "base" || part === "pole") {
      let hit = false;
      this.offset[part] = 7;
      add(0.62, (t) => {
        show();
        this.offset[part] = 7 * (1 - ease.bounce(t));
        if (!hit && t > 0.364) {
          hit = true;
          if (part === "base") [-1.2, -0.4, 0.4, 1.2].forEach((x) => thud(x, 0.05, 0.9, 1.1, 5, 1));
          else thud(-0.88, 0.55, 0.1, 0.8, 7, 0.7);
        }
      });
    } else if (part === "beam") {
      this.beamTilt = 1.25;
      add(0.55, (t) => {
        show();
        this.beamTilt = 1.25 * (1 - ease.back(t));
        this.grow.beam = clamp(t * 3, 0.01, 1);
      }, () => {
        this.shake = Math.max(this.shake, 0.45);
        this.push(0.5);
      });
    } else if (part === "support") {
      add(0.4, (t) => {
        show();
        this.grow.support = Math.max(0.01, ease.back(t));
      }, () => thud(-0.4, 3.7, 0, 0.45, 4, 0.2));
    } else if (part === "rope") {
      this.grow.rope = 0.02;
      add(0.7, (t) => {
        show();
        this.grow.rope = Math.max(0.02, ease.elastic(t));
      });
      this.tweens.add({ tag: "hangman", delay: delay + 0.2, duration: 0.01, fn() {}, done: () => this.push(1.6, 0.4) });
    } else if (part === "head") {
      this.offset.head = 5;
      this.offset.hat = 3.2;
      add(0.42, (t) => {
        show();
        this.offset.head = 5 * (1 - t * t);
      }, () => {
        this.push(0.9, 0.5, 0.6, -3.4);
        this.shake = Math.max(this.shake, 0.35);
      });
      this.tweens.add({
        tag: "hangman",
        delay: delay + 0.42,
        duration: 0.6,
        fn: (t) => (this.offset.hat = 3.2 * (1 - ease.bounce(t)))
      });
    } else if (part === "torso" || part === "arms" || part === "legs") {
      this.grow[part] = 0.01;
      add(0.5, (t) => {
        show();
        this.grow[part] = Math.max(0.01, ease.back(t));
      });
      this.tweens.add({
        tag: "hangman",
        delay: delay + 0.12,
        duration: 0.01,
        fn() {},
        done: () => {
          this.push(part === "arms" ? -1.0 : 0.7, 0.3, 0.3, -1.6);
          this.fx.puff(this.nodes.torso.getWorldPosition(new Vector3()), 0.6, 6);
        }
      });
    } else if (part === "face") {
      this.tweens.add({ tag: "hangman", delay: delay + 0.25, duration: 0.01, fn() {}, done: () => this.finale() });
    }
  }

  // Trapdoor bangs open, he bounces on the rope, hat flies, stars circle.
  finale() {
    this.visible.add("face");
    this.trapTarget = 1;
    this.shake = 1;
    this.mood = "panic";
    this.moodUntil = Infinity;
    this.push(1.4, 0.8, 3.0, -10);
    const wait = (delay, done) => this.tweens.add({ tag: "hangman", delay, duration: 0.01, fn() {}, done });
    this.tweens.add({
      tag: "hangman",
      delay: 0.1,
      duration: 1.0,
      fn: (t) => (this.offset.hat = 1.25 * Math.sin(Math.PI * Math.min(1, t * 1.02)) * (1 - 0.1 * t))
    });
    wait(1.05, () => {
      this.ko = true;
      this.mood = "ko";
      this.offset.hat = 0;
      this.applyVisibility();
      this.push(1.2, 0, -1.2, -2);
      this.fx.stars(this.nodes.head);
    });
  }

  // ---------------------------------------------------------- per frame
  update(dt, now) {
    if (now > this.moodUntil) this.setMood("idle", 0, now);
    const n = this.nodes;
    const s = this.s;
    const mood = this.mood;
    const calm = this.calm ? 0.35 : 1;
    const wind = Math.sin(now * 0.9) * 0.10 + Math.sin(now * 0.37 + 1) * 0.08;

    for (let left = Math.min(dt, 0.05); left > 0; left -= 1 / 120) {
      const h = Math.min(left, 1 / 120);
      const spring = (value, speed, k, c, force = 0) => speed + (-k * value - c * speed + force) * h;
      s.vz = spring(s.z, s.vz, 8.5 + 60 * Math.max(0, Math.abs(s.z) - 0.2), 1.0, wind * 1.6 * calm);
      s.vx = spring(s.x, s.vx, 9.5 + 60 * Math.max(0, Math.abs(s.x) - 0.12), 1.3, wind * 0.5 * calm);
      s.vtw = spring(s.tw, s.vtw, 6 + 40 * Math.max(0, Math.abs(s.tw) - 0.5), 1.3, Math.sin(now * 0.6) * 0.5 * calm);
      s.vst = spring(s.st, s.vst, 170, 6.5);
      s.z += s.vz * h * calm;
      s.x += s.vx * h * calm;
      s.tw += s.vtw * h * calm;
      s.st += s.vst * h * calm;
      this.trapV += ((this.trapTarget * 1.75 - this.trap) * 90 - this.trapV * 7) * h;
      this.trap += this.trapV * h;
    }

    n.base.position.y = this.home.base.y + this.offset.base;
    n.trapL.position.y = this.home.trapL.y + this.offset.base;
    n.trapR.position.y = this.home.trapR.y + this.offset.base;
    n.trapL.rotation.z = this.trap;
    n.trapR.rotation.z = -this.trap;
    n.tufts.scale.setScalar(clamp(1 - this.offset.base / 3, 0.001, 1));
    n.pole.position.y = this.home.pole.y + this.offset.pole;
    n.beam.rotation.z = this.beamTilt;
    n.beam.scale.setScalar(this.grow.beam);
    n.support.scale.setScalar(this.grow.support);

    this.swing.rotation.set(s.x, 0, s.z);
    const length = Math.max(0.05, ROPE * this.grow.rope - s.st);
    n.ropeLine.scale.set(1, length, 1);
    this.end.position.y = -length;
    this.end.rotation.y = s.tw;
    n.nooseOpen.scale.setScalar(clamp(this.grow.rope, 0.01, 1));

    // limbs follow with their own inertia
    const flail = mood === "panic" ? 1 : 0;
    const cheer = mood === "happy" ? 1 : 0;
    const fear = mood === "scared" ? 1 : 0;
    const w = Math.sin(now * 17);
    const w2 = Math.sin(now * 17 + 2);
    const slow = Math.sin(now * 1.6);
    const wave = Math.sin(now * 11);
    const T = {
      armUpL: [-0.38 - s.z * 0.8 + flail * (0.9 + w * 0.7) + cheer * (1.5 + wave * 0.25) + fear * 0.35, slow * 0.08 + flail * w2 * 0.6],
      armUpR: [0.38 - s.z * 0.8 - flail * (0.9 + w2 * 0.7) - cheer * (1.5 - wave * 0.25) - fear * 0.35, -slow * 0.08 + flail * w * 0.6],
      armLoL: [-0.12 + flail * w2 * 0.6 + cheer * (0.35 + wave * 0.35) + fear * 0.7, -0.15],
      armLoR: [0.12 - flail * w * 0.6 - cheer * (0.35 - wave * 0.35) - fear * 0.7, -0.15],
      legUpL: [0.05 - s.z * 0.45, slow * 0.10 - s.x + flail * w * 0.95],
      legUpR: [-0.05 - s.z * 0.45, -slow * 0.10 - s.x - flail * w * 0.95],
      legLoL: [0, 0.12 + flail * (0.5 + w2 * 0.5)],
      legLoR: [0, 0.12 + flail * (0.5 - w2 * 0.5)],
      torso: [-s.z * 0.35, -s.x * 0.3],
      head: [-s.z * 0.45 + (mood === "ko" ? 0.26 : 0), mood === "ko" ? 0.18 : -this.look.y * 0.12]
    };
    for (const [key, limb] of Object.entries(this.limbs)) {
      const [tz, tx] = T[key];
      const k = key === "head" || key === "torso" ? 60 : 70;
      for (let left = Math.min(dt, 0.05); left > 0; left -= 1 / 120) {
        const h = Math.min(left, 1 / 120);
        limb.vz += ((tz - limb.z) * k - limb.vz * 6.5) * h;
        limb.vx += ((tx - limb.x) * k - limb.vx * 6.5) * h;
        limb.z += limb.vz * h;
        limb.x += limb.vx * h;
      }
      n[key].rotation.z = limb.z;
      n[key].rotation.x = limb.x;
    }
    n.head.rotation.y = this.look.x * 0.32 * (this.ko ? 0 : 1);

    n.torso.scale.setScalar(this.grow.torso);
    for (const side of ["L", "R"]) {
      n[`armUp${side}`].scale.setScalar(this.grow.arms);
      n[`legUp${side}`].scale.setScalar(this.grow.legs);
    }
    n.head.position.y = this.home.head.y + this.offset.head;
    n.hat.position.y = this.home.hat.y + this.offset.hat;
    n.hat.rotation.z = Math.sin(Math.min(1, this.offset.hat) * Math.PI) * 0.25;

    // face
    this.blink -= dt;
    if (this.blink < -0.13) this.blink = 1.6 + Math.random() * 3.6;
    const target = {
      idle: { lid: -46, brow: 0.012, tilt: 0.02, mouth: 0.45 },
      happy: { lid: -34, brow: 0.05, tilt: 0.12, mouth: 1.25 },
      scared: { lid: -78, brow: 0.075, tilt: 0.34, mouth: 1.15 },
      panic: { lid: -84, brow: 0.095, tilt: 0.42, mouth: 1.6 },
      ko: { lid: -30, brow: 0.0, tilt: 0.3, mouth: 0.9 }
    }[mood];
    const f = this.f;
    f.lid = damp(f.lid, target.lid, 14, dt);
    f.brow = damp(f.brow, target.brow, 12, dt);
    f.browTilt = damp(f.browTilt, target.tilt, 12, dt);
    f.mouth = damp(f.mouth, target.mouth + (flail ? w * 0.25 : 0), 14, dt);
    const lid = this.blink < 0 && !this.ko ? 62 : f.lid;
    n.lidL.rotation.x = n.lidR.rotation.x = MathUtils.degToRad(lid);
    n.browL.position.y = this.home.browL.y + f.brow;
    n.browR.position.y = this.home.browR.y + f.brow;
    n.browL.rotation.z = -f.browTilt;
    n.browR.rotation.z = f.browTilt;
    n.mouth.scale.y = f.mouth;
    n.moustache.rotation.z = Math.sin(now * 2.3) * 0.015 + (cheer ? wave * 0.05 : 0);
    n.moustache.position.y = this.home.moustache.y + (f.mouth - 0.5) * 0.012;
    const px = clamp(this.look.x, -1, 1) * 0.34;
    const py = clamp(this.look.y, -1, 1) * -0.26;
    for (const p of [n.pupilL, n.pupilR]) p.rotation.set(py, px, 0);

    this.shake = Math.max(0, this.shake - dt * 3.2);
  }
}
