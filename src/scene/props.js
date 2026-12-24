import { CanvasTexture, Vector2 } from "../../vendor/three.js";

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
    if (!plate.spots) return;
    this.plates.add(plate);
    for (const layer of [plate.sharp || plate.color, plate.depth]) {
      if (!layer.sheet) continue;
      for (const [name, spot] of Object.entries(plate.spots)) {
        if (things.includes(name) !== layer.things.includes(name)) this.copy(layer, plate.spots, spot, things, share);
      }
      if (share === 1) layer.things = things;
    }
  }

  // One piece of the picture, drawn anew.
  copy({ texture, sheet, scale, from, things: old }, spots, place, things, share) {
    const { canvas, context, piece } = this;
    const [x, y, w, h] = place.slice(0, 4).map((v) => v * scale);
    const sheetScale = from === 4 ? scale : 1;
    canvas.width = w; // empties it as well
    canvas.height = h;
    context.drawImage(texture.image, x, y, w, h, 0, 0, w, h);
    for (const [name, spot] of Object.entries(spots)) { // the far ones come first
      const alpha = things.includes(name) ? (old.includes(name) ? 1 : share) : old.includes(name) ? 1 - share : 0;
      const [sx, sy, sw, sh] = spot.slice(0, 4).map((v) => v * scale);
      if (!alpha || sx >= x + w || sy >= y + h || sx + sw <= x || sy + sh <= y) continue;
      context.globalAlpha = alpha;
      context.drawImage(sheet, spot[from] * sheetScale, spot[from + 1] * sheetScale, sw, sh, sx - x, sy - y, sw, sh);
    }
    context.globalAlpha = 1;
    piece.colorSpace = texture.colorSpace;
    this.renderer.copyTextureToTexture(piece, texture, null, this.at.set(x, y));
  }

  // The graphics card forgot everything and gets the bare pictures again.
  renew() {
    for (const plate of this.plates) {
      const { things } = plate.depth;
      for (const layer of [plate.color, plate.sharp, plate.depth]) if (layer) layer.things = [];
      this.lay(plate, things);
    }
  }
}
