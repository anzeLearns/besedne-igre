import { BackSide, BufferAttribute, BufferGeometry, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, Vector3 } from "../../vendor/three.js";
import { addGrain, measureGrain } from "./grain.js";

export function prepareMaterials(root, lite) {
  const cache = new Map();
  root.traverse((node) => {
    if (!node.isMesh) return;
    node.castShadow = true;
    node.receiveShadow = true;
    let material = cache.get(node.material);
    if (!material) {
      material = node.material;
      const emit = Number(/_e(\d+)_/.exec(material.name)?.[1] || 0) / 100;
      if (lite && material.isMeshPhysicalMaterial) {
        material = new MeshStandardMaterial({
          name: material.name,
          vertexColors: true,
          roughness: material.roughness * 0.8,
          metalness: material.metalness,
          transparent: material.transparent,
          opacity: material.opacity
        });
      }
      if (emit) {
        material.emissive.set(0xffffff);
        material.emissiveIntensity = Math.min(emit, 1.6);
        material.onBeforeCompile = (shader) => {
          shader.fragmentShader = shader.fragmentShader.replace(
            "#include <emissivemap_fragment>",
            "totalEmissiveRadiance *= vColor.rgb;"
          );
        };
      }
      else if (!lite && !material.transparent && material.metalness < 0.5 && material.roughness > 0.5) {
        material.userData.grain = true;
        material.onBeforeCompile = (shader) => addGrain(shader);
        material.customProgramCacheKey = () => "grain";
      }
      if (material.transparent) material.depthWrite = false;
      cache.set(node.material, material);
    }
    if (material.userData.grain) measureGrain(node);
    if (material.transparent) node.castShadow = false;
    node.material = material;
  });
}

const ink = new MeshBasicMaterial({ color: "#2a1220", side: BackSide, toneMapped: false });

// The dark outline: every solid gets a slightly larger shell of which only the
// far side is drawn. Small details and flat painted strokes stay without one.
export function addInk(node, width = 0.017) {
  const geometry = node.userData.ink === undefined ? shell(node, width) : node.userData.ink;
  if (!geometry) return null;
  const outline = new Mesh(geometry, ink);
  outline.name = "ink";
  node.add(outline);
  return outline;
}

// The same work ahead of time, one node per free moment, so that the game does not stutter.
export async function prepareInk(nodes, width, pause) {
  for (const node of nodes) {
    await pause();
    node.userData.ink = shell(node, width);
  }
}

const SCALE = 2500; // points closer than 1/2500 are one point

