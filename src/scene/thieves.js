import { Vector3 } from "../../vendor/three.js";
import { Boss } from "./boss.js";
import { LIFT } from "./hangman.js";
import { ease } from "./tween.js";

// The sack of loot falls flat.
function burst(boss) {
  const { sack } = boss.nodes;
  boss.tweens.add({ tag: "boss", duration: 0.45, fn: (t) => sack.scale.set(1 + 0.25 * t, Math.max(0.12, 1 - 0.88 * ease.out(t)), 1 + 0.25 * t) });
}

// Lopov Groga with half a false moustache, and Jaka the vulture on the beam.
class Groga extends Boss {
  static traits = {
    tree: { head: ["hat", "eyesMad", "eyesWide", "grin", "gasp", "browL", "browR", "mustL", "mustR"], pet: ["petHead", "petWingL", "petWingR", "petLegs"], petHead: ["petTile"] },
    hidden: ["gasp"],
    perch: new Vector3(0.98, 4.44 + LIFT, 0.02),
    petFrom: new Vector3(5, 3, 0),
    petSize: 0.78,
    petTurn: 0.62,
    crown: { on: "hat", y: 1.0, size: 0.92 },
    letterAt: [0, -0.1, 0.035, -0.14]
  };

  collapse() {
    const n = this.nodes;
    n.grin.visible = false;
    n.gasp.visible = true;
    burst(this);
    // half of the famous moustache turns out to be false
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
    const { perch } = this;
    this.fly([this.pet.position.clone(), new Vector3(perch.x + 2, perch.y + 1.8, 1), new Vector3(perch.x + 7, perch.y + 3.2, 0)], 1.8, 0.8);
  }

  animate({ now, n, a, calm, slow, laugh, shiver, f }) {
    n.hat.position.y = this.home.hat.y + (this.beaten ? 0.06 + Math.abs(Math.sin(now * 5)) * 0.03 * calm : laugh * 0.03);
    n.grin.scale.set(1, 1 + laugh * 0.35, 1);
    const twirl = Math.sin(now * 3.2) * 0.07 * a.twirl * calm;
    n.mustL.rotation.z = twirl + (this.beaten ? -0.4 : 0) + laugh * 0.05;
    if (n.mustR.parent === n.head) n.mustR.rotation.z = -twirl - laugh * 0.05;
    n.armUpL.rotation.set(0, 0, laugh * 0.08 + slow * 0.02 * calm + a.reach * 0.5 - (this.beaten ? 0.55 : 0));
    n.armLoL.rotation.set(Math.sin(now * 3.2) * 0.06 * a.twirl * calm, 0, twirl * 0.9 + a.reach * 0.35);
    n.armUpR.rotation.set(0, 0, this.beaten ? -0.35 + shiver * 3 : slow * 0.015 * calm);

    const flap = Math.sin(now * 21);
    n.petWingL.rotation.z = -1.32 * (1 - f) + f * (0.15 + flap * 0.8);
    n.petWingR.rotation.z = -n.petWingL.rotation.z;
    const folded = 0.72 + 0.28 * f;
    n.petWingL.scale.setScalar(folded);
    n.petWingR.scale.setScalar(folded);
    n.pet.rotation.set(f * 0.45, this.turnOfPet, 0);
    n.pet.position.y = this.home.pet.y + f * flap * -0.06;
    n.petHead.rotation.set(-f * 0.4 + Math.sin(now * 2.1) * 0.06, Math.sin(now * 0.7) * 0.35 * (1 - f), laugh * 0.15);
    n.petLegs.rotation.x = f * 0.9;
  }
}

const HATS = ["hat1", "hat2", "hat3", "hat4", "hat5"];

// Poglavar Nace under a tower of stolen hats, and Cmok the bulldog.
class Nace extends Boss {
  static traits = {
    tree: {
      head: ["eyesMad", "eyesWide", "grin", "gasp", "browL", "browR", "monocle", "hat1"],
      hat1: ["hat2"], hat2: ["hat3"], hat3: ["hat4"], hat4: ["hat5"],
      sack: ["boxLid"], pet: ["petHead"], petHead: ["petTile", "petHat"]
    },
    hidden: ["gasp"],
    perch: new Vector3(1.02, 0, 1.7),
    petFrom: new Vector3(4.6, 0, 0.4),
    petSize: 0.92,
    petTurn: 0.25,
    crown: { on: "hat5", y: 0.32, size: 0.8 },
    letterAt: [0, -0.12, 0.037, -0.122]
  };

