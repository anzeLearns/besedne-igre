import { Color } from "../../vendor/three.js";
import { addGrain, measureGrain } from "./grain.js";

// The gallows are painted in one calm colour that stands out from the picture
// behind them and leaves the bright colours to the cowboy. The models keep their
// own light and dark; only the tones are replaced: [dark, middle, light].
const WOOD = {
  hrana: ["#2c2038", "#66507a", "#b6a0c0"],
  zival: ["#4a3a30", "#c9a987", "#f0dcc0"],
  predmet: ["#1b2f3a", "#46707f", "#9cc3c8"],
  drzava: ["#22304a", "#54709a", "#a9bcd6"],
  poklic: ["#1b2f3a", "#40667c", "#9cc0c8"],
  mesto: ["#3c4a5c", "#a9c4cf", "#e4f0f0"],
  izziv: ["#27466a", "#7dbcec", "#d2effd"],
  obracun: ["#2f4a66", "#8fc3e0", "#d8f1fb"],
  postaja: ["#2e1a26", "#8a5566", "#cfa3a4"],
  prelaz: ["#2a1a22", "#6b4450", "#b98f8c"]
};
const FIXED = {
  iron: ["#1f1d2b", "#4a4757", "#8f8c9c"],
  rope: ["#6a5a48", "#cdb58c", "#ecdcb8"]
};
// How bright the middle and the lightest tone are in the models.
const TONES = { wood: [0.2, 0.6], iron: [0.07, 0.18], rope: [0.4, 0.51] };

export const isIron = (material) => /_r30_m90/.test(material.name);
const colors = (list) => list.map((c) => new Color(c));

export class Paint {
  constructor() {
    this.sets = { wood: { value: colors(WOOD.hrana) }, iron: { value: colors(FIXED.iron) }, rope: { value: colors(FIXED.rope) } };
    this.done = new Map();
  }

  // The same material in new colours, one for each kind of thing.
  dye(material, kind) {
    const key = `${kind}:${material.uuid}`;
    if (this.done.has(key)) return this.done.get(key);
    const copy = material.clone();
    this.done.set(key, copy);
    if (kind === "iron") Object.assign(copy, { metalness: 0.3, roughness: 0.5 });
    const uniforms = { tones: this.sets[kind], range: { value: TONES[kind] } };
    const grain = kind === "wood" && material.userData.grain;
    copy.customProgramCacheKey = () => (grain ? "paint, grain" : "paint");
    copy.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, uniforms);
      shader.fragmentShader = `uniform vec3 tones[3]; uniform float range[2];\n${shader.fragmentShader.replace("#include <color_fragment>", `
        #include <color_fragment>
        float bright = dot(vColor.rgb, vec3(0.2126, 0.7152, 0.0722));
        diffuseColor.rgb = bright < range[0]
          ? mix(tones[0], tones[1], pow(bright / range[0], 0.7))
          : mix(tones[1], tones[2], min(1.0, (bright - range[0]) / (range[1] - range[0])));`)}`;
      if (grain) addGrain(shader, true);
    };
    return copy;
  }

  // Every solid below `node`; its outline stays dark.
  dyeAll(node, kind) {
    node.traverse((mesh) => {
      if (!mesh.isMesh || mesh.name === "ink") return;
      if (mesh.material.userData.grain && kind === "wood") measureGrain(mesh, true);
      mesh.material = this.dye(mesh.material, isIron(mesh.material) ? "iron" : kind);
    });
  }

  // Returns a function that blends from the present colours to those of a world.
  towards(world) {
    const from = this.sets.wood.value.map((c) => c.clone());
    const to = colors(WOOD[world]);
    return (t) => this.sets.wood.value.forEach((c, i) => c.lerpColors(from[i], to[i], t));
  }
}
