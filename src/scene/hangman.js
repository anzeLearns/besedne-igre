import { Box3, Group, MathUtils, Matrix4, Vector3 } from "../../vendor/three.js";
import { Boards } from "./boards.js";
import { addInk, prepareMaterials } from "./look.js";
import { Paint } from "./paint.js";
import { Outline, Rope } from "./rope.js";
import { LANDS, clamp, damp, ease } from "./tween.js";

// What every mistake adds. With the last one the trapdoor opens.
const STAGES = {
  8: [["base"], ["pole"], ["beam", "support"], ["rope"], ["head"], ["torso"], ["arms"], ["legs", "face"]]
};
export const PART_ORDER = ["base", "pole", "beam", "support", "rope", "head", "torso", "arms", "legs", "face"];

export function partsFor(wrong, max) {
  return new Set((STAGES[max] || STAGES[8]).slice(0, wrong).flat());
}

// The beam is higher than in the model, so that the tallest hat fits under it.
export const LIFT = 0.78;
const DECK = 0.62;
const HOOK = new Vector3(0.17, 4.07 + LIFT, -0.02); // where the rope leaves the beam
const AIR = 0.42; // under his soles while he hangs above the closed trapdoor
const SAG = 0.12; // and so much deeper when it opens
const FRONT = 0.24; // he is a little in front of the beam; the rope comes down behind him
const KNOT = new Vector3(0, 0.111, -0.493); // where the rope goes into the knot, from his neck
const LOOP = 0.92; // from the end of the rope to the middle of the waiting noose
const FREE = new Vector3(-0.3, 0, 1.42); // where he lands when he is free: on the ground in front
const FACE = ["hat", "eyeL", "eyeR", "pupilL", "pupilR", "lidL", "lidR", "browL", "browR", "moustache", "mouth", "smile", "koL", "koR"];
// Held in the hand: how he raises his upper and lower arm to show it (in radians).
const HELD = { fraca: [0.35, 0.79], zlica: [0.35, 0.79], kij: [0.35, 0.79], banana: [0.44, 0.96], zlati: [0.44, 0.96], laso: [0.44, 0], ponev: [0.35, 0.79], marela: [0.35, 0.79] };
const AIMED = ["zlati", "banana"]; // never pointed at anybody, so they are put away for a fight
const GALLOWS = ["base", "trapL", "trapR", "pole", "beam", "support"];
const ROPE = ["ropeTop", "ropeLine", "nooseOpen", "nooseNeck"];
export const NO_INK = /^(eye|pupil|lid|tufts|ko)/;
const LOOKS = {
  idle: { lid: -51, brow: 0, tilt: 0, mouth: 1 },
  happy: { lid: -47, brow: 0.05, tilt: -0.06, mouth: 1.1 },
  scared: { lid: -80, brow: 0.05, tilt: 0.14, mouth: 1.25 },
  panic: { lid: -86, brow: 0.07, tilt: 0.2, mouth: 1.4 },
  ko: { lid: -30, brow: -0.045, tilt: -0.05, mouth: 0.8 }
};

