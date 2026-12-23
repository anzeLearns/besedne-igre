import { Group, MeshBasicMaterial, Mesh, PlaneGeometry, Vector3 } from "../../vendor/three.js";
import { addInk, prepareMaterials } from "./look.js";
import { letterTexture, letterTile } from "./tiles.js";
import { clamp, damp, ease } from "./tween.js";

export const HOME = new Vector3(2.42, 0, 0.95); // where he stands, beside the gallows
const SIZE = 0.92;
const LOOT = ["Š", "A", "B", "E", "D", "Č", "R", "Ž", "I", "K", "O", "U", "N", "L"];
const NO_INK = /^(eyes|grin|gasp|shame)/;

// What all thieves have in common: they walk in, their pet steals a letter, they
// take the hat, and in the end their loot flies about. How each of them moves
// and loses is written in thieves.js, where `traits` says:
//   tree    which part hangs on which
//   perch   where the pet sits, and `petSize` and `petTurn`
//   crown   the part a stolen hat sits on, how high, how big
//   letterAt  where the letter lies on the tile in the pet's mouth
//   hidden  parts that are shown only after a defeat
export class Boss {
  static ink = (lite) => (lite ? 0.021 : 0.018);
  static inked = (scene) => scene.children.filter(({ name }) => !NO_INK.test(name.replace(/^jaka/, "pet")));

  constructor(scene, { lite, tweens, fx, calm }) {
    Object.assign(this, this.constructor.traits);
    this.tweens = tweens;
    this.fx = fx;
    this.calm = calm;
    this.root = new Group();
    this.root.scale.setScalar(SIZE);
    this.pet = new Group();
    this.pet.scale.setScalar(this.petSize);
    this.air = new Group(); // whatever flies about: tiles and a stolen hat
    this.parts = new Group();
    this.parts.add(this.root, this.pet, this.air);
    this.parts.visible = false;
    this.mood = "idle";
    this.moodUntil = 0;
    this.worry = 0;

    prepareMaterials(scene, lite);
    const n = (this.nodes = {});
    for (const child of [...scene.children]) {
      child.name = child.name.replace(/^jaka(.*)/, (_, part) => `pet${part}`);
      n[child.name] = child;
      if (!NO_INK.test(child.name)) addInk(child, Boss.ink(lite));
    }
    for (const name of Object.keys(n)) if (name.startsWith("hat")) n[name].traverse((node) => (node.castShadow = false)); // it would hide the face
    // From the outermost part inwards, while every position is still the one in the file.
    const at = Object.fromEntries(Object.entries(n).map(([name, node]) => [name, node.position.clone()]));
    const tree = { body: ["head", "armUpL", "armUpR"], armUpL: ["armLoL"], armUpR: ["armLoR"], ...this.tree };
    const hung = new Set();
    for (const [parent, names] of Object.entries(tree)) {
      for (const name of names) {
        n[name].position.copy(at[name]).sub(at[parent]);
        n[parent].add(n[name]);
        hung.add(name);
      }
    }
    for (const [name, node] of Object.entries(n)) if (!hung.has(name)) (name.startsWith("pet") ? this.pet : this.root).add(node);
    this.letter = new Mesh(new PlaneGeometry(0.2, 0.235), new MeshBasicMaterial({ map: letterTexture("A") })); // with a picture from the start: the same shader later
    this.letter.position.fromArray(this.letterAt.slice(0, 3));
    this.letter.rotation.z = this.letterAt[3];
    n.petTile.add(this.letter);

    this.home = {};
    for (const [name, node] of Object.entries(n)) this.home[name] = node.position.clone();
    this.owner = new Map(Object.values(n).map((node) => [node, node.parent]));
    this.a = { nod: 0, turn: 0, twirl: 0, reach: 0, brow: 0, bounce: 0 };
    this.flight = 0; // 0: the pet sits, 1: it is on its way
    this.turnOfPet = this.petTurn;
    this.loot = [];
    this.falling = [];
    this.reset();
  }

