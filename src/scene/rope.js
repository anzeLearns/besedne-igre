import { BufferAttribute, BufferGeometry, Color, DynamicDrawUsage, Group, Matrix4, Mesh, Vector3 } from "../../vendor/three.js";
import { clamp } from "./tween.js";

const NODES = 18;
const RINGS = 74;
const SPACING = 0.045; // between two rings
const SIDES = 12; // four for each of the three strands
const RADIUS = 0.042;
const TWIST = (Math.PI * 2 * SPACING) / 0.345; // one turn has three strands
const OUTLINE = 6;
const STEP = 1 / 120;
const AWAY = 0.075; // from the middle of the rope to whatever it touches

const ANGLES = 32;
const LEVELS = 44;
const HEIGHT = 0.07;

// How far something reaches to each side at each height, seen from an upright axis
// through its middle: the rope stays outside of that. A little wider than the thing
// itself, and like a tent above a brim, so that the rope slides down and off it.
export class Outline {
  constructor(low) {
    this.low = low;
    this.reach = new Float32Array(ANGLES * LEVELS);
    this.lift = 0; // how high it is above its place just now
  }

  // `keep` says which parts count; `at` brings them into the space of the outline.
  add(node, at, keep = () => true) {
    const p = [new Vector3(), new Vector3(), new Vector3()];
    const place = new Matrix4();
    const visit = (object, matrix) => {
      if (object.isMesh && object.name !== "ink") {
        const { position } = object.geometry.attributes;
        const { array } = object.geometry.index;
        for (let i = 0; i < array.length; i += 3) {
          for (let k = 0; k < 3; k += 1) p[k].fromBufferAttribute(position, array[i + k]).applyMatrix4(matrix);
          const steps = Math.ceil(Math.max(p[0].distanceTo(p[1]), p[1].distanceTo(p[2]), p[2].distanceTo(p[0])) / HEIGHT);
          for (let u = 0; u <= steps; u += 1) {
            for (let v = 0; v <= steps - u; v += 1) {
              const a = u / steps;
              const b = v / steps;
              const c = 1 - a - b;
              this.mark(p[0].x * a + p[1].x * b + p[2].x * c, p[0].y * a + p[1].y * b + p[2].y * c, p[0].z * a + p[1].z * b + p[2].z * c);
            }
          }
        }
      }
      for (const child of object.children) {
        if (!keep(child)) continue;
        child.updateMatrix();
        visit(child, matrix.clone().multiply(child.matrix));
      }
    };
    visit(node, place.copy(at));
    return this;
  }

  mark(x, y, z) {
    const level = Math.floor((y - this.low) / HEIGHT);
    if (level < 0 || level >= LEVELS) return;
    const slot = level * ANGLES + (Math.round((Math.atan2(x, z) / (Math.PI * 2)) * ANGLES + ANGLES) % ANGLES);
    this.reach[slot] = Math.max(this.reach[slot], Math.hypot(x, z));
  }

  finish() {
    const wide = new Float32Array(this.reach.length);
    for (let level = 0; level < LEVELS; level += 1) {
      for (let a = 0; a < ANGLES; a += 1) {
        let most = 0;
        for (let i = Math.max(0, level - 1); i <= Math.min(LEVELS - 1, level + 1); i += 1) {
          for (let k = -1; k <= 1; k += 1) most = Math.max(most, this.reach[i * ANGLES + ((a + k + ANGLES) % ANGLES)]);
        }
        wide[level * ANGLES + a] = most ? most + AWAY : 0;
      }
    }
    for (let i = ANGLES; i < wide.length; i += 1) wide[i] = Math.max(wide[i], wide[i - ANGLES] - HEIGHT * 0.8);
    for (let i = wide.length - ANGLES - 1; i >= 0; i -= 1) wide[i] = Math.max(wide[i], wide[i + ANGLES] - HEIGHT * 3);
    this.reach = wide;
    this.most = Math.max(...wide);
    return this;
  }

  // The reach at a place, blended between the four nearest entries.
  at(x, y, z) {
    const level = (y - this.lift - this.low) / HEIGHT - 0.5;
    if (level < 0 || level >= LEVELS - 1) return 0;
    const angle = (Math.atan2(x, z) / (Math.PI * 2)) * ANGLES + ANGLES;
    const i = Math.floor(level);
    const k = Math.floor(angle);
    const v = level - i;
    const u = angle - k;
    const a = k % ANGLES;
    const b = (k + 1) % ANGLES;
    const r = this.reach;
    return (r[i * ANGLES + a] * (1 - u) + r[i * ANGLES + b] * u) * (1 - v) + (r[(i + 1) * ANGLES + a] * (1 - u) + r[(i + 1) * ANGLES + b] * u) * v;
  }
}

