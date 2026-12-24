// Which part of a picture is seen. Used by the 3D stage and by the still picture
// that is shown until the stage is ready, so that nothing moves when it takes over.
import { PLATES } from "./worlds.js";
import { clamp } from "./tween.js";

// What has to fit into the free area: from `left` to `right` and `low` to `low + height`.
// `room` is the width that is kept free.
export const FRAMES = {
  gallows: { left: -1.85, right: 1.95, low: 0, height: 5.32, room: 5.0 },
  fight: { left: -1.85, right: 3.6, low: 0, height: 6.45, room: 5.7 },
  wardrobe: { left: -0.98, right: 1.32, low: 0, height: 3.75, room: 2.7 }
};
export const PAN = 0.28;

export const orientationOf = (width, height) => (width / height < 0.86 ? "P" : "L");

// `rect` is the free area of the interface, in CSS pixels, where the gallows go; `px` are pixels per metre.
export function frameView(width, height, rect, box) {
  const plate = PLATES[orientationOf(width, height)];
  const margin = PAN * 0.9;
  const px = Math.max(width / (plate.x1 - plate.x0 - margin * 2), height / (plate.y1 - plate.y0 - margin));
  const centre = (box.left + box.right) / 2;
  const fit = Math.min((rect.height * 0.9) / (box.height * px), rect.width / (box.room * px));
  const footX = rect.x + rect.width / 2;
  const footY = rect.y + rect.height * 0.93 + box.low * fit * px;
  const viewW = width / px;
  const viewH = height / px;
  const left = clamp(centre - footX / px, plate.x0 + margin, plate.x1 - margin - viewW);
  const top = clamp(footY / px, plate.y0 + viewH + margin * 0.5, plate.y1 - margin * 0.5);
  return { left, right: left + viewW, top, bottom: top - viewH, plate, px, fit, centre, footX, footY };
}