  wait(delay, done) {
    this.tweens.add({ tag: "boss", delay, duration: 0.01, fn() {}, done });
  }

  reset() {
    this.tweens.clear("boss");
    const n = this.nodes;
    for (const [name, node] of Object.entries(n)) {
      const parent = this.owner.get(node);
      if (node.parent !== parent) parent.add(node);
      node.position.copy(this.home[name]);
      node.rotation.set(0, 0, 0);
      node.scale.setScalar(1);
      node.visible = true;
    }
    for (const name of ["petTile", "eyesWide", ...this.hidden]) n[name].visible = false;
    this.air.clear();
    this.loot = [];
    this.falling = [];
    this.dropHat();
    this.root.position.copy(HOME);
    this.pet.position.copy(this.perch);
    this.flight = 0;
    this.worry = 0;
    this.beaten = false;
    this.walking = 0;
    this.away = 0;
    this.root.rotation.y = 0;
    this.setMood("idle");
  }

  setMood(mood, seconds, now = 0) {
    this.mood = mood;
    this.moodUntil = seconds ? now + seconds : Infinity;
  }

  // ---------------------------------------------------------- entrance and exit
  enter({ instant = false } = {}) {
    this.reset();
    this.parts.visible = this.root.visible = true;
    if (instant) return;
    this.root.position.x = HOME.x + 5;
    this.pet.position.copy(this.perch).add(this.petFrom);
    this.flight = 1;
    this.walking = 1;
    this.tweens.add({
      tag: "boss", delay: 0.35, duration: 1.15,
      fn: (t) => (this.root.position.x = HOME.x + 5 * (1 - ease.out(t))),
      done: () => {
        this.walking = 0;
        this.fx.puff(this.root.getWorldPosition(new Vector3()), 0.9, 8, true);
        this.setMood("gloat", 1.2, this.now);
      }
    });
    this.fly([this.pet.position.clone(), this.perch.clone().addScaledVector(this.petFrom, 0.3).add(new Vector3(0, 0.6, 0.5)), this.perch], 1.5, 0.5);
  }

  // With the hat on his head he laughs once more and is off, and his pet after him.
  escape(delay = 0) {
    this.tweens.add({ tag: "boss", delay, duration: 0.25, fn: (t) => (this.away = 1.1 * ease.inOut(t)) });
    this.tweens.add({
      tag: "boss", delay: delay + 0.2, duration: 1.3,
      fn: (t) => {
        this.walking = 1;
        this.root.position.x = HOME.x + 7.5 * t * t;
      },
      done: () => {
        this.walking = 0;
        this.root.visible = false;
      }
    });
    this.wait(delay + 0.2, () => this.fx.puff(this.root.getWorldPosition(new Vector3()), 0.8, 7, true));
    this.fly([this.pet.position.clone(), this.perch.clone().addScaledVector(this.petFrom, 0.5).add(new Vector3(0, 0.7, 0.5)), this.perch.clone().addScaledVector(this.petFrom, 1.6).add(new Vector3(3, 0, 0))], 1.5, delay + 0.35, () => (this.parts.visible = false));
  }

  // He helps with a jerk of his arm when a board goes.
  tug() {
    this.a.reach = Math.max(this.a.reach, 0.7);
  }

  leave() {
    this.tweens.finish("boss");
    this.parts.visible = false;
    this.air.clear();
  }

  // ---------------------------------------------------------- the pet
  fly(points, seconds, delay = 0, done) {
    const [a, b, c] = points.map((p) => p.clone());
    const p = new Vector3();
    this.tweens.add({
      tag: "boss", delay, duration: seconds,
      fn: (t) => {
        const k = ease.inOut(t);
        this.flight = Math.min(1, Math.sin(Math.PI * Math.min(1, t * 1.02)) * 3);
        p.copy(a).multiplyScalar((1 - k) ** 2).addScaledVector(b, 2 * k * (1 - k)).addScaledVector(c, k * k);
        const dx = p.x - this.pet.position.x;
        if (Math.abs(dx) > 0.004) this.petFacing = Math.sign(dx);
        this.pet.position.copy(p);
      },
      done: () => {
        this.petFacing = 0;
        done?.();
      }
    });
  }