  collapse() {
    const n = this.nodes;
    n.grin.visible = false;
    n.gasp.visible = true;
    this.tweens.add({ tag: "boss", duration: 0.5, fn: (t) => (n.boxLid.rotation.x = -1.9 * ease.back(t)) });
    // the hats leave him one after the other, from the top
    [...HATS].reverse().forEach((name, i) => this.wait(0.55 + i * 0.13, () => {
      const side = i % 2 ? -0.7 : 1;
      this.drop(n[name], new Vector3(side * (1.1 + i * 0.25), 3.6 - i * 0.2, 0.9 + i * 0.22), new Vector3(1.2 - i * 0.6, 5, side * -3.2));
    }));
    this.wait(0.7, () => (this.popped = this.now));
    this.fly([this.pet.position.clone(), new Vector3(3.6, 0.9, 1.7), new Vector3(8, 0, 1.5)], 1.7, 0.9);
  }

  reset() {
    super.reset();
    this.popped = 0;
  }

  animate({ now, n, a, calm, gloat, slow, laugh, shiver, f }) {
    // The tower sways: every hat adds a little to the one below.
    const sway = (this.walking ? 0.06 : 0.016 + laugh * 0.03 + this.worry * 0.022) * calm;
    HATS.forEach((name, i) => {
      const hat = n[name];
      if (hat.parent !== this.owner.get(hat)) return;
      hat.rotation.z = Math.sin(now * (this.walking ? 11 : 1.9) - i * 0.55) * sway;
      hat.position.y = this.home[name].y + laugh * 0.02 * (i + 1);
    });
    n.grin.scale.set(1, 1 + laugh * 0.3, 1);
    // The monocle jumps out and dangles.
    const since = this.popped ? now - this.popped : 0;
    const out = this.popped ? Math.min(1, since * 3) : 0;
    n.monocle.position.set(this.home.monocle.x + out * 0.08, this.home.monocle.y - out * 0.5, this.home.monocle.z + Math.sin(Math.PI * Math.min(1, since * 3)) * 0.3 + out * 0.1);
    n.monocle.rotation.z = this.popped ? Math.sin(since * 7) * 0.7 * Math.exp(-since * 0.9) : 0;
    n.browL.rotation.z = this.beaten ? -0.35 : 0; // from angry to sorry
    n.browR.rotation.z = this.beaten ? 0.55 : 0;
    n.armUpL.rotation.set(0, 0, laugh * 0.05 + slow * 0.015 * calm + (this.beaten ? 0.18 : 0));
    n.armLoL.rotation.set(0, 0, gloat * laugh * 0.05);
    n.armUpR.rotation.set(0, 0, -a.reach * 0.6 - slow * 0.02 * calm - laugh * 0.1 - (this.beaten ? 0.5 + shiver * 3 : 0));
    n.armLoR.rotation.set(0, 0, -a.reach * 0.4 - (this.beaten ? 0.3 : 0));

    const run = Math.sin(now * 22) * f;
    n.pet.rotation.set(run * 0.16, this.turnOfPet, 0);
    n.pet.position.y = this.home.pet.y + Math.abs(run) * 0.12;
    n.pet.scale.set(1, 1 + Math.sin(now * 3.1) * 0.012 * calm, 1);
    n.petHead.rotation.set(Math.sin(now * 3.1) * 0.03 - f * 0.12, Math.sin(now * 0.6) * 0.3 * (1 - f), Math.sin(now * 0.43) * 0.09 * (1 - f) + laugh * 0.08);
  }
}

const TAIL = ["tail1", "tail2", "tail3", "tail4", "tail5"];