// How far a point is from the one before it. (Math.hypot is many times slower.)
function apart(p, i) {
  const x = p[i] - p[i - 3];
  const y = p[i + 1] - p[i - 2];
  const z = p[i + 2] - p[i - 1];
  return Math.sqrt(x * x + y * y + z * z);
}

// One rope from the beam to the knot. It is a chain of points that fall, keep their
// distance and stay outside of the cowboy; the twisted tube is drawn along them.
// Nothing here makes new objects while the game runs.
export class Rope {
  constructor(material, ink, width) {
    this.group = new Group();
    this.p = new Float32Array(NODES * 3);
    this.q = new Float32Array(NODES * 3); // where the points were before
    this.length = 1;
    this.rest = 0;
    this.loose = 0;
    this.free = false; // nobody is in the way
    this.things = []; // { outline, to, back }: matrices into its space and back

    const color = new Color("#d9b06c");
    const profile = [-60, -30, 0, 30].map((q) => {
      const a = (q * Math.PI) / 180;
      const side = 0.5 * Math.sin(a);
      const out = Math.sqrt(0.63 ** 2 - side ** 2);
      return { r: 0.5 * Math.cos(a) + out, tilt: Math.asin(side / 0.63), shade: q === -60 ? 0.5 : q ? 0.98 : 1.1 };
    });
    const tube = (rings, sides, names) => {
      const geometry = new BufferGeometry();
      for (const name of names) geometry.setAttribute(name, new BufferAttribute(new Float32Array(rings * sides * 3), 3).setUsage(DynamicDrawUsage));
      const index = [];
      for (let i = 0; i < rings - 1; i += 1) {
        for (let k = 0; k < sides; k += 1) {
          const a = i * sides + k;
          const b = i * sides + ((k + 1) % sides);
          index.push(a, b, a + sides, b, b + sides, a + sides);
        }
      }
      geometry.setIndex(index);
      return geometry;
    };
    this.tube = tube(RINGS, SIDES, ["position", "normal"]);
    const shades = new Float32Array(RINGS * SIDES * 4); // with an alpha, like the models: they share one shader
    // Twist and strands never change, so every corner is prepared once: [across, along] the frame.
    this.corner = new Float32Array(RINGS * SIDES * 4);
    for (let i = 0; i < RINGS; i += 1) {
      for (let k = 0; k < SIDES; k += 1) {
        const at = i * SIDES + k;
        const { r, tilt, shade } = profile[k % 4];
        const a = (k / SIDES) * Math.PI * 2 + i * TWIST;
        this.corner.set([Math.cos(a) * r * RADIUS, Math.sin(a) * r * RADIUS, Math.cos(a + tilt), Math.sin(a + tilt)], at * 4);
        shades.set([color.r * shade, color.g * shade, color.b * shade, 1], at * 4);
      }
    }
    this.tube.setAttribute("color", new BufferAttribute(shades, 4));
    this.shell = tube(RINGS, OUTLINE, ["position"]);
    this.rim = Array.from({ length: OUTLINE }, (_, k) => [Math.cos((k / OUTLINE) * Math.PI * 2), Math.sin((k / OUTLINE) * Math.PI * 2)].map((v) => v * (RADIUS * 1.13 + width)));
    const mesh = new Mesh(this.tube, material);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    const outline = new Mesh(this.shell, ink);
    outline.name = "ink";
    mesh.frustumCulled = outline.frustumCulled = false;
    this.group.add(mesh, outline);
  }

  // Lays the rope out anew, for example when the scene changes at once.
  settle(from, to, length, steps) {
    const { p } = this;
    for (let i = 0; i < NODES; i += 1) {
      const t = i / (NODES - 1);
      const bow = this.free ? 0 : Math.sin(Math.PI * t);
      p[i * 3] = from.x + (to.x - from.x) * t + bow * (length ? 1.35 : 0.1);
      p[i * 3 + 1] = from.y + (to.y - from.y) * t;
      p[i * 3 + 2] = from.z + (to.z - from.z) * t - bow * (length ? 0.4 : 1.1);
    }
    this.q.set(p);
    this.rest = Math.max(length, this.measure());
    for (let i = 0; i < (this.free ? 1 : steps); i += 1) {
      this.fit(length);
      this.simulate(from, to, 12);
    }
    this.left = 0;
    this.draw();
  }

