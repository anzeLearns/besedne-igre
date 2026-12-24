// What stands in for the 3D stage: a still picture of the world.
import { asset } from "../assets.js";
import { FRAMES, frameView, orientationOf } from "../scene/framing.js";

// The first thing to be seen. The game can be played with it while the 3D stage is
// loaded, and it is cut exactly like the stage, so that the change does not show.
export class Picture {
  constructor() {
    this.back = document.createElement("div");
    this.back.className = "still-world";
    this.frame = "gallows";
    // One pre-rendered picture per step of the drawing.
    this.figure = document.createElement("img");
    this.figure.className = "still-figure";
    this.figure.alt = "";
    this.figure.hidden = true;
    this.progress = [0, 8];
    document.body.prepend(this.back, this.figure);
  }

  run() {}
  preload() {}
  tap() {}
  react() {}
  loadBoss() {}
  loadChest() {}

  setOutfit(outfit) {
    this.outfit = outfit;
  }

  // The pictures show the gallows in the colours of the first world and the cowboy in his
  // first clothes. Anybody else is left to the 3D stage, which is there in a moment.
  drawable() {
    const { who, ...clothes } = this.outfit || {};
    if (this.world !== "hrana" || this.frame !== "gallows") return 0;
    return who === "kavbojka" || Object.values(clothes).some(Boolean) ? 4 : 8;
  }

  setProgress(wrong, max) {
    this.progress = [wrong, max];
    const shown = Math.min(wrong, this.drawable());
    this.figure.hidden = !shown;
    if (shown) this.figure.src = asset(`still/${max}-${shown}.webp`);
  }

  cheer() {}
  setBoards() {}
  turn() {}
  turnTo() {}
  steal() {}
  giveBack() {}
  winFight() {}
  loseFight() {}
  closeChest() {}

  pose(on) {
    this.frame = on ? "wardrobe" : this.fighting ? "fight" : "gallows";
    this.setProgress(...this.progress);
  }

  startFight() {
    this.fighting = true;
    this.frame = "fight";
  }

  endFight() {
    this.fighting = false;
    this.frame = "gallows";
  }

  // No wheel without 3D: the prize is shown at once.
  openChest(slot, cards, win, hooks) {
    hooks.spin();
    hooks.done();
  }

  resize(width, height, rect) {
    const { left, top, plate, px } = frameView(width, height, rect, FRAMES[this.frame]);
    Object.assign(this.back.style, {
      left: `${(plate.x0 - left) * px}px`, top: `${(top - plate.y1) * px}px`,
      width: `${(plate.x1 - plate.x0) * px}px`, height: `${(plate.y1 - plate.y0) * px}px`
    });
    Object.assign(this.figure.style, {
      left: `${rect.x}px`, top: `${rect.y}px`, width: `${rect.width}px`, height: `${rect.height}px`
    });
    this.orientation = orientationOf(width, height);
    if (this.world) this.setWorld(this.world, this.answer).catch(() => {});
  }

  glide(rect) {
    this.resize(window.innerWidth, window.innerHeight, rect);
  }

  // Done when the picture can be seen.
  async setWorld(id, answer) {
    this.world = id;
    this.answer = answer;
    const src = asset(`worlds/${id}-${this.orientation}.webp`);
    if (this.src === src) return this.shown;
    this.src = src;
    const image = new Image();
    image.alt = "";
    image.fetchPriority = "high";
    image.src = src;
    this.shown = image.decode().then(() => {
      if (this.src !== src) return;
      const old = [...this.back.children];
      this.back.append(image); // fades in over the old one
      window.setTimeout(() => old.forEach((other) => other.remove()), 700);
    });
    return this.shown;
  }

  remove() {
    this.back.remove();
    this.figure.remove();
  }
}

// Without WebGL it stays that way.
export class StillStage extends Picture {
  constructor(canvas) {
    super();
    canvas.remove();
  }

  async load() {}
  async loadClothes() {}

  drawable() {
    return 8;
  }
}
