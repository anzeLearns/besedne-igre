import { Group, MeshBasicMaterial, Mesh, PlaneGeometry, Vector3 } from "../../vendor/three.js";
import { addInk, prepareMaterials } from "./look.js";
import { letterTexture, letterTile } from "./tiles.js";
import { clamp, damp, ease } from "./tween.js";

export const HOME = new Vector3(2.42, 0, 0.95); // where he stands, beside the gallows
const SIZE = 0.92;
const PERCH = new Vector3(0.98, 4.44, 0.02); // Jaka sits on the beam
const BIRD = 0.78;
const LOOT = ["Š", "A", "B", "E", "D", "Č", "R", "Ž", "I", "K", "O", "U", "N", "L"];
const NO_INK = /^(eyes|grin|gasp)/;

// Črni Brk and his vulture Jaka.
export class Boss {
  constructor(scene, { lite, tweens, fx, calm }) {
    this.tweens = tweens;
    this.fx = fx;
    this.calm = calm;
    this.root = new Group();
    this.root.scale.setScalar(SIZE);
    this.bird = new Group();
    this.bird.scale.setScalar(BIRD);
    this.air = new Group(); // whatever flies about: tiles and a stolen hat
    this.root.visible = this.bird.visible = false;
    this.mood = "idle";
    this.moodUntil = 0;
    this.worry = 0;

    prepareMaterials(scene, lite);
    const n = (this.nodes = {});
    for (const child of [...scene.children]) {
      n[child.name] = child;
      if (!NO_INK.test(child.name)) addInk(child, lite ? 0.021 : 0.018);
    }
    n.hat.traverse((node) => (node.castShadow = false));
    const hang = (parent, child) => {
      child.position.sub(parent.position);
      parent.add(child);
    };
    for (const s of ["L", "R"]) hang(n[`armUp${s}`], n[`armLo${s}`]);
    for (const name of ["hat", "eyesMad", "eyesWide", "grin", "gasp", "browL", "browR", "mustL", "mustR"]) hang(n.head, n[name]);
    for (const name of ["head", "armUpL", "armUpR"]) hang(n.body, n[name]);
    this.root.add(n.legs, n.body, n.sack);

    for (const name of ["jakaTile"]) hang(n.jakaHead, n[name]);
    for (const name of ["jakaHead", "jakaWingL", "jakaWingR", "jakaLegs"]) hang(n.jaka, n[name]);
    this.bird.add(n.jaka);
    this.letter = new Mesh(new PlaneGeometry(0.2, 0.235), new MeshBasicMaterial());
    this.letter.position.set(0, -0.1, 0.035);
    this.letter.rotation.z = -0.14;
    n.jakaTile.add(this.letter);

    this.home = {};
    for (const [name, node] of Object.entries(n)) this.home[name] = node.position.clone();
    this.a = { nod: 0, turn: 0, lean: 0, twirl: 0, reach: 0, brow: 0, bounce: 0 };
    this.flight = 0; // 0: wings folded, 1: flapping
    this.birdTurn = 0.62;
    this.loot = [];
    this.reset();
  }

  wait(delay, done) {
    this.tweens.add({ tag: "boss", delay, duration: 0.01, fn() {}, done });
  }

  reset() {
    this.tweens.clear("boss");
    const n = this.nodes;
    for (const [name, node] of Object.entries(n)) {
      node.position.copy(this.home[name]);
      node.rotation.set(0, 0, 0);
      node.scale.setScalar(1);
      node.visible = true;
    }
    n.jakaTile.visible = n.eyesWide.visible = n.gasp.visible = false;
    if (n.mustR.parent !== n.head) n.head.add(n.mustR);
    this.air.clear();
    this.loot = [];
    this.dropHat();
    this.root.position.copy(HOME);
    this.bird.position.copy(PERCH);
    this.flight = 0;
    this.worry = 0;
    this.beaten = false;
    this.setMood("idle");
  }

  setMood(mood, seconds, now = 0) {
    this.mood = mood;
    this.moodUntil = seconds ? now + seconds : Infinity;
  }

  // ---------------------------------------------------------- entrance and exit
  enter({ instant = false } = {}) {
    this.reset();
    this.root.visible = this.bird.visible = true;
    if (instant) return;
    this.root.position.x = HOME.x + 5;
    this.bird.position.set(PERCH.x + 5, PERCH.y + 3, PERCH.z);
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
    this.fly([this.bird.position.clone(), new Vector3(2.6, 5.3, 0.6), PERCH], 1.5, 0.5);
  }

  leave() {
    this.tweens.finish("boss");
    this.root.visible = this.bird.visible = false;
    this.air.clear();
  }

  // ---------------------------------------------------------- Jaka
  fly(points, seconds, delay = 0, done) {
    const [a, b, c] = points.map((p) => p.clone());
    const p = new Vector3();
    this.tweens.add({
      tag: "boss", delay, duration: seconds,
      fn: (t) => {
        const k = ease.inOut(t);
        this.flight = Math.min(1, Math.sin(Math.PI * Math.min(1, t * 1.02)) * 3);
        p.copy(a).multiplyScalar((1 - k) ** 2).addScaledVector(b, 2 * k * (1 - k)).addScaledVector(c, k * k);
        const dx = p.x - this.bird.position.x;
        if (Math.abs(dx) > 0.004) this.birdFacing = Math.sign(dx);
        this.bird.position.copy(p);
      },
      done: () => {
        this.birdFacing = 0;
        done?.();
      }
    });
  }

