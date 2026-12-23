import { BackSide, BufferAttribute, BufferGeometry, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, Vector3 } from "../../vendor/three.js";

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
      if (material.transparent) material.depthWrite = false;
      cache.set(node.material, material);
    }
    if (material.transparent) node.castShadow = false;
    node.material = material;
  });
}

const ink = new MeshBasicMaterial({ color: "#2a1220", side: BackSide, toneMapped: false });

// The dark outline: every solid gets a slightly larger shell of which only the
// far side is drawn. Small details and flat painted strokes stay without one.
export function addInk(node, width = 0.017) {
  node.updateMatrixWorld(true);
  const toNode = new Matrix4().copy(node.matrixWorld).invert();
  const points = [];
  const faces = [];
  const seen = new Map();
  const p = new Vector3();
  const at = new Matrix4();
  node.traverse((mesh) => {
    if (!mesh.isMesh) return;
    at.multiplyMatrices(toNode, mesh.matrixWorld);
    const { position } = mesh.geometry.attributes;
    const { index } = mesh.geometry;
    const own = new Array(position.count);
    for (let i = 0; i < position.count; i += 1) {
      p.fromBufferAttribute(position, i).applyMatrix4(at);
      const key = `${Math.round(p.x * 2500)},${Math.round(p.y * 2500)},${Math.round(p.z * 2500)}`;
      let id = seen.get(key);
      if (id === undefined) {
        id = points.length / 3;
        seen.set(key, id);
        points.push(p.x, p.y, p.z);
      }
      own[i] = id;
    }
    for (let i = 0; i < index.count; i += 3) {
      const [a, b, c] = [own[index.getX(i)], own[index.getX(i + 1)], own[index.getX(i + 2)]];
      if (a !== b && b !== c && c !== a) faces.push(a, b, c);
    }
  });

  // Which points belong to the same solid?
  const count = points.length / 3;
  const parent = Array.from({ length: count }, (_, i) => i);
  const find = (i) => {
    while (parent[i] !== i) i = parent[i] = parent[parent[i]];
    return i;
  };
  for (let i = 0; i < faces.length; i += 3) {
    parent[find(faces[i])] = find(faces[i + 1]);
    parent[find(faces[i + 2])] = find(faces[i + 1]);
  }
  const boxes = new Map();
  for (let i = 0; i < count; i += 1) {
    const root = find(i);
    const box = boxes.get(root) || boxes.set(root, [Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity]).get(root);
    for (let k = 0; k < 3; k += 1) {
      box[k] = Math.min(box[k], points[i * 3 + k]);
      box[k + 3] = Math.max(box[k + 3], points[i * 3 + k]);
    }
  }
  // Twice the volume over the surface is the thickness of anything flat, however it is turned.
  const solids = new Map();
  for (let i = 0; i < faces.length; i += 3) {
    const [a, b, c] = [0, 1, 2].map((k) => new Vector3().fromArray(points, faces[i + k] * 3));
    const root = find(faces[i]);
    const solid = solids.get(root) || solids.set(root, { volume: 0, surface: 0 }).get(root);
    solid.volume += a.dot(p.crossVectors(b, c)) / 6;
    solid.surface += p.crossVectors(b.sub(a), c.sub(a)).length() / 2;
  }
  const drawn = (i) => {
    const b = boxes.get(find(i));
    const { volume, surface } = solids.get(find(i));
    return Math.max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) > width * 6 && (2 * Math.abs(volume)) / surface > width * 0.7;
  };

  const normals = new Float32Array(points.length);
  const kept = [];
  for (let i = 0; i < faces.length; i += 3) {
    if (!drawn(faces[i])) continue;
    const [a, b, c] = [faces[i] * 3, faces[i + 1] * 3, faces[i + 2] * 3];
    const [ux, uy, uz] = [points[b] - points[a], points[b + 1] - points[a + 1], points[b + 2] - points[a + 2]];
    const [vx, vy, vz] = [points[c] - points[a], points[c + 1] - points[a + 1], points[c + 2] - points[a + 2]];
    const n = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx];
    for (const q of [a, b, c]) for (let k = 0; k < 3; k += 1) normals[q + k] += n[k];
    kept.push(faces[i], faces[i + 1], faces[i + 2]);
  }
  if (!kept.length) return null;
  const shell = new Float32Array(points);
  for (let i = 0; i < shell.length; i += 3) {
    const l = Math.hypot(normals[i], normals[i + 1], normals[i + 2]) || 1;
    for (let k = 0; k < 3; k += 1) shell[i + k] += (normals[i + k] / l) * width;
  }
  const geometry = new BufferGeometry();
  geometry.setAttribute("position", new BufferAttribute(shell, 3));
  geometry.setIndex(kept);
  const outline = new Mesh(geometry, ink);
  outline.name = "ink";
  node.add(outline);
  return outline;
}