// The box around the solid parts of a node, seen from the node itself.
function extent(node, box = new Box3(), at = new Matrix4()) {
  const p = new Vector3();
  if (node.isMesh && node.name !== "ink") {
    const { position } = node.geometry.attributes;
    for (let i = 0; i < position.count; i += 1) box.expandByPoint(p.fromBufferAttribute(position, i).applyMatrix4(at));
  }
  for (const child of node.children) {
    child.updateMatrix();
    extent(child, box, at.clone().multiply(child.matrix));
  }
  return box;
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
    this.now = 0;
    this.blink = 2;
    this.trap = 0;
    this.trapTarget = 0;
    this.trapV = 0;
    this.ko = false;
    this.ink = lite ? 0.02 : 0.017;
    prepareMaterials(gltfScene, lite);
    for (const child of [...gltfScene.children]) if (!NO_INK.test(child.name)) addInk(child, this.ink);

    const n = (this.nodes = {});
    [...gltfScene.children].forEach((child) => (n[child.name] = child));

    this.paint = new Paint();
    for (const name of GALLOWS) this.paint.dyeAll(n[name], "wood");
    for (const name of ROPE) this.paint.dyeAll(n[name], "rope");
    // Whose meshes hang on the nodes: his now, and hers as soon as she is there.
    this.who = "kavboj";
    this.figures = { kavboj: Object.fromEntries(Object.entries(n).filter(([name]) => ![...GALLOWS, ...ROPE, "tufts"].includes(name)).map(([name, node]) => [name, [...node.children]])) };

    // Its shadow would hide the face; the soft one under the brim is painted on.
    n.hat.traverse((node) => (node.castShadow = false));

    // gallows
    for (const name of ["base", "tufts", "trapL", "trapR", "pole", "beam", "support", "ropeTop"]) this.root.add(n[name]); // the rope itself is in rope.js

    const stretch = 1 + LIFT / (n.beam.position.y - n.pole.position.y);
    n.pole.scale.y = stretch;
    for (const name of ["beam", "support", "ropeTop"]) n[name].position.y += LIFT;

    // The noose waits on a pendulum of its own.
    this.waiting = new Group();
    this.waiting.position.copy(HOOK);
    this.waiting.add(n.nooseOpen);
    // hook -> swing -> body -> neck -> everything else
    this.swing = new Group();
    this.swing.position.copy(HOOK);
    this.body = new Group();
    this.neck = new Group();
    this.root.add(this.waiting, this.swing);
    this.swing.add(this.body);
    this.body.add(this.neck);
    this.neck.add(n.nooseNeck);

    const neckY = n.head.position.y;
    const hang = (parent, child, origin) => {
      child.position.sub(origin);
      parent.add(child);
    };
    const neckOrigin = new Vector3(0, neckY, 0);
    for (const name of FACE) hang(n.head, n[name], n.head.position.clone());
    hang(this.neck, n.head, neckOrigin);
    for (const side of ["L", "R"]) {
      const frame = new Group();
      frame.position.copy(n[`pupil${side}`].position);
      const slant = new Group();
      slant.rotation.z = side === "L" ? -0.26 : 0.26;
      n.head.add(frame.add(slant));
      frame.add(n[`pupil${side}`]);
      slant.add(n[`lid${side}`]);
      n[`pupil${side}`].position.setScalar(0);
      n[`lid${side}`].position.setScalar(0);
    }
    const torsoAt = n.torso.position.clone();
    for (const side of ["L", "R"]) {
      hang(n[`armUp${side}`], n[`armLo${side}`], n[`armUp${side}`].position.clone());
      hang(n[`legUp${side}`], n[`legLo${side}`], n[`legUp${side}`].position.clone());
      hang(n.torso, n[`armUp${side}`], torsoAt);
      hang(n.torso, n[`legUp${side}`], torsoAt);
    }
    hang(n.torso, n.scarf, torsoAt);
    hang(this.neck, n.torso, neckOrigin);

    // Rope and boards look like the ones in the model and use the same materials.
    const solid = (node) => node.isMesh ? node : node.children.map((child) => (child.name === "ink" ? null : solid(child))).find(Boolean);
    const ink = n.nooseOpen.getObjectByName("ink").material;
    this.rope = new Rope(solid(n.nooseOpen).material, ink, this.ink);
    this.boards = new Boards(solid(n.trapL).material, ink, this.ink);
    this.root.add(this.rope.group, this.boards.group);
    this.boards.group.position.set(HOOK.x, DECK, FRONT);

    // The rope keeps clear of his head, his hat, his moustache (or her hair) and his back.
    this.outlines = new Map();
    this.places = Object.fromEntries(["head", "torso"].map((name) => [name, { to: new Matrix4(), back: new Matrix4() }]));
    this.rope.things = ["head", "head", "head", "torso"].map((name) => ({ outline: null, ...this.places[name] }));
    this.from = new Vector3();
    this.to = new Vector3();

    this.home = {};
    for (const [name, node] of Object.entries(n)) this.home[name] = node.position.clone();
    this.outfit = {};
    this.measure();
    this.offset = { base: 0, pole: 0, head: 0, hat: 0 };
    this.grow = { beam: 1, support: 1, rope: 1, torso: 1, arms: 1, legs: 1 };
    this.beamTilt = 0;

    // Standing: where, how high his soles are, and how fast they fall.
    this.standing = false;
    this.place = new Vector3(HOOK.x, 0, FRONT);
    this.feet = DECK;
    this.fallV = 0;
    this.squash = 0;
    this.squashV = 0;
    this.balance = 0; // arms out after a jolt
    this.sag = 0;
    this.sagV = 0;
    // Turning in the wardrobe.
    this.turned = 0;
    this.turnV = 0;
    this.turnGoal = 0;
    this.touchedAt = -10;

    this.s = { z: 0, vz: 0, x: 0, vx: 0, tw: 0, vtw: 0, st: 0, vst: 0 };
    this.limbs = ["armUpL", "armUpR", "armLoL", "armLoR", "legUpL", "legUpR", "legLoL", "legLoR", "torso", "head"]
      .map((name) => ({ name, node: n[name], stiff: name === "head" || name === "torso" ? 60 : 70, z: 0, vz: 0, x: 0, vx: 0, tz: 0, tx: 0 }));
    this.limb = Object.fromEntries(this.limbs.map((limb) => [limb.name, limb]));
    this.f = { lid: -51, brow: 0, browTilt: 0, mouth: 1 };
    this.applyVisibility();
  }

  // Her model has the same nodes in the same places as his, only with other meshes.
  // `heroine.glb` calls her hair `moustache`, because it takes that place.
  addFigure(who, scene) {
    const figure = (this.figures[who] = {});
    for (const node of [...scene.children]) {
      if (!NO_INK.test(node.name)) addInk(node, this.ink);
      if (node.name === "hat") node.traverse((child) => (child.castShadow = false));
      figure[node.name] = [...node.children];
    }
    figure.fist &&= scene.getObjectByName("fist");
    figure.fist?.position.setScalar(0); // like the things in the wardrobe
  }

  become(who) {
    const figure = this.figures[who];
    if (!figure || this.who === who) return;
    for (const [name, meshes] of Object.entries(this.figures[this.who])) if (name !== "fist") this.nodes[name].remove(...meshes);
    for (const [name, meshes] of Object.entries(figure)) if (name !== "fist") this.nodes[name].add(...meshes);
    this.who = who;
    this.measure();
  }

  // Everything that depends on the shape of the one who hangs here. Call it again after
  // other meshes were put under the same nodes; the pose of the moment does not matter.
  measure() {
    const n = this.nodes;
    const { home } = this;
    let sole = 0;
    for (const side of ["L", "R"]) {
      const leg = new Vector3().add(home.torso).add(home[`legUp${side}`]).add(home[`legLo${side}`]);
      sole = Math.min(sole, leg.y + extent(n[`legLo${side}`]).min.y);
      // Pupils and lids are modelled on a unit ball and take the shape of the eye here.
      extent(n[`eye${side}`]).getSize(n[`pupil${side}`].parent.scale).multiplyScalar(0.503);
    }
    this.tall = -sole; // from the soles to the neck
    this.hip = -home.legUpL.y;
    this.hangs = DECK + AIR + this.tall; // his neck while he hangs
    this.open = HOOK.y - this.hangs - LOOP; // the rope of the waiting noose
    this.slack = HOOK.y - (DECK + this.tall + KNOT.y) + 0.42; // with no board left he still has some rope to spare

    const skip = new Set(Object.values(n));
    const own = (child) => !skip.has(child);
    const upright = new Matrix4();
    const [head, , , torso] = this.rope.things;
    head.outline = new Outline(-0.3).add(n.head, upright, own).finish();
    torso.outline = new Outline(-1.4).add(n.torso, upright, own).add(n.scarf, new Matrix4().setPosition(home.scarf), this.came()).finish();
    this.outlines.clear();
    this.wrap();
    this.lay = true;
  }

  // Tells what somebody came with from what is put on from the wardrobe.
  came() {
    const worn = new Set(Object.values(this.items || {}));
    return (child) => !worn.has(child);
  }

  // The rope goes around what is worn on the head now.
  wrap() {
    const [, hat, moustache] = this.rope.things;
    hat.outline = this.outline("hat", this.itemOn("hat"));
    moustache.outline = this.outline("moustache", this.itemOn("moustache"));
  }

  // What is worn in a place; her hair is where he has his moustache.
  itemOn(slot) {
    const kind = slot === "moustache" && this.outfit.who === "kavbojka" ? "hair" : slot;
    return this.items?.[`${kind}_${this.outfit[kind]}`];
  }

  // `items` are the nodes of the wardrobe files, `look` is { who, hat, moustache or hair,
  // scarf, weapon }; whatever is missing shows what they came with.
  addWardrobe(scene) {
    this.items ||= {};
    for (const node of [...scene.children]) {
      addInk(node, this.ink);
      node.position.setScalar(0);
      if (node.name.startsWith("hat")) node.traverse((child) => (child.castShadow = false));
      this.items[node.name] = node;
    }
    this.dress(this.outfit);
  }

  dress(look = {}) {
    this.outfit = look;
    this.become(look.who || "kavboj");
    for (const slot of ["hat", "moustache", "scarf"]) {
      const holder = this.nodes[slot];
      const item = this.itemOn(slot);
      for (const child of [...holder.children]) {
        if (Object.values(this.items || {}).includes(child)) holder.remove(child);
        else child.visible = !item;
      }
      if (item) holder.add(item);
    }
    this.wrap();
    // A weapon in the hand needs a closed fist; the others hang on his belt.
    const { armLoL, torso } = this.nodes;
    const weapon = this.facing && AIMED.includes(look.weapon) ? null : this.itemOn("weapon");
    const fist = this.figures[this.who].fist || this.items?.fist;
    this.held = weapon && HELD[look.weapon];
    for (const node of Object.values(this.items || {})) if (node.name === "fist" || node.name.startsWith("weapon")) node.removeFromParent();
    for (const figure of Object.values(this.figures)) figure.fist?.removeFromParent();
    for (const child of armLoL.children) child.visible = !this.held;
    if (this.held) armLoL.add(fist);
    // Her waist is slimmer than his, and so is the belt.
    const slim = this.who === "kavbojka" && !this.held ? 0.87 : 1;
    weapon?.scale.set(slim, 1, slim);
    if (weapon) (this.held ? armLoL : torso).add(weapon);
  }

  // Measured once for each hat or moustache, in a free moment before it is worn.
  outline(slot, item) {
    const node = item || this.nodes[slot];
    if (!this.outlines.has(node)) {
      const at = new Matrix4().setPosition(this.home[slot]);
      this.outlines.set(node, new Outline(-0.3).add(node, at, this.came()).finish());
    }
    return this.outlines.get(node);
  }

  // Somebody stands in front of him, or not any more.
  face(on) {
    this.facing = on;
    this.dress(this.outfit);
  }

  // The hat he owns, also while somebody else is wearing it.
  hatClone(id) {
    const hat = new Group();
    const item = this.items?.[`hat_${id}`];
    if (item) hat.add(item.clone());
    else this.nodes.hat.children.filter((child) => !Object.values(this.items || {}).includes(child)).forEach((child) => hat.add(child.clone()));
    hat.traverse((node) => (node.visible = true));
    return hat;
  }

  // ---------------------------------------------------------- the fight
  // He stands on a pile of boards with the noose loose around his neck. `free`: he has
  // won and is out of it. Everything is in its place at once.
  fight(left, { free = false } = {}) {
    this.stand(true);
    this.free = free;
    this.boards.group.visible = true;
    this.boards.set(left);
    this.noosed = !free;
    this.place.copy(free ? FREE : this.boards.group.position);
    this.feet = free ? FREE.y : DECK + this.boards.top;
    this.applyVisibility();
    this.lay = true;
  }

  leaveFight() {
    this.tweens.clear("fight");
    this.free = false;
    this.stand(false);
    this.boards.group.visible = false;
    this.noosed = this.visible.has("head");
    this.applyVisibility();
  }

  stand(on) {
    this.standing = on;
    this.place.set(HOOK.x, 0, 0);
    this.feet = DECK;
    this.fallV = this.squash = this.squashV = this.balance = 0;
    this.sag = this.sagV = 0;
    this.lay = true;
    this.applyVisibility();
  }

  // One board less, and down he goes with the rest of the pile.
  pull(left) {
    const { boards } = this;
    while (boards.left > left) {
      boards.pull(-DECK);
      const p = new Vector3(HOOK.x, DECK + 0.05, FRONT + 0.5);
      this.fx.puff(this.root.localToWorld(p), 0.55, 6);
    }
    const last = !boards.left;
    if (last) this.fallV = 1.75; // a last hop, and then the planks
    this.balance = last ? 1.5 : 1;
    this.push((boards.left % 2 ? 1 : -1) * (last ? 2.4 : 1.7), 0.3);
    this.shake = Math.max(this.shake, 0.3);
  }

  // The noose opens and goes up, and he jumps down to the ground in front.
  release() {
    if (this.free) return;
    this.free = true;
    this.noosed = false;
    this.grow.rope = 0.14;
    this.push(1.8, 0.6);
    this.applyVisibility();
    this.lay = true;
    this.fx.puff(this.neck.getWorldPosition(new Vector3()), 0.7, 7);
    const from = this.place.clone();
    const start = this.feet;
    const add = (delay, duration, fn, done) => this.tweens.add({ tag: "fight", delay, duration, fn, done });
    add(0, 0.2, (t) => (this.crouch = Math.sin((Math.PI * t) / 2) * 0.16));
    add(0.2, 0.62, (t) => {
      this.jumping = t < 1;
      this.crouch = 0.16 * (1 - Math.min(1, t * 5));
      this.place.lerpVectors(from, FREE, t);
      this.feet = start + (FREE.y - start) * t + 4 * 0.95 * t * (1 - t);
    }, () => this.land(5));
    add(0.55, 1.1, (t) => (this.grow.rope = 0.14 + 0.86 * ease.elastic(t)));
  }

  land(speed) {
    this.fallV = 0;
    this.squashV += Math.min(3.2, speed * 0.9);
    if (speed < 1.4) return;
    this.shake = Math.max(this.shake, 0.55);
    this.fx.puff(this.root.localToWorld(new Vector3(this.place.x, this.feet + 0.08, this.place.z + 0.3)), 0.9, 10, true);
  }

  // Something new falls onto his head, past the beam; until then he is without a hat.
  dropHat(delay = 0, height = 2.4) {
    this.offset.hat = 20;
    this.tweens.add({ tag: "hangman", delay, duration: 0.55, fn: (t) => (this.offset.hat = height * (1 - ease.drop(t))) });
  }

  // ---------------------------------------------------------- the wardrobe
  pose(on) {
    this.posing = on;
    this.turned = this.turnV = this.turnGoal = 0;
    this.touchedAt = -10;
    this.crouch = 0;
    this.jumping = false;
    this.tweens.clear("fight");
    this.boards.group.visible = false;
    this.free = false;
    this.stand(on);
    if (on) this.feet = 0; // on the ground, where his shadow is
  }

  // Dragged sideways by so many pixels: he follows slowly and turns on a little.
  turn(dx) {
    this.turnGoal = (this.steer === "drag" ? this.turnGoal : this.turned) + dx * 0.011;
    this.touchedAt = this.now;
    this.steer = "drag";
  }

  turnTo(angle) {
    this.turnGoal = angle;
    this.touchedAt = this.now;
    this.steer = "to";
  }

  spin(dt, now) {
    const since = now - this.touchedAt;
    const front = Math.round(this.turned / (Math.PI * 2)) * Math.PI * 2;
    if (since > 3.5) this.turnV = damp(this.turnV, clamp((front - this.turned) * 2, -1.7, 1.7), 4, dt);
    else if (this.steer === "to") this.turnV = damp(this.turnV, clamp((this.turnGoal - this.turned) * 5, -3.4, 3.4), 12, dt);
    else if (since < 0.12) this.turnV = damp(this.turnV, clamp((this.turnGoal - this.turned) * 14, -6, 6), 28, dt);
    else {
      this.steer = "";
      this.turnV = damp(clamp(this.turnV, -3.1, 3.1), 0, 2.2, dt);
    }
    this.turned += this.turnV * dt;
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
    n.ropeTop.visible = v.has("rope");
    this.rope.group.visible = v.has("rope");
    n.nooseOpen.visible = v.has("rope") && !this.noosed;
    n.nooseNeck.visible = v.has("rope") && Boolean(this.noosed);
    n.head.visible = v.has("head");
    n.torso.visible = v.has("torso");
    for (const side of ["L", "R"]) {
      n[`armUp${side}`].visible = v.has("arms");
      n[`legUp${side}`].visible = v.has("legs");
      n[`ko${side}`].visible = this.ko;
      for (const part of ["eye", "pupil", "lid"]) n[part + side].visible = !this.ko;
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
      if (this.ko) this.setMood("ko");
      else if (this.mood === "ko" || this.mood === "panic") this.setMood("idle");
      this.fx.stars(this.ko ? this.nodes.head : null);
      Object.keys(this.offset).forEach((k) => (this.offset[k] = 0));
      Object.keys(this.grow).forEach((k) => (this.grow[k] = 1));
      this.beamTilt = 0;
      this.trapTarget = this.trap = this.ko ? 1 : 0;
      this.trap *= 1.75;
      this.sag = this.trapTarget;
      this.trapV = this.sagV = 0;
      this.lay = true;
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
    this.sag = this.sagV = 0;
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
    const add = (duration, fn, done, later = 0) => this.tweens.add({ tag: "hangman", delay: delay + later, duration, fn, done });
    const show = () => {
      if (this.visible.has(part)) return;
      this.visible.add(part);
      this.lay = part === "rope";
      this.applyVisibility();
    };
    const p = new Vector3();
    const thud = (x, y, z, size, count, shake) => {
      this.fx.puff(this.root.localToWorld(p.set(x, y, z)), size, count, true);
      this.shake = Math.max(this.shake, shake);
    };

    if (part === "base" || part === "pole") {
      // From just above the picture, so that it is seen at once.
      const height = part === "base" ? 4.4 : 2.4;
      let hit = false;
      this.offset[part] = height;
      add(0.55, (t) => {
        show();
        this.offset[part] = height * (1 - ease.drop(t));
        if (hit || t < LANDS) return;
        hit = true;
        if (part === "base") [-1.1, 0, 1.1].forEach((x) => thud(x, 0.05, 0.9, 1.1, 5, 0.9));
        else thud(-1.34, 0.7, 0.1, 0.8, 6, 0.6);
      });
    } else if (part === "beam") {
      this.beamTilt = 1.25;
      this.grow.beam = 0.01;
      add(0.5, (t) => {
        show();
        this.beamTilt = 1.25 * (1 - ease.back(t));
        this.grow.beam = Math.max(0.01, ease.out(Math.min(1, t * 2)));
      }, () => (this.shake = Math.max(this.shake, 0.35)));
    } else if (part === "support") {
      this.grow.support = 0.01;
      add(0.4, (t) => {
        show();
        this.grow.support = Math.max(0.01, ease.back(t));
      }, () => thud(-0.5, 4.0 + LIFT, 0, 0.45, 4, 0.2));
    } else if (part === "rope") {
      this.grow.rope = 0.05;
      add(0.75, (t) => {
        show();
        this.grow.rope = Math.max(0.05, ease.elastic(t));
      });
      add(0.01, () => {}, () => this.push(1.6, 0.4), 0.2);
    } else if (part === "head") {
      this.offset.head = 3.4;
      this.offset.hat = 3;
      add(0.38, (t) => {
        show();
        this.offset.head = 3.4 * (1 - t * t);
      }, () => {
        // Caught: from now on the noose is around his neck.
        this.noosed = true;
        this.lay = true;
        this.applyVisibility();
        this.fx.puff(this.neck.getWorldPosition(p), 0.5, 5);
        this.push(0.9, 0.5, 0.6, -2.6);
        this.shake = Math.max(this.shake, 0.3);
      });
      add(0.5, (t) => (this.offset.hat = 3 * (1 - ease.drop(t))), null, 0.3);
    } else if (part === "torso" || part === "arms" || part === "legs") {
      this.grow[part] = 0.01;
      add(0.45, (t) => {
        show();
        this.grow[part] = Math.max(0.01, ease.back(t));
      });
      add(0.01, () => {}, () => {
        this.push(part === "arms" ? -1.0 : 0.7, 0.3, 0.3, -1.6);
        this.fx.puff(this.nodes.torso.getWorldPosition(p), 0.6, 6);
      }, 0.1);
    } else if (part === "face") {
      add(0.01, () => {}, () => this.finale(), 0.25);
    }
  }

  // Trapdoor bangs open, he falls until the rope is taut, hat flies, stars circle.
  finale() {
    this.visible.add("face");
    this.trapTarget = 1;
    this.shake = 0.9;
    this.mood = "panic";
    this.moodUntil = Infinity;
    this.push(1.4, 0.8, 3.0, -4);
    this.tweens.add({ tag: "hangman", delay: 0.12, duration: 0.8, fn: (t) => (this.offset.hat = 0.05 * Math.sin(Math.PI * t)) });
    this.tweens.add({ tag: "hangman", delay: 1.05, duration: 0.01, fn() {}, done: () => {
      this.ko = true;
      this.mood = "ko";
      this.offset.hat = 0;
      this.applyVisibility();
      this.push(1.2, 0, -1.2, -2);
      this.fx.stars(this.nodes.head);
    } });
  }

  // ---------------------------------------------------------- per frame
  update(dt, now) {
    this.now = now;
    if (now > this.moodUntil) this.setMood("idle", 0, now);
    const n = this.nodes;
    const { s, mood, body, neck, standing } = this;
    const calm = this.calm ? 0.35 : 1;
    const wind = Math.sin(now * 0.9) * 0.10 + Math.sin(now * 0.37 + 1) * 0.08;

    for (let left = dt; left > 0; left -= 1 / 120) {
      const h = Math.min(left, 1 / 120);
      s.vz += (-(8.5 + 60 * Math.max(0, Math.abs(s.z) - 0.2)) * s.z - s.vz + wind * 1.6 * calm) * h;
      s.vx += (-(9.5 + 60 * Math.max(0, Math.abs(s.x) - 0.12)) * s.x - 1.3 * s.vx + wind * 0.5 * calm) * h;
      s.vtw += (-(6 + 40 * Math.max(0, Math.abs(s.tw) - 0.5)) * s.tw - 1.3 * s.vtw + Math.sin(now * 0.6) * 0.5 * calm) * h;
      s.vst += (-170 * s.st - 6.5 * s.vst) * h;
      s.z += s.vz * h * calm;
      s.x += s.vx * h * calm;
      s.tw += s.vtw * h * calm;
      s.st += s.vst * h * calm;
      this.trapV += ((this.trapTarget * 1.75 - this.trap) * 90 - this.trapV * 7) * h;
      this.trap += this.trapV * h;
      this.sagV += ((this.trapTarget - this.sag) * 110 - this.sagV * 9) * h;
      this.sag += this.sagV * h;
      this.squashV += (-240 * this.squash - 15 * this.squashV) * h;
      this.squash += this.squashV * h * calm;
      if (standing && !this.jumping) this.fall(h);
    }
    this.balance = damp(this.balance, 0, 2.4, dt);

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
    if (this.boards.group.visible) {
      this.boards.gap = Math.max(0, this.feet - DECK - this.boards.top) * (this.free ? 0 : 1);
      this.boards.update(dt);
    }

    const flail = mood === "panic" ? 1 : 0;
    const cheer = mood === "happy" ? 1 : 0;
    const fear = mood === "scared" ? 1 : 0;
    const w = Math.sin(now * 17);
    const w2 = Math.sin(now * 17 + 2);
    const slow = Math.sin(now * 1.6);
    const wave = Math.sin(now * 11);
    const jolt = this.balance * calm;

    // Hanging he swings as one piece from the beam; standing he leans from the hips.
    const stretch = s.st > 0 ? s.st * 0.3 : s.st;
    const rope = this.open * this.grow.rope - stretch;
    this.waiting.rotation.set(s.x, s.tw, s.z);
    n.nooseOpen.position.y = -rope;
    n.nooseOpen.scale.setScalar(clamp(this.grow.rope, 0.01, 1));
    if (standing) {
      if (this.posing) this.spin(dt, now);
      this.swing.rotation.set(0, 0, 0);
      const flat = 1 - clamp(this.squash, -0.12, 0.3) * 0.5;
      const hop = this.free && !this.jumping && cheer ? Math.abs(Math.sin(now * 6.5)) * 0.1 * calm : 0;
      body.position.set(this.place.x - HOOK.x, this.feet + this.tall * flat + hop - HOOK.y, this.place.z - HOOK.z);
      body.rotation.y = this.turned + s.tw * (this.posing ? 0 : 0.2);
      body.scale.set(2 - flat, flat, 2 - flat);
      neck.rotation.z = s.z * (this.posing ? 0.1 : 0.42);
    } else {
      this.swing.rotation.set(s.x, 0, s.z);
      body.position.set(0, this.hangs - HOOK.y + stretch - this.sag * SAG, FRONT - HOOK.z);
      body.rotation.y = s.tw;
      body.scale.setScalar(1);
      neck.rotation.z = 0;
    }

    // Where the arms and legs want to be; they follow with their own inertia.
    const { limb } = this;
    const aim = (part, z, x) => {
      part.tz = z;
      part.tx = x;
    };
    const drag = standing ? -neck.rotation.z : -s.z;
    const out = jolt * 1.05;
    const beat = Math.sin(now * 13) * 0.35 * jolt;
    aim(limb.armUpL, drag * 0.8 + flail * (0.9 + w * 0.7) + cheer * (1.5 + wave * 0.25) + fear * 0.35 + out + beat, slow * 0.08 + flail * w2 * 0.6);
    aim(limb.armUpR, drag * 0.8 - flail * (0.9 + w2 * 0.7) - cheer * (1.5 - wave * 0.25) - fear * 0.35 - out + beat, -slow * 0.08 + flail * w * 0.6);
    aim(limb.armLoL, flail * w2 * 0.6 + cheer * (0.35 + wave * 0.35) + fear * 0.7 * (1 - Math.min(1, jolt)), 0);
    aim(limb.armLoR, -flail * w * 0.6 - cheer * (0.35 - wave * 0.35) - fear * 0.7 * (1 - Math.min(1, jolt)), 0);
    aim(limb.legUpL, -s.z * 0.45, slow * 0.10 - s.x + flail * w * 0.95);
    aim(limb.legUpR, -s.z * 0.45, -slow * 0.10 - s.x - flail * w * 0.95);
    aim(limb.legLoL, 0, flail * (0.5 + w2 * 0.5));
    aim(limb.legLoR, 0, flail * (0.5 - w2 * 0.5));
    aim(limb.torso, drag * 0.35, standing ? slow * 0.012 : -s.x * 0.3);
    aim(limb.head, drag * 0.45 + (mood === "ko" ? 0.26 : 0), mood === "ko" ? 0.18 : -this.look.y * 0.12);
    if (this.held) {
      // The hand with the weapon stays clear of his head and his body.
      const [up, lo] = this.held;
      const show = this.posing ? 1 : Math.max(cheer, flail * 0.8, fear * 0.5);
      aim(limb.armUpL, Math.max(-0.08, drag * 0.8 * (1 - show) + show * (up + slow * 0.02)), 0);
      aim(limb.armLoL, show * (lo + slow * 0.03 + (cheer + flail) * wave * 0.12), 0);
    }
    for (const part of this.limbs) {
      for (let left = dt; left > 0; left -= 1 / 120) {
        const h = Math.min(left, 1 / 120);
        part.vz += ((part.tz - part.z) * part.stiff - part.vz * 6.5) * h;
        part.vx += ((part.tx - part.x) * part.stiff - part.vx * 6.5) * h;
        part.z += part.vz * h;
        part.x += part.vx * h;
      }
      part.node.rotation.z = part.z;
      part.node.rotation.x = part.x;
    }
    if (standing) this.plant(now, fear * (this.posing ? 0 : calm), slow * calm);
    else neck.position.set(0, 0, 0);
    // From behind he does not look after the pointer.
    const facing = Math.max(0, Math.cos(this.turned));
    n.head.rotation.y = this.look.x * 0.32 * (this.ko ? 0 : facing);

    n.torso.scale.setScalar(this.grow.torso);
    n.armUpL.scale.setScalar(this.grow.arms);
    n.armUpR.scale.setScalar(this.grow.arms);
    n.legUpL.scale.setScalar(this.grow.legs);
    n.legUpR.scale.setScalar(this.grow.legs);
    // Whatever comes from above comes from the front, not through the beam.
    n.head.position.y = this.home.head.y + this.offset.head;
    n.head.position.z = this.home.head.z + Math.min(1.3, this.offset.head * 1.1);
    n.hat.position.y = this.home.hat.y + this.offset.hat;
    n.hat.position.z = this.home.hat.z + Math.min(1.3, this.offset.hat * (flail ? 1.8 : 1.1));
    n.hat.rotation.z = Math.sin(clamp(this.offset.hat, 0, 1) * Math.PI) * (flail ? 0.05 : 0.25);

    // face
    this.blink -= dt;
    if (this.blink < -0.13) this.blink = 1.6 + Math.random() * 3.6;
    const target = LOOKS[mood];
    const f = this.f;
    f.lid = damp(f.lid, target.lid, 14, dt);
    f.brow = damp(f.brow, target.brow, 12, dt);
    f.browTilt = damp(f.browTilt, target.tilt, 12, dt);
    f.mouth = damp(f.mouth, target.mouth + (flail ? w * 0.25 : 0), 14, dt);
    const lid = this.blink < 0 && !this.ko ? 62 : f.lid;
    n.lidL.rotation.x = MathUtils.degToRad(lid - 5);
    n.lidR.rotation.x = MathUtils.degToRad(lid + 4);
    n.browL.position.y = this.home.browL.y + f.brow;
    n.browR.position.y = this.home.browR.y + f.brow;
    n.browL.rotation.z = -f.browTilt;
    n.browR.rotation.z = f.browTilt;
    n.smile.visible = mood === "happy" || Boolean(this.posing);
    n.mouth.visible = !n.smile.visible;
    n.mouth.scale.y = n.smile.scale.y = f.mouth;
    // Her hair stays on her head when she smiles.
    const lip = this.who === "kavbojka" ? 0 : 1;
    n.moustache.rotation.z = (Math.sin(now * 2.3) * 0.015 + (cheer ? wave * 0.05 : 0)) * lip;
    n.moustache.position.y = this.home.moustache.y + (f.mouth - 1) * 0.03 * lip;
    const px = 0.12 + clamp(this.look.x * facing, -1, 1) * 0.3;
    const py = -0.16 - clamp(this.look.y * facing, -1, 1) * 0.24;
    n.pupilL.rotation.set(py, px, 0);
    n.pupilR.rotation.set(py, px, 0);

    if (this.visible.has("rope")) this.string(dt);
    this.shake = Math.max(0, this.shake - dt * 4.2);
  }

  // His soles fall until there is a board or the ground.
  fall(h) {
    const floor = this.free || this.posing ? 0 : DECK + (this.boards.group.visible ? this.boards.top : 0);
    if (this.feet <= floor && this.fallV <= 0) {
      this.feet = floor;
      this.fallV = 0;
      return;
    }
    this.fallV -= 8 * h;
    this.feet += this.fallV * h;
    if (this.feet > floor) return;
    this.feet = floor;
    this.land(-this.fallV);
  }

  // Both soles stay flat and in their place, whatever his hips and his chest do.
  plant(now, fear, slow) {
    const n = this.nodes;
    const { neck, hip } = this;
    const side = neck.rotation.z + n.torso.rotation.z;
    const lean = n.torso.rotation.x;
    const bend = clamp(this.squash * 1.6 + (this.crouch || 0) * 2.6 + (this.jumping ? 0.5 : 0) + 0.05, 0, 0.75);
    const knock = Math.sin(now * 21) * 0.035 * fear;
    neck.position.set(-hip * Math.sin(side) + slow * 0.012, hip * (Math.cos(side) - 1) - (this.crouch || 0) * 0.5, hip * Math.sin(lean) - bend * 0.06);
    n.legUpL.rotation.set(-lean - bend, 0, -side + 0.04 + knock);
    n.legUpR.rotation.set(-lean - bend, 0, -side - 0.04 + knock);
    n.legLoL.rotation.set(bend, 0, -0.04 - knock);
    n.legLoR.rotation.set(bend, 0, 0.04 - knock);
  }

  // The rope goes from the beam to the knot behind his neck, or to the waiting noose.
  string(dt) {
    const n = this.nodes;
    const { rope, from, to, places } = this;
    from.copy(HOOK);
    if (this.noosed) {
      const { head, torso } = places;
      for (const node of [this.swing, this.body, this.neck, n.head, n.torso]) node.updateMatrix();
      const at = head.back.multiplyMatrices(this.swing.matrix, this.body.matrix).multiply(this.neck.matrix);
      to.copy(KNOT).applyMatrix4(at);
      torso.back.multiplyMatrices(at, n.torso.matrix);
      at.multiply(n.head.matrix);
      head.to.copy(at).invert();
      torso.to.copy(torso.back).invert();
      rope.things[1].outline.lift = this.offset.hat;
    } else {
      this.waiting.updateMatrix();
      to.set(0, n.nooseOpen.position.y, 0).applyMatrix4(this.waiting.matrix);
    }
    rope.free = !this.noosed;
    const length = this.noosed && this.standing ? this.slack : 0;
    if (this.lay) rope.settle(from, to, length, dt ? 30 : 150);
    else rope.update(dt, from, to, length);
    this.lay = false;
  }
}
