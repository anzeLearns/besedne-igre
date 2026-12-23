// Raw Blender GLBs -> quantised + meshopt-compressed GLBs in assets/models.
// node tools/optimize-models.mjs <dir with hangman.glb, wardrobe.glb, the thieves and chests> <items dir>
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, joinPrimitives, meshopt, prune, simplify, weld } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer";
import { existsSync, mkdirSync, statSync } from "node:fs";

const [models, items] = process.argv.slice(2);
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
  "meshopt.decoder": MeshoptDecoder,
  "meshopt.encoder": MeshoptEncoder
});
mkdirSync("assets/models", { recursive: true });

// Phones: collapse the many near-identical materials so that every part of the
// model is drawn in one or two calls instead of up to eight.
function fewerMaterials(doc) {
  const buckets = new Map();
  const bucket = (material) => {
    const [, r, m, e, a] = /m_r(\d+)_m(\d+)_e(\d+)_.*_a(\d+)/.exec(material.getName()).map(Number);
    if (e || a < 100) return material;
    const key = m > 50 ? "m_r30_m90_e0_c0_s0_a100" : r < 45 ? "m_r32_m0_e0_c0_s0_a100" : "m_r75_m0_e0_c0_s0_a100";
    if (!buckets.has(key)) {
      buckets.set(key, doc.createMaterial(key).setRoughnessFactor(Number(key.slice(3, 5)) / 100).setMetallicFactor(m > 50 ? 0.9 : 0));
    }
    return buckets.get(key);
  };
  for (const mesh of doc.getRoot().listMeshes()) {
    const groups = new Map();
    for (const prim of mesh.listPrimitives()) {
      const material = bucket(prim.getMaterial());
      prim.setMaterial(material);
      for (const name of prim.listSemantics()) if (!["POSITION", "NORMAL", "COLOR_0"].includes(name)) prim.setAttribute(name, null);
      groups.set(material, [...(groups.get(material) || []), prim]);
    }
    for (const prims of groups.values()) {
      if (prims.length < 2) continue;
      mesh.addPrimitive(joinPrimitives(prims));
      prims.forEach((prim) => prim.dispose());
    }
  }
}

// Collapses what nobody can see; unlike simplify() it also protects shading (normals) and painted colours.
function collapse(doc, ratio, error) {
  for (const prim of doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives())) {
    const [pos, nor, col] = ["POSITION", "NORMAL", "COLOR_0"].map((k) => prim.getAttribute(k));
    const n = pos.getCount();
    const p = new Float32Array(n * 3);
    const a = new Float32Array(n * 6);
    for (let i = 0; i < n; i += 1) {
      p.set(pos.getElement(i, []), i * 3);
      a.set(nor.getElement(i, []), i * 6);
      a.set(col.getElement(i, []).slice(0, 3), i * 6 + 3);
    }
    const index = new Uint32Array(prim.getIndices().getArray());
    const [out] = MeshoptSimplifier.simplifyWithAttributes(index, p, 3, a, 6, [0.5, 0.5, 0.5, 1, 1, 1], null, Math.floor((index.length * ratio) / 3) * 3, error, []);
    prim.setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint32Array(out)).setBuffer(doc.getRoot().listBuffers()[0]));
  }
}

async function run(src, dst, ratio, error, { lite = false, painted = false } = {}) {
  const doc = await io.read(src);
  // Quantisation moves node origins; keep the animation pivots on a wrapper node.
  const scene = doc.getRoot().getDefaultScene() || doc.getRoot().listScenes()[0];
  for (const node of scene.listChildren()) {
    const pivot = doc.createNode(node.getName()).setTranslation(node.getTranslation());
    node.setName(node.getName() + "_mesh").setTranslation([0, 0, 0]);
    scene.removeChild(node).addChild(pivot.addChild(node));
  }
  if (lite) fewerMaterials(doc);
  await doc.transform(
    dedup(),
    prune(),
    weld(),
    ...(painted ? [(d) => collapse(d, ratio, error), weld(), prune()] : [simplify({ simplifier: MeshoptSimplifier, ratio, error })]),
    meshopt({ encoder: MeshoptEncoder, level: "high", quantizePosition: 14, quantizeNormal: 10, quantizeColor: 10 })
  );
  await io.write(dst, doc);
  const tris = doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);
  console.log(dst, Math.round(statSync(dst).size / 1024) + " KB", tris + " tris");
}

// Flat areas of the characters need few triangles, their curves many.
for (const name of ["hangman", "wardrobe", "groga", "nace", "zala", "chest-moustache", "chest-hat", "chest-scarf", "chest-weapon"]) {
  if (existsSync(`${models}/${name}.glb`)) await run(`${models}/${name}.glb`, `assets/models/${name}.glb`, 0.2, 0.002, { lite: true, painted: true });
  // For browsers that draw without a graphics card.
  if (existsSync(`${models}/${name}.glb`) && !name.startsWith("chest")) await run(`${models}/${name}.glb`, `assets/models/${name}-low.glb`, 0.02, 0.01, { lite: true, painted: true });
}
if (items) for (const cat of ["hrana", "zival", "predmet", "drzava", "poklic", "mesto", "izziv"]) {
  await run(`${items}/items-${cat}.glb`, `assets/models/items-${cat}.glb`, 0.55, 0.0015);
  await run(`${items}/items-${cat}.glb`, `assets/models/items-${cat}-lite.glb`, 0.2, 0.004, { lite: true });
}