  measure() {
    const { p } = this;
    let sum = 0;
    for (let i = 3; i < p.length; i += 3) sum += apart(p, i);
    return sum;
  }

  // Too little rope for the way around him: it grows until hardly any link is stretched,
  // and the other way round. One link alone, caught between hat and beam, says nothing.
  fit(length) {
    const { p } = this;
    const link = this.rest / (NODES - 1);
    let sum = 0;
    for (let i = 3; i < p.length; i += 3) sum += clamp(apart(p, i) / link, 0.97, 1.03);
    this.rest = Math.max(length, this.rest * (1 + (sum / (NODES - 1) - 1.006) * 0.9));
    this.loose = clamp((length - this.rest * 0.985) * 40, 0, 1);
  }

  // `length` is how much rope there is. If that is too short for the way around his
  // hat, it is just as long as it must be: then it is taut.
  update(dt, from, to, length) {
    this.left = Math.min((this.left || 0) + dt, STEP * 5);
    while (this.left >= STEP) {
      this.left -= STEP;
      this.fit(length);
      this.simulate(from, to, 9);
    }
    this.pin(from, to);
    this.avoid(from.y);
    this.draw();
  }

  pin(from, to) {
    const { p, q } = this;
    const e = (NODES - 1) * 3;
    p[0] = q[0] = from.x;
    p[1] = q[1] = from.y;
    p[2] = q[2] = from.z;
    p[e] = q[e] = to.x;
    p[e + 1] = q[e + 1] = to.y;
    p[e + 2] = q[e + 2] = to.z;
  }

  simulate(from, to, rounds) {
    const { p, q } = this;
    const last = NODES - 1;
    // Loose rope falls to his left, where it shows beside his face.
    const aside = this.loose * 0.0008;
    const weight = 0.00025 + this.loose * 0.0009;
    for (let i = 3; i < last * 3; i += 1) {
      const v = clamp((p[i] - q[i]) * 0.975, -0.05, 0.05);
      q[i] = p[i];
      p[i] += v + (i % 3 === 1 ? -weight : i % 3 ? 0 : aside);
    }
    this.pin(from, to);
    const link = this.rest / last;
    for (let round = 0; round < rounds; round += 1) {
      for (let i = 0; i < last; i += 1) this.keep(i, i + 1, link, 1, last, false);
      for (let i = 0; i < last - 1; i += 1) this.keep(i, i + 2, link * 1.93, 0.6, last, true); // it does not fold
      if (round % 3 === 2) this.avoid(from.y);
    }
  }

  // Two points move to the right distance; the ends never give way.
  keep(i, j, length, force, last, only) {
    const { p } = this;
    const a = i * 3;
    const b = j * 3;
    const x = p[b] - p[a];
    const y = p[b + 1] - p[a + 1];
    const z = p[b + 2] - p[a + 2];
    const d = Math.sqrt(x * x + y * y + z * z) || 1e-6;
    if (only && d > length) return;
    const wa = i === 0 ? 0 : j === last ? 1 : 0.5;
    const wb = j === last ? 0 : i === 0 ? 1 : 0.5;
    const k = ((d - length) / d) * force;
    p[a] += x * k * wa;
    p[a + 1] += y * k * wa;
    p[a + 2] += z * k * wa;
    p[b] -= x * k * wb;
    p[b + 1] -= y * k * wb;
    p[b + 2] -= z * k * wb;
  }

  avoid(top) {
    const { p, q } = this;
    for (let i = 3; i < (NODES - 1) * 3; i += 3) {
      if (p[i + 1] > top) p[i + 1] = top; // the beam
      if (this.free) continue;
      for (const { outline, to, back } of this.things) {
        const m = to.elements;
        const x = m[0] * p[i] + m[4] * p[i + 1] + m[8] * p[i + 2] + m[12];
        const y = m[1] * p[i] + m[5] * p[i + 1] + m[9] * p[i + 2] + m[13];
        const z = m[2] * p[i] + m[6] * p[i + 1] + m[10] * p[i + 2] + m[14];
        const r = Math.sqrt(x * x + z * z);
        if (r >= outline.most) continue; // nowhere near him
        const reach = outline.at(x, y, z);
        if (r >= reach) continue;
        const k = r > 0.02 ? Math.min(reach, r + 0.2) / r : 0;
        const nx = r > 0.02 ? x * k : 0;
        const nz = r > 0.02 ? z * k : -0.06;
        const b = back.elements;
        const dx = b[0] * (nx - x) + b[8] * (nz - z);
        const dy = b[1] * (nx - x) + b[9] * (nz - z);
        const dz = b[2] * (nx - x) + b[10] * (nz - z);
        p[i] += dx;
        p[i + 1] += dy;
        p[i + 2] += dz;
        // Pushing gives it no speed, and it rubs a little.
        q[i] += dx + (p[i] - q[i] - dx) * 0.2;
        q[i + 1] += dy + (p[i + 1] - q[i + 1] - dy) * 0.1;
        q[i + 2] += dz + (p[i + 2] - q[i + 2] - dz) * 0.2;
      }
    }
  }