  // It dives at the word (`at`, in the coordinates of the gallows) and comes back with a letter.
  steal(letter, at) {
    this.tweens.finish("boss");
    this.setMood("gloat", 2.6, this.now);
    this.letter.material.map = letterTexture(letter);
    const from = this.pet.position.clone();
    this.fly([from, new Vector3((from.x + at.x) / 2, Math.max(from.y, at.y) + 0.9, 1.4), at], 0.7, 0, () => {
      this.nodes.petTile.visible = true;
      this.fly([at, new Vector3((this.perch.x + at.x) / 2, this.perch.y + 1.1, 1.0), this.perch], 1.0);
    });
  }

  giveBack() {
    const { petTile } = this.nodes;
    if (!petTile.visible) return;
    petTile.visible = false;
    this.toss([this.letterGiven || "A"], petTile.getWorldPosition(new Vector3()), 0.6);
  }

  // ---------------------------------------------------------- things that fly
  toss(letters, from, power) {
    const start = this.air.worldToLocal(from.clone());
    for (const letter of letters) {
      const tile = letterTile(letter, 0.3 + Math.random() * 0.08);
      tile.position.copy(start);
      this.air.add(tile);
      this.loot.push({
        tile,
        v: new Vector3((Math.random() - 0.55) * 4.4 * power, (4.2 + Math.random() * 3.4) * Math.sqrt(power), 0.6 + Math.random() * 1.6),
        spin: new Vector3(Math.random() * 8 - 4, Math.random() * 8 - 4, Math.random() * 8 - 4),
        life: 2.6 + Math.random()
      });
    }
  }

  // A hat (a node of the cowboy) sails over to the head of the thief.
  takeHat(hat, from) {
    this.dropHat();
    this.stolenHat = hat;
    const start = this.air.worldToLocal(from.clone());
    const end = new Vector3();
    this.air.add(hat);
    hat.position.copy(start);
    this.tweens.add({
      tag: "boss", delay: 0.35, duration: 0.85,
      fn: (t) => {
        this.air.worldToLocal(this.nodes[this.crown.on].localToWorld(end.set(0, this.crown.y + 0.02, 0)));
        hat.position.lerpVectors(start, end, ease.inOut(t));
        hat.position.y += Math.sin(Math.PI * t) * 1.0;
        hat.rotation.set(0, t * Math.PI * 4, Math.sin(Math.PI * t) * 0.4);
      },
      done: () => this.wearHat(hat)
    });
    this.a.reach = 1;
    this.setMood("gloat", 4, this.now);
  }

  wearHat(hat) {
    this.stolenHat = hat;
    hat.position.set(0, this.crown.y, 0);
    hat.rotation.set(0, 0, -0.09);
    hat.scale.setScalar(this.crown.size);
    this.nodes[this.crown.on].add(hat);
  }

  dropHat() {
    this.stolenHat?.removeFromParent();
    this.stolenHat = null;
  }

  // The hat goes home: `to` gives the place in world coordinates.
  returnHat(to, done) {
    const hat = this.stolenHat;
    if (!hat) return;
    this.stolenHat = null;
    this.air.attach(hat);
    const start = hat.position.clone();
    const end = new Vector3();
    this.tweens.add({
      tag: "boss", delay: 0.5, duration: 0.8,
      fn: (t) => {
        this.air.worldToLocal(to(end));
        hat.position.lerpVectors(start, end, ease.inOut(t));
        hat.position.y += Math.sin(Math.PI * t) * 0.9;
        hat.rotation.y = t * Math.PI * 4;
      },
      done: () => {
        hat.removeFromParent();
        done();
      }
    });
  }

