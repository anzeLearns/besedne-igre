import { BufferAttribute, BufferGeometry, Color, DynamicDrawUsage, Group, InstancedMesh, MeshDepthMaterial, Object3D, Vector3 } from "../../vendor/three.js";

export const MOST = 8;
export const THICK = 0.06; // from one board to the next
const LONG = 1.22;
const DEEP = 0.72;
const BEVEL = 0.013;
const WOOD = "#a96b3c";
const END = "#d9aa70";
const GRAIN = "#643a20";

// The same irregular numbers every time.
const rough = (i) => ((Math.sin(i * 127.1 + 311.7) * 43758.5453) % 1 + 1) % 1 - 0.5;

// One hewn plank: a long body with worn edges, pale cut ends and a few strokes of grain.
function plank(grow = 0) {
  const at = [];
  const paint = [];
  const face = (corners, color, light = 1) => {
    const c = new Color(color).multiplyScalar(light);
    for (let i = 1; i < corners.length - 1; i += 1) {
      for (const p of [corners[0], corners[i], corners[i + 1]]) {
        at.push(...p);
        paint.push(c.r, c.g, c.b, 1);
      }
    }
  };
  const h = THICK / 2 - 0.002 + grow;
  const d = DEEP / 2 + grow;
  const b = BEVEL;
  // Seen from the end, against the clock: front, top, back, bottom, with a bevel between them.
  const ring = (x, i, shrink) => {
    const front = d + rough(i) * 0.035 - shrink;
    const back = d + rough(i + 20) * 0.035 - shrink;
    const up = h - shrink * 0.7;
    return [[x, -up + b, front], [x, up - b, front], [x, up, front - b], [x, up, -back + b], [x, up - b, -back], [x, -up + b, -back], [x, -up, -back + b], [x, -up, front - b]];
  };
  const spots = [-0.5, -0.486, -0.3, -0.06, 0.17, 0.36, 0.486, 0.5];
  const rings = spots.map((s, i) => ring(s * (LONG + grow * 2), i, i % 7 ? 0 : b));
  const lights = [1, 1.35, 1.1, 1.2, 0.8, 0.8, 0.6, 0.85];
  for (let i = 0; i < rings.length - 1; i += 1) {
    for (let k = 0; k < 8; k += 1) {
      const n = (k + 1) % 8;
      const end = i === 0 || i === rings.length - 2;
      face([rings[i][k], rings[i + 1][k], rings[i + 1][n], rings[i][n]], end ? END : WOOD, end ? 1 : lights[k] * (1 + rough(i * 9) * 0.16));
    }
  }
  face(rings[0], END);
  face([...rings.at(-1)].reverse(), END);
  if (!grow) {
    const stroke = (x, w, y, t) => face([[x - w, y, d + 0.02], [x, y - t, d + 0.021], [x + w, y, d + 0.02], [x, y + t, d + 0.021]], GRAIN);
    stroke(-0.3, 0.17, 0.004, 0.0045);
    stroke(0.12, 0.12, -0.009, 0.004);
    stroke(0.36, 0.15, 0.008, 0.0045);
    // and on both broad sides, for the moment in which it flies
    for (const up of [h + 0.002, -h - 0.002]) {
      const flat = (x, z, w, t) => {
        const line = [[x - w, up, z], [x, up, z + t], [x + w, up, z], [x, up, z - t]];
        face(up > 0 ? line : line.reverse(), GRAIN);
      };
      flat(-0.2, 0.16, 0.3, 0.012);
      flat(0.22, 0.02, 0.26, 0.01);
      flat(-0.3, -0.17, 0.2, 0.011);
      for (const x of [-0.52, 0.52]) for (const z of [-0.2, 0.2]) flat(x, z, 0.02, 0.02);
    }
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute("position", new BufferAttribute(new Float32Array(at), 3));
  geometry.setAttribute("color", new BufferAttribute(new Float32Array(paint), 4));
  geometry.computeVertexNormals();
  return geometry;
}

// A copy of a material together with its changes to the shader, which `clone` leaves out.
const own = (material) => Object.assign(material.clone(), { onBeforeCompile: material.onBeforeCompile, customProgramCacheKey: material.customProgramCacheKey });

// The boards he stands on in a fight. Every mistake costs one: the lowest is yanked
// out, tumbles off the platform, and everything above it falls by one board.
export class Boards {
  constructor(material, ink, width) {
    this.group = new Group();
    this.group.visible = false;
    this.dummy = new Object3D();
    this.left = 0;
    this.gap = 0; // how far the pile still has to fall
    // Materials of their own: one that is shared by a pile and by single things makes
    // three.js look for its shader anew every time it goes from one to the other.
    this.wood = new InstancedMesh(plank(), own(material), MOST);
    this.wood.customDepthMaterial = new MeshDepthMaterial();
    this.wood.castShadow = this.wood.receiveShadow = true;
    this.ink = new InstancedMesh(plank(width * 0.8), own(ink), MOST);
    this.ink.name = "ink";
    this.list = [];
    const color = new Color();
    for (let i = 0; i < MOST; i += 1) {
      const x = rough(i + 41) * 0.13;
      const z = rough(i + 67) * 0.07;
      const turn = rough(i + 90) * 0.11 + (i % 2) * Math.PI;
      this.list.push({ x, z, turn, p: new Vector3(), v: new Vector3(), spin: new Vector3(), r: new Vector3(), away: 0 });
      this.wood.setColorAt(i, color.setScalar(i % 2 ? 0.9 + rough(i) * 0.1 : 1.12 + rough(i) * 0.1));
    }
    for (const mesh of [this.wood, this.ink]) {
      mesh.instanceMatrix.setUsage(DynamicDrawUsage);
      mesh.frustumCulled = false;
      this.group.add(mesh);
    }
    this.set(0);
  }

  get top() {
    return this.left * THICK;
  }

  set(left) {
    this.left = Math.min(MOST, left);
    this.gap = 0;
    for (const board of this.list) board.away = 0;
    this.moved = true;
    this.update(0);
  }

  // The lowest board is number `left`; the top one, number 0, goes last.
  pull(ground) {
    if (!this.left) return null;
    this.left -= 1;
    const board = this.list[this.left];
    const side = this.left % 2 ? 1 : -1;
    board.away = 0.0001;
    board.ground = ground;
    board.p.set(board.x, THICK / 2, board.z);
    board.r.set(0, board.turn, 0);
    board.v.set(side * 1.7, 0.35, 3.7);
    board.spin.set(3.2, side * 2.4, side * -1.2);
    this.moved = true;
    return board;
  }

  update(dt) {
    if (!this.moved) return;
    const d = this.dummy;
    this.moved = false;
    for (let i = 0; i < MOST; i += 1) {
      const board = this.list[i];
      let size = 1;
      d.rotation.set(0, board.turn, 0);
      if (i < this.left) {
        d.position.set(board.x, (this.left - 1 - i + 0.5) * THICK + this.gap, board.z);
        if (this.gap) this.moved = true;
      } else if (board.away) {
        const { p, v, spin } = board;
        board.away += dt;
        // It slides out flat first, and tumbles as soon as it is over the edge.
        const loose = Math.min(1, Math.max(0, (board.away - 0.09) * 6));
        v.y -= 9 * dt * loose;
        p.addScaledVector(v, dt);
        const floor = board.ground + 0.04;
        if (p.y < floor && v.y < 0) {
          p.y = floor;
          v.set(v.x * 0.45, -v.y * 0.28, v.z * 0.4);
          spin.multiplyScalar(0.3);
        }
        board.r.addScaledVector(spin, dt * loose);
        d.position.copy(p);
        d.rotation.set(board.r.x, board.r.y, board.r.z);
        size = Math.min(1, Math.max(0, (1.25 - board.away) * 5));
        if (size) this.moved = true;
        else board.away = 0;
      } else size = 0;
      d.scale.setScalar(size);
      d.updateMatrix();
      this.wood.setMatrixAt(i, d.matrix);
      this.ink.setMatrixAt(i, d.matrix);
    }
    this.wood.instanceMatrix.needsUpdate = this.ink.instanceMatrix.needsUpdate = true;
  }
}