  draw() {
    const { p, corner, rim } = this;
    const position = this.tube.attributes.position.array;
    const normal = this.tube.attributes.normal.array;
    const shell = this.shell.attributes.position.array;
    const length = this.measure();
    const rings = clamp(Math.ceil(length / SPACING) + 1, 2, RINGS);
    const last = NODES - 1;
    let ux = 1;
    let uy = 0;
    let uz = 0;
    for (let ring = 0; ring < rings; ring += 1) {
      // The last ring sits in the knot, wherever the row of rings ends.
      const s = (ring === rings - 1 ? 1 : Math.min(1, (ring * SPACING) / length)) * last;
      const i = Math.min(last - 1, Math.floor(s));
      const t = s - i;
      const b = i * 3;
      const c = b + 3;
      const a = i ? b - 3 : b;
      const d = i < last - 1 ? c + 3 : c;
      const t2 = t * t;
      const t3 = t2 * t;
      const ka = (-t3 + 2 * t2 - t) / 2;
      const kb = (3 * t3 - 5 * t2 + 2) / 2;
      const kc = (-3 * t3 + 4 * t2 + t) / 2;
      const kd = (t3 - t2) / 2;
      const x = p[a] * ka + p[b] * kb + p[c] * kc + p[d] * kd;
      const y = p[a + 1] * ka + p[b + 1] * kb + p[c + 1] * kc + p[d + 1] * kd;
      const z = p[a + 2] * ka + p[b + 2] * kb + p[c + 2] * kc + p[d + 2] * kd;
      const ga = (-3 * t2 + 4 * t - 1) / 2;
      const gb = (9 * t2 - 10 * t) / 2;
      const gc = (-9 * t2 + 8 * t + 1) / 2;
      const gd = (3 * t2 - 2 * t) / 2;
      let tx = p[a] * ga + p[b] * gb + p[c] * gc + p[d] * gd;
      let ty = p[a + 1] * ga + p[b + 1] * gb + p[c + 1] * gc + p[d + 1] * gd;
      let tz = p[a + 2] * ga + p[b + 2] * gb + p[c + 2] * gc + p[d + 2] * gd;
      let l = Math.sqrt(tx * tx + ty * ty + tz * tz) || 1;
      tx /= l;
      ty /= l;
      tz /= l;
      // The frame is carried along the rope, so that it does not spin.
      const dot = ux * tx + uy * ty + uz * tz;
      ux -= dot * tx;
      uy -= dot * ty;
      uz -= dot * tz;
      l = Math.sqrt(ux * ux + uy * uy + uz * uz) || 1;
      ux /= l;
      uy /= l;
      uz /= l;
      const vx = ty * uz - tz * uy;
      const vy = tz * ux - tx * uz;
      const vz = tx * uy - ty * ux;
      for (let k = 0; k < SIDES; k += 1) {
        const from = (ring * SIDES + k) * 4;
        const o = (ring * SIDES + k) * 3;
        const cu = corner[from];
        const cv = corner[from + 1];
        const nu = corner[from + 2];
        const nv = corner[from + 3];
        position[o] = x + ux * cu + vx * cv;
        position[o + 1] = y + uy * cu + vy * cv;
        position[o + 2] = z + uz * cu + vz * cv;
        normal[o] = ux * nu + vx * nv;
        normal[o + 1] = uy * nu + vy * nv;
        normal[o + 2] = uz * nu + vz * nv;
      }
      for (let k = 0; k < OUTLINE; k += 1) {
        const o = (ring * OUTLINE + k) * 3;
        const cu = rim[k][0];
        const cv = rim[k][1];
        shell[o] = x + ux * cu + vx * cv;
        shell[o + 1] = y + uy * cu + vy * cv;
        shell[o + 2] = z + uz * cu + vz * cv;
      }
    }
    this.tube.setDrawRange(0, (rings - 1) * SIDES * 6);
    this.shell.setDrawRange(0, (rings - 1) * OUTLINE * 6);
    this.tube.attributes.position.needsUpdate = true;
    this.tube.attributes.normal.needsUpdate = true;
    this.shell.attributes.position.needsUpdate = true;
  }
}
