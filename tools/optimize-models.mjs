// Raw Blender GLBs -> quantised + meshopt-compressed GLBs in assets/models.
// node tools/optimize-models.mjs <hangman.glb> <items dir>
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, meshopt, prune, simplify, weld } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from "meshoptimizer";
import { mkdirSync, statSync } from "node:fs";

const [hangman, items] = process.argv.slice(2);
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
  "meshopt.decoder": MeshoptDecoder,
  "meshopt.encoder": MeshoptEncoder
});
mkdirSync("assets/models", { recursive: true });

async function run(src, dst, ratio, error) {
  const doc = await io.read(src);
  // Quantisation moves node origins; keep the animation pivots on a wrapper node.
  const scene = doc.getRoot().getDefaultScene() || doc.getRoot().listScenes()[0];
  for (const node of scene.listChildren()) {
    const pivot = doc.createNode(node.getName()).setTranslation(node.getTranslation());
    node.setName(node.getName() + "_mesh").setTranslation([0, 0, 0]);
    scene.removeChild(node).addChild(pivot.addChild(node));
  }
  await doc.transform(
    dedup(),
    prune(),
    weld(),
    ...(ratio < 1 ? [simplify({ simplifier: MeshoptSimplifier, ratio, error })] : []),
    meshopt({ encoder: MeshoptEncoder, level: "high", quantizePosition: 14, quantizeNormal: 10, quantizeColor: 10 })
  );
  await io.write(dst, doc);
  const tris = doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);
  console.log(dst, Math.round(statSync(dst).size / 1024) + " KB", tris + " tris");
}

await run(hangman, "assets/models/hangman.glb", 0.72, 0.0003);
await run(hangman, "assets/models/hangman-lite.glb", 0.24, 0.0025);
for (const cat of ["hrana", "zival", "predmet", "drzava", "poklic", "mesto"]) {
  await run(`${items}/items-${cat}.glb`, `assets/models/items-${cat}.glb`, 0.55, 0.0015);
}
