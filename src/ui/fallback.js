// Without WebGL the same art is shown as still images: the world as a CSS
// background and one pre-rendered picture per step of the drawing.
import { asset } from "../assets.js";

export class StillStage {
  constructor(canvas) {
    canvas.remove();
    this.back = document.createElement("div");
    this.back.className = "still-world";
    this.figure = document.createElement("img");
    this.figure.className = "still-figure";
    this.figure.alt = "";
    document.body.prepend(this.back, this.figure);
  }

  async load() {}
  run() {}
  preload() {}
  tap() {}
  react() {}
  loadBoss() {}
  loadChest() {}
  setOutfit() {}
  pose() {}
  cheer() {}
  startFight() {}
  endFight() {}
  setBoards() {}
  turn() {}
  turnTo() {}
  steal() {}
  giveBack() {}
  winFight() {}
  loseFight() {}
  closeChest() {}

  // No wheel without 3D: the prize is shown at once.
  openChest(slot, cards, win, hooks) {
    hooks.spin();
    hooks.done();
  }

  resize(width, height, rect) {
    this.orientation = width / height < 0.86 ? "P" : "L";
    Object.assign(this.figure.style, {
      left: `${rect.x}px`, top: `${rect.y}px`, width: `${rect.width}px`, height: `${rect.height}px`
    });
    this.paint();
  }

  glide(rect) {
    this.resize(window.innerWidth, window.innerHeight, rect);
  }

  paint() {
    if (this.world) this.back.style.backgroundImage = `url("${asset(`worlds/${this.world}-${this.orientation}.webp`)}")`;
  }

  async setWorld(id) {
    this.world = id;
    this.paint();
  }

  setProgress(wrong, max) {
    this.figure.hidden = wrong === 0;
    if (wrong) this.figure.src = asset(`still/${max}-${wrong}.webp`);
  }
}
