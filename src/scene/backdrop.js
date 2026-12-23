import { asset } from "../assets.js";
import { SPOTS } from "./spots.js";
import { Mesh, NoColorSpace, PlaneGeometry, ShaderMaterial, SRGBColorSpace, Texture, TextureLoader, Vector2, Vector4, LinearFilter } from "../../vendor/three.js";

const VERTEX = `
varying vec2 vUv;
void main() { vUv = uv; gl_Position = vec4(position.xy, 1.0, 1.0); }`;

// Every plate has a depth map (D / z, 0 = sky). Points are shifted by how far
// they are from the stage plane, which gives real parallax from one image.
const FRAGMENT = `
uniform sampler2D tA, dA, tB, dB;
uniform vec4 crop;
uniform vec2 shift;
uniform float blend, dim, veil;
varying vec2 vUv;

vec4 world(sampler2D tex, sampler2D dep, vec2 uv) {
  // The pictures are kept as they are in the file, first row on top.
  uv.y = 1.0 - uv.y;
  vec2 move = vec2(shift.x, -shift.y);
  vec2 p = uv;
  float inv = 1.0;
  for (int i = 0; i < STEPS; i++) {
    inv = texture2D(dep, p).r * 4.0;
    p = uv - move * (1.0 - min(inv, 2.2));
  }
  return vec4(texture2D(tex, clamp(p, 0.001, 0.999)).rgb, inv);
}

void main() {
  vec2 uv = crop.xy + vUv * crop.zw;
  vec4 a = world(tA, dA, uv);
  vec3 color = a.rgb;
  if (blend > 0.0) {
    vec4 b = world(tB, dB, uv);
    // sky melts first, foreground last
    float t = smoothstep(0.0, 1.0, clamp(blend * 1.7 - 0.7 * clamp(mix(a.a, b.a, 0.5) * 0.7, 0.0, 1.0), 0.0, 1.0));
    color = mix(a.rgb, b.rgb, t) * (1.0 + 0.35 * sin(t * 3.14159));
  }
  color = mix(color * dim, mix(vec3(0.12, 0.03, 0.10), vec3(0.012, 0.004, 0.014), smoothstep(0.1, 0.75, distance(vUv, vec2(0.5, 0.58)))), veil);
  gl_FragColor = vec4(color, 1.0);
  #include <colorspace_fragment>
}`;

const loader = new TextureLoader();
const cache = new Map();

// An image bitmap is unpacked in the background. A plain image is unpacked at
// the moment it is first drawn, and the game stands still meanwhile.
async function openPicture(url) {
  if (window.createImageBitmap) {
    try {
      const answer = await fetch(url);
      if (answer.ok) return new Texture(await createImageBitmap(await answer.blob(), { premultiplyAlpha: "none", colorSpaceConversion: "none" }));
    } catch {
      // The usual way below.
    }
  }
  return loader.loadAsync(url);
}

async function loadTexture(url, colorSpace) {
  const texture = await openPicture(url);
  texture.colorSpace = colorSpace;
  texture.flipY = false;
  texture.generateMipmaps = false;
  texture.minFilter = LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

// `sheet` has the cuttings of the things that can be laid on the picture (props.js).
export function loadPlate(categoryId, orientation) {
  const key = `${categoryId}-${orientation}`;
  if (!cache.has(key)) {
    const spots = SPOTS[categoryId]?.[orientation];
    const promise = Promise.all([
      loadTexture(asset(`worlds/${key}.webp`), SRGBColorSpace),
      loadTexture(asset(`worlds/${key}-depth.webp`), NoColorSpace),
      spots && openPicture(asset(`worlds/${key}-things.webp`)).catch(() => null)
    ]).then(([color, depth, sheet]) => ({ color, depth, sheet: sheet?.image, spots, things: [] }));
    promise.catch(() => cache.delete(key));
    cache.set(key, promise);
  }
  return cache.get(key);
}

export class Backdrop {
  constructor() {
    this.uniforms = {
      tA: { value: null }, dA: { value: null }, tB: { value: null }, dB: { value: null },
      crop: { value: new Vector4(0, 0, 1, 1) },
      shift: { value: new Vector2() },
      blend: { value: 0 },
      dim: { value: 1 },
      veil: { value: 0 }
    };
    this.mesh = new Mesh(new PlaneGeometry(2, 2), new ShaderMaterial({
      uniforms: this.uniforms, defines: { STEPS: 2 }, vertexShader: VERTEX, fragmentShader: FRAGMENT,
      depthTest: false, depthWrite: false, toneMapped: false
    }));
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = -10;
    this.mesh.visible = false;
  }

  show(plate) {
    const u = this.uniforms;
    u.tA.value = u.tB.value = plate.color;
    u.dA.value = u.dB.value = plate.depth;
    u.blend.value = 0;
    this.mesh.visible = true;
  }

  fadeTo(plate, tweens, duration) {
    if (!this.mesh.visible) return this.show(plate);
    tweens.finish("backdrop");
    const u = this.uniforms;
    u.tB.value = plate.color;
    u.dB.value = plate.depth;
    tweens.add({ tag: "backdrop", duration, fn: (t) => (u.blend.value = Math.max(t, 0.0001)), done: () => this.show(plate) });
  }
}
