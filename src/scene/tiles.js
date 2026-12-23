import { BoxGeometry, CanvasTexture, Mesh, MeshStandardMaterial, SRGBColorSpace } from "../../vendor/three.js";

// Little letter tiles like the ones on the Slovenian keyboard of the game.
const faces = new Map();
const side = new MeshStandardMaterial({ color: "#e9d9b4", roughness: 0.6 });
const box = new BoxGeometry(0.86, 1, 0.24);

export function letterTexture(letter) {
  if (!faces.has(letter)) {
    const canvas = document.createElement("canvas");
    canvas.width = 110;
    canvas.height = 128;
    const c = canvas.getContext("2d");
    c.fillStyle = "#fff6dc";
    c.fillRect(0, 0, 110, 128);
    c.lineWidth = 9;
    c.strokeStyle = "#2a1220";
    c.strokeRect(0, 0, 110, 128);
    c.fillStyle = "#2a1220";
    c.font = '82px "Titan One", system-ui';
    c.textAlign = "center";
    c.fillText(letter, 55, 94);
    const texture = new CanvasTexture(canvas);
    texture.colorSpace = SRGBColorSpace;
    faces.set(letter, texture);
  }
  return faces.get(letter);
}

const fronts = new Map();
export function letterTile(letter, size = 0.3) {
  if (!fronts.has(letter)) fronts.set(letter, new MeshStandardMaterial({ map: letterTexture(letter), roughness: 0.6 }));
  const front = fronts.get(letter);
  const mesh = new Mesh(box, [side, side, side, side, front, front]);
  mesh.scale.setScalar(size);
  return mesh;
}