function shell(node, width) {
  node.updateMatrixWorld(true);
  const toNode = new Matrix4().copy(node.matrixWorld).invert();
  const meshes = [];
  let room = 0;
  let corners = 0;
  node.traverse((mesh) => {
    if (!mesh.isMesh) return;
    meshes.push(mesh);
    room += mesh.geometry.attributes.position.count;
    corners += mesh.geometry.index.count;
  });

  // Points in the same place become one, found with a small hash table.
  const points = new Float32Array(room * 3);
  const cells = new Int32Array(room * 3);
  let size = 16;
  while (size < room * 2) size *= 2;
  const table = new Int32Array(size).fill(-1);
  const faces = new Uint32Array(corners);
  const p = new Vector3();
  const at = new Matrix4();
  let count = 0;
  let used = 0;
  for (const mesh of meshes) {
    at.multiplyMatrices(toNode, mesh.matrixWorld);
    const { position } = mesh.geometry.attributes;
    const own = new Uint32Array(position.count);
    for (let i = 0; i < position.count; i += 1) {
      p.fromBufferAttribute(position, i).applyMatrix4(at);
      const x = Math.round(p.x * SCALE);
      const y = Math.round(p.y * SCALE);
      const z = Math.round(p.z * SCALE);
      let slot = (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) & (size - 1);
      let id = table[slot];
      while (id >= 0 && (cells[id * 3] !== x || cells[id * 3 + 1] !== y || cells[id * 3 + 2] !== z)) {
        slot = (slot + 1) & (size - 1);
        id = table[slot];
      }
      if (id < 0) {
        id = table[slot] = count;
        cells.set([x, y, z], id * 3);
        points[id * 3] = p.x;
        points[id * 3 + 1] = p.y;
        points[id * 3 + 2] = p.z;
        count += 1;
      }
      own[i] = id;
    }
    const { array } = mesh.geometry.index;
    for (let i = 0; i < array.length; i += 3) {
      const a = own[array[i]];
      const b = own[array[i + 1]];
      const c = own[array[i + 2]];
      if (a === b || b === c || c === a) continue;
      faces[used] = a;
      faces[used + 1] = b;
      faces[used + 2] = c;
      used += 3;
    }
  }

  // Which points belong to the same solid?
  const parent = new Uint32Array(count);
  for (let i = 0; i < count; i += 1) parent[i] = i;
  const find = (i) => {
    while (parent[i] !== i) i = parent[i] = parent[parent[i]];
    return i;
  };
  for (let i = 0; i < used; i += 3) {
    parent[find(faces[i])] = find(faces[i + 1]);
    parent[find(faces[i + 2])] = find(faces[i + 1]);
  }
  const boxes = new Float32Array(count * 6);
  for (let i = 0; i < count; i += 1) boxes.fill(Infinity, i * 6, i * 6 + 3).fill(-Infinity, i * 6 + 3, i * 6 + 6);
  for (let i = 0; i < count; i += 1) {
    const root = find(i) * 6;
    for (let k = 0; k < 3; k += 1) {
      const v = points[i * 3 + k];
      if (v < boxes[root + k]) boxes[root + k] = v;
      if (v > boxes[root + k + 3]) boxes[root + k + 3] = v;
    }
  }
  // Twice the volume over the surface is the thickness of anything flat, however it is turned.
  const volume = new Float64Array(count);
  const surface = new Float64Array(count);
  const normals = new Float32Array(used); // one per face for now
  for (let i = 0; i < used; i += 3) {
    const a = faces[i] * 3;
    const b = faces[i + 1] * 3;
    const c = faces[i + 2] * 3;
    const ux = points[b] - points[a];
    const uy = points[b + 1] - points[a + 1];
    const uz = points[b + 2] - points[a + 2];
    const vx = points[c] - points[a];
    const vy = points[c + 1] - points[a + 1];
    const vz = points[c + 2] - points[a + 2];
    const nx = uy * vz - uz * vy;
    const ny = uz * vx - ux * vz;
    const nz = ux * vy - uy * vx;
    normals[i] = nx;
    normals[i + 1] = ny;
    normals[i + 2] = nz;
    const root = find(faces[i]);
    volume[root] += (points[a] * nx + points[a + 1] * ny + points[a + 2] * nz) / 6;
    surface[root] += Math.hypot(nx, ny, nz) / 2;
  }

  const push = new Float32Array(count * 3);
  const slot = new Int32Array(count).fill(-1);
  const kept = [];
  let drawn = 0;
  for (let i = 0; i < used; i += 3) {
    const root = find(faces[i]);
    const o = root * 6;
    const span = Math.max(boxes[o + 3] - boxes[o], boxes[o + 4] - boxes[o + 1], boxes[o + 5] - boxes[o + 2]);
    if (span <= width * 6 || (2 * Math.abs(volume[root])) / surface[root] <= width * 0.7) continue;
    for (let j = i; j < i + 3; j += 1) {
      const id = faces[j];
      for (let k = 0; k < 3; k += 1) push[id * 3 + k] += normals[i + k];
      if (slot[id] < 0) slot[id] = drawn++;
      kept.push(slot[id]);
    }
  }
  if (!drawn) return null;
  const out = new Float32Array(drawn * 3);
  for (let i = 0; i < count; i += 1) {
    if (slot[i] < 0) continue;
    const l = Math.hypot(push[i * 3], push[i * 3 + 1], push[i * 3 + 2]) || 1;
    for (let k = 0; k < 3; k += 1) out[slot[i] * 3 + k] = points[i * 3 + k] + (push[i * 3 + k] / l) * width;
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute("position", new BufferAttribute(out, 3));
  geometry.setIndex(new BufferAttribute(drawn > 65535 ? new Uint32Array(kept) : new Uint16Array(kept), 1));
  return geometry;
}