  // Jaka dives at the word (`at`, in the coordinates of the gallows) and comes back with a letter.
  steal(letter, at) {
    this.tweens.finish("boss");
    this.setMood("gloat", 2.6, this.now);
    this.letter.material.map = letterTexture(letter);
    this.letter.material.needsUpdate = true;
    const from = this.bird.position.clone();
    this.fly([from, new Vector3((from.x + at.x) / 2, Math.max(from.y, at.y) + 0.9, 1.4), at], 0.7, 0, () => {
      this.nodes.jakaTile.visible = true;
      this.fly([at, new Vector3((PERCH.x + at.x) / 2, PERCH.y + 1.1, 1.0), PERCH], 1.0);
    });
  }

  giveBack() {
    const { jakaTile } = this.nodes;
    if (!jakaTile.visible) return;
    jakaTile.visible = false;
    this.toss([this.letterGiven || "A"], jakaTile.getWorldPosition(new Vector3()), 0.6);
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

  // A hat (a node of the cowboy) sails over to the top of his own.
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
        this.air.worldToLocal(this.nodes.hat.localToWorld(end.set(0, 1.02, 0)));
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
    hat.position.set(0, 1.0, 0);
    hat.rotation.set(0, 0, -0.09);
    hat.scale.setScalar(0.92);
    this.nodes.hat.add(hat);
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
    n.eyesMad.visible = n.grin.visible = false;
    n.eyesWide.visible = n.gasp.visible = true;
    n.jakaTile.visible = false;

    // the sack bursts
    const sack = n.sack.getWorldPosition(new Vector3());
    this.fx.puff(sack, 1.4, 14, true);
    this.toss(LOOT, sack, 1);
    this.tweens.add({ tag: "boss", duration: 0.45, fn: (t) => n.sack.scale.set(1 + 0.25 * t, Math.max(0.12, 1 - 0.88 * ease.out(t)), 1 + 0.25 * t) });

    // and half of the famous moustache turns out to be false
    this.wait(0.45, () => {
      const m = n.mustR;
      this.root.attach(m);
      const from = m.position.clone();
      this.tweens.add({
        tag: "boss", duration: 0.75,
        fn: (t) => {
          m.position.set(from.x - 0.35 * t, from.y + 0.5 * t - (from.y + 0.42) * t * t, from.z + 0.35 * t);
          m.rotation.set(-1.35 * t, 0, 0.9 * Math.sin(t * 7) * (1 - t));
        },
        done: () => this.fx.puff(m.getWorldPosition(new Vector3()), 0.5, 5, true)
      });
    });
    const away = new Vector3(PERCH.x + 7, PERCH.y + 3.2, 0);
    this.fly([this.bird.position.clone(), new Vector3(PERCH.x + 2, PERCH.y + 1.8, 1), away], 1.8, 0.8);
  }

  // ---------------------------------------------------------- per frame
  update(dt, now, look) {
    this.now = now;
    if (!this.root.visible) return;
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
    n.hat.position.y = this.home.hat.y + (this.beaten ? 0.06 + Math.abs(Math.sin(now * 5)) * 0.03 * calm : laugh * 0.03);
    n.browL.position.y = this.home.browL.y + a.brow;
    n.browR.position.y = this.home.browR.y + a.brow;
    n.grin.scale.set(1, 1 + laugh * 0.35, 1);
    const twirl = Math.sin(now * 3.2) * 0.07 * a.twirl * calm;
    n.mustL.rotation.z = twirl + (this.beaten ? -0.4 : 0) + laugh * 0.05;
    if (n.mustR.parent === n.head) n.mustR.rotation.z = -twirl - laugh * 0.05;
    n.armUpL.rotation.set(0, 0, laugh * 0.08 + slow * 0.02 * calm + a.reach * 0.5 - (this.beaten ? 0.55 : 0));
    n.armLoL.rotation.set(Math.sin(now * 3.2) * 0.06 * a.twirl * calm, 0, twirl * 0.9 + a.reach * 0.35);
    n.armUpR.rotation.set(0, 0, this.beaten ? -0.35 + shiver * 3 : slow * 0.015 * calm);
    n.legs.rotation.x = this.walking ? Math.sin(now * 11) * 0.12 : 0;

    // Jaka
    const flap = Math.sin(now * 21);
    const f = this.flight;
    n.jakaWingL.rotation.z = -1.32 * (1 - f) + f * (0.15 + flap * 0.8);
    n.jakaWingR.rotation.z = -n.jakaWingL.rotation.z;
    const folded = 0.72 + 0.28 * f;
    n.jakaWingL.scale.setScalar(folded);
    n.jakaWingR.scale.setScalar(folded);
    this.birdTurn = damp(this.birdTurn, this.birdFacing ? this.birdFacing * 1.05 : 0.62, 8, dt);
    n.jaka.rotation.set(f * 0.45, this.birdTurn, 0);
    n.jaka.position.y = this.home.jaka.y + f * flap * -0.06;
    n.jakaHead.rotation.set(-f * 0.4 + Math.sin(now * 2.1) * 0.06, Math.sin(now * 0.7) * 0.35 * (1 - f), laugh * 0.15);
    n.jakaLegs.rotation.x = f * 0.9;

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