  // ---------------------------------------------------------- the end of the fight
  lose() {
    this.beaten = true;
    this.setMood("beaten");
    const n = this.nodes;
    n.eyesMad.visible = n.petTile.visible = false;
    n.eyesWide.visible = true;
    const sack = n.sack.getWorldPosition(new Vector3());
    this.fx.puff(sack, 1.4, 14, true);
    this.toss(LOOT, sack, 1);
    this.collapse();
  }

  // A part comes off and falls to the ground.
  drop(node, v, spin, rest = 0.06) {
    this.parts.attach(node);
    this.falling.push({ node, v, spin, rest });
  }

  // ---------------------------------------------------------- per frame
  update(dt, now, look) {
    this.now = now;
    if (!this.parts.visible) return;
    if (now > this.moodUntil) this.setMood("idle");
    const n = this.nodes;
    const a = this.a;
    const calm = this.calm ? 0.35 : 1;
    const gloat = this.mood === "gloat" ? 1 : 0;
    const nervous = this.beaten ? 1 : this.worry;
    const slow = Math.sin(now * 1.5);
    const laugh = Math.abs(Math.sin(now * 9)) * gloat;
    const shiver = Math.sin(now * 34) * nervous * 0.012 * calm;

    a.nod = damp(a.nod, gloat ? -0.2 : this.beaten ? 0.04 : 0.02, 9, dt);
    a.turn = damp(a.turn, this.beaten ? -0.1 : -0.24 + look.x * 0.18, 5, dt);
    a.twirl = damp(a.twirl, gloat || this.beaten ? 0 : 1, 6, dt);
    a.brow = damp(a.brow, this.beaten ? 0.16 : nervous * 0.07, 10, dt);
    a.reach = damp(a.reach, 0, 1.6, dt);
    a.bounce = this.walking ? Math.abs(Math.sin(now * 11)) * 0.12 : laugh * 0.035 * calm;

    n.body.position.y = this.home.body.y + a.bounce + slow * 0.008 * calm;
    n.body.rotation.z = (this.walking ? Math.sin(now * 11) * 0.06 : slow * 0.012 * calm) + shiver;
    n.body.rotation.x = -0.02 - a.nod * 0.25;
    n.head.rotation.set(a.nod + laugh * 0.05, a.turn, slow * 0.03 * calm + shiver);
    n.browL.position.y = this.home.browL.y + a.brow;
    n.browR.position.y = this.home.browR.y + a.brow;
    n.legs.rotation.x = this.walking ? Math.sin(now * 11) * 0.12 : 0;
    this.root.rotation.y = this.away;
    this.turnOfPet = damp(this.turnOfPet, this.petFacing ? this.petFacing * 1.05 : this.petTurn, 8, dt);
    this.animate({ dt, now, n, a, calm, gloat, slow, laugh, shiver, f: this.flight });

    for (const { node, v, spin, rest } of this.falling) {
      v.y -= 11 * dt;
      node.position.addScaledVector(v, dt);
      if (node.position.y < rest && v.y < 0) {
        node.position.y = rest;
        v.set(v.x * 0.45, -v.y * 0.3, v.z * 0.45);
        spin.multiplyScalar(0.35);
      }
      node.rotation.x += spin.x * dt;
      node.rotation.y += spin.y * dt;
      node.rotation.z += spin.z * dt;
    }
    for (const item of this.loot) {
      const { tile, v, spin } = item;
      item.life -= dt;
      v.y -= 9 * dt;
      tile.position.addScaledVector(v, dt);
      if (tile.position.y < 0.12 && v.y < 0) {
        tile.position.y = 0.12;
        v.set(v.x * 0.5, -v.y * 0.35, v.z * 0.5);
        spin.multiplyScalar(0.4);
      }
      tile.rotation.x += spin.x * dt;
      tile.rotation.y += spin.y * dt;
      tile.rotation.z += spin.z * dt;
      if (item.life < 0.4) tile.scale.multiplyScalar(Math.exp(-9 * dt));
      if (item.life < 0) tile.removeFromParent();
    }
    this.loot = this.loot.filter((item) => item.life >= 0);
    this.worry = clamp(this.worry, 0, 1);
  }
}