// Roparica Zala with scarves for a poncho, and Snežka the weasel on the beam.
class Zala extends Boss {
  static traits = {
    tree: {
      head: ["hat", "eyesMad", "eyesWide", "browL", "browR", "mask", "shame", "braid"],
      body: ["head", "armUpL", "armUpR", "tail1"], tail1: ["tail2"], tail2: ["tail3"], tail3: ["tail4"], tail4: ["tail5"],
      pet: ["petHead", "petTail"], petHead: ["petTile"]
    },
    hidden: ["cocoon", "shame"],
    perch: new Vector3(0.98, 4.44 + LIFT, 0.02),
    petFrom: new Vector3(1.6, 0.4, 0.4),
    petSize: 0.85,
    petTurn: 0.5,
    crown: { on: "hat", y: 0.42, size: 0.86 },
    letterAt: [0, -0.1, 0.035, 0]
  };

  // Her own scarf catches her: a whirl, and she is wrapped up to the chin.
  collapse() {
    const n = this.nodes;
    burst(this);
    this.tweens.add({ tag: "boss", delay: 0.4, duration: 0.7, fn: (t) => (this.whirl = ease.inOut(t) * Math.PI * 6), done: () => (this.whirl = 0) });
    this.wait(0.75, () => {
      this.fx.puff(this.root.localToWorld(new Vector3(0, 1.2, 0.4)), 1.5, 14, true);
      this.wrap(true);
    });
    const { perch } = this;
    this.fly([this.pet.position.clone(), new Vector3(perch.x + 2.4, perch.y + 1, 1), new Vector3(perch.x + 7, 0.4, 0.4)], 1.6, 1.1);
  }

  wrap(on) {
    const n = this.nodes;
    for (const mesh of n.body.children) if (mesh !== n.head) mesh.visible = !on;
    n.cocoon.visible = n.shame.visible = on;
    n.mask.visible = n.braid.visible = n.legs.visible = !on; // the cocoon has boots of its own
  }

  reset() {
    this.whirl = 0;
    if (this.owner) for (const mesh of this.nodes.body.children) mesh.visible = true;
    super.reset();
  }

  animate({ now, n, a, calm, gloat, slow, laugh, shiver, f }) {
    this.root.rotation.y = this.whirl + this.away;
    if (n.cocoon.visible) {
      const hop = Math.abs(Math.sin(now * 4.2)) * 0.05 * calm;
      const sway = Math.sin(now * 2.1) * 0.035 * calm;
      n.cocoon.position.y = this.home.cocoon.y + hop;
      n.cocoon.rotation.z = sway;
      n.body.position.y += hop;
      n.body.rotation.z += sway;
    }
    n.hat.position.y = this.home.hat.y + laugh * 0.025;
    n.browL.rotation.z = this.beaten ? -0.52 : 0; // from angry to sorry
    n.browR.rotation.z = this.beaten ? 0.52 : 0;
    n.mask.scale.set(1, 1 + laugh * 0.04, 1);
    n.braid.rotation.z = Math.sin(now * 1.7) * 0.08 * calm + (this.walking ? Math.sin(now * 11) * 0.12 : 0);
    const wind = (0.05 + a.reach * 0.06 + gloat * 0.03) * calm;
    TAIL.forEach((name, i) => {
      n[name].rotation.z = Math.sin(now * 2.6 - i * 0.9) * wind * (0.6 + i * 0.25);
      n[name].rotation.x = Math.sin(now * 1.9 - i * 0.8) * wind * 0.8;
    });
    n.armUpL.rotation.set(0, 0, slow * 0.02 * calm + a.reach * 0.7 + laugh * 0.05);
    n.armLoL.rotation.set(0, 0, a.reach * 0.4);
    n.armUpR.rotation.set(0, 0, slow * 0.015 * calm - laugh * 0.12);
    n.armLoR.rotation.set(0, 0, Math.sin(now * 3.2) * 0.07 * a.twirl * calm + shiver);

    const run = Math.sin(now * 20) * f;
    n.pet.rotation.set(run * 0.25 - f * 0.2, this.turnOfPet, 0);
    n.petTail.rotation.set(0, 0, Math.sin(now * 2.4) * 0.22 * calm + run * 0.3);
    n.petHead.rotation.set(Math.sin(now * 2.7) * 0.05, Math.sin(now * 0.8) * 0.45 * (1 - f), laugh * 0.12);
  }
}

export const THIEVES = { groga: Groga, nace: Nace, zala: Zala };
