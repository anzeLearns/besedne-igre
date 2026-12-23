import { CanvasTexture, NoColorSpace, SRGBColorSpace, Vector2 } from "../../vendor/three.js";

// The things in a world stand still, so they are part of the picture: each one was
// rendered in its place with the light, the shadows and all that is in front of it
// (tools/blender/spots.py). Here the cuttings of the chosen things are laid on the
// picture and on its depth map, once. Drawing them costs nothing after that.
export class Props {
  constructor(renderer) {
    this.renderer = renderer;
    this.canvas = document.createElement("canvas");
    this.context = this.canvas.getContext("2d", { willReadFrequently: true });
    this.piece = new CanvasTexture(this.canvas);
    this.piece.flipY = false;
    this.at = new Vector2();
    this.plates = new Set();
  }

  // From the things that are there now to these ones; `share` is how far.
  lay(plate, things, share = 1) {
    const { sheet, spots } = plate;
    if (!sheet) return;
    const changed = Object.keys(spots).filter((name) => things.includes(name) !== plate.things.includes(name));
    for (const name of changed) {
      const [x, y, w, h] = spots[name];
      // The depth map is a quarter of the size.
      this.copy(plate.color, SRGBColorSpace, x, y, w, h, 4, plate, things, share);
      this.copy(plate.depth, NoColorSpace, x / 4, y / 4, w / 4, h / 4, 6, plate, things, share);
    }
    if (share < 1) return;
    plate.things = things;
    this.plates.add(plate);
  }

  // One piece of the picture, drawn anew. `from` says where in the table the place on the sheet is.
  copy(texture, colorSpace, x, y, w, h, from, { sheet, spots, things: old }, things, share) {
    const { canvas, context, piece } = this;
    const k = from === 4 ? 1 : 0.25;
    canvas.width = w; // empties it as well
    canvas.height = h;
    context.drawImage(texture.image, x, y, w, h, 0, 0, w, h);
    for (const [name, spot] of Object.entries(spots)) { // the far ones come first
      const alpha = things.includes(name) ? (old.includes(name) ? 1 : share) : old.includes(name) ? 1 - share : 0;
      const [sx, sy, sw, sh] = spot.slice(0, 4).map((v) => v * k);
      if (!alpha || sx >= x + w || sy >= y + h || sx + sw <= x || sy + sh <= y) continue;
      context.globalAlpha = alpha;
      context.drawImage(sheet, spot[from], spot[from + 1], sw, sh, sx - x, sy - y, sw, sh);
    }
    context.globalAlpha = 1;
    piece.colorSpace = colorSpace;
    this.renderer.copyTextureToTexture(piece, texture, null, this.at.set(x, y));
  }

  // The graphics card forgot everything and gets the bare pictures again.
  renew() {
    for (const plate of this.plates) {
      const { things } = plate;
      plate.things = [];
      this.lay(plate, things);
    }
  }
}
