import { BufferAttribute, Vector3 } from "../../vendor/three.js";

// The fine surface of things: threads in cloth, pores in leather and felt, the grain of
// wood. It is worked out for each pixel, so it stays sharp on a large screen, needs no
// pictures and adds no triangles. Where it would be finer than the pixels it fades away.
const VERTEX = `
attribute vec3 grain;
varying vec3 vGrain;
void main() {
  vGrain = grain;`;

const NOISE = `
varying vec3 vGrain;
float grainHash(vec3 p) {
  p = fract(p * 0.3183099 + 0.1) * 17.0;
  return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}
float grainNoise(vec3 x) {
  vec3 i = floor(x), f = fract(x);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(grainHash(i), grainHash(i + vec3(1, 0, 0)), f.x), mix(grainHash(i + vec3(0, 1, 0)), grainHash(i + vec3(1, 1, 0)), f.x), f.y),
    mix(mix(grainHash(i + vec3(0, 0, 1)), grainHash(i + vec3(1, 0, 1)), f.x), mix(grainHash(i + vec3(0, 1, 1)), grainHash(i + vec3(1, 1, 1)), f.x), f.y), f.z) - 0.5;
}
// The same, fading out before it gets finer than two pixels.
float grainAt(vec3 p, vec3 scale) {
  vec3 q = p * scale;
  vec3 w = fwidth(q);
  float seen = 1.0 - smoothstep(0.35, 0.9, max(w.x, max(w.y, w.z)));
  return seen > 0.0 ? grainNoise(q) * seen : 0.0;
}
void main() {`;

// What a thing is made of shows in its colour: skin is light and warm, leather and felt
// are dark and warm, and all else is cloth. `high` is the height of the surface in metres.
const CLOTH = `
  vec3 dyed = vColor.rgb;
  float most = max(dyed.r, max(dyed.g, dyed.b));
  float warm = step(dyed.b, dyed.g) * step(dyed.g, dyed.r) * smoothstep(0.12, 0.3, dyed.g / max(most, 0.001));
  float skin = warm * smoothstep(0.42, 0.6, most);
  float hide = warm * (1.0 - skin);
  float cloth = 1.0 - warm;
  float threads = grainAt(vGrain, vec3(16.0, 78.0, 16.0)) + grainAt(vGrain, vec3(78.0, 16.0, 78.0));
  float pores = grainAt(vGrain, vec3(34.0)) * 0.9 + grainAt(vGrain, vec3(76.0)) * 0.7;
  float worn = grainAt(vGrain, vec3(5.0));
  float high = threads * cloth * 0.0034 + pores * (hide * 0.0042 + skin * 0.0006);
  float tint = threads * cloth * 0.17 + pores * hide * 0.2 + worn * (hide * 0.24 + cloth * 0.12) + pores * skin * 0.02;`;

const WOOD = `
  float fibres = grainAt(vGrain, vec3(46.0)) + grainAt(vGrain, vec3(100.0)) * 0.6;
  float rings = grainAt(vGrain, vec3(15.0));
  float line = smoothstep(0.05, 0.0, abs(rings)) * 0.5;
  float high = fibres * 0.005 - line * 0.004;
  float tint = fibres * 0.2 + rings * 0.22 - line * 0.16;`;

// Added to the shader of a matte material, after its colour is known.
export function addGrain(shader, wood = false) {
  shader.vertexShader = shader.vertexShader.replace("void main() {", VERTEX);
  shader.fragmentShader = shader.fragmentShader.replace("void main() {", NOISE)
    .replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>${wood ? WOOD : CLOTH}
  diffuseColor.rgb *= 1.0 + tint;
  roughnessFactor = clamp(roughnessFactor - tint * 0.5, 0.05, 1.0);`)
    .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
  {
    vec3 across = dFdx(vViewPosition), down = dFdy(vViewPosition);
    vec3 r1 = cross(down, normal), r2 = cross(normal, across);
    float area = dot(across, r1);
    normal = normalize(abs(area) * normal + sign(area) * (dFdx(high) * r1 + dFdy(high) * r2) * grainSize);
  }`)
    .replace("varying vec3 vGrain;", "varying vec3 vGrain;\nuniform float grainSize;");
  shader.uniforms.grainSize = size;
}

// How large the figures are drawn, for the depth of the relief.
export const size = { value: 1 };

const direction = new Vector3();

// Where every point is, in metres, whatever the size of the numbers in the file. The grain
// of wood runs along the longest side of a piece, so there it is drawn out.
export function measureGrain(mesh, wood = false) {
  const { geometry } = mesh;
  if (geometry.attributes.grain && !wood) return;
  const { position } = geometry.attributes;
  const { count } = position;
  mesh.updateWorldMatrix(true, false);
  const p = new Vector3();
  const out = new Float32Array(count * 3);
  const mean = new Vector3();
  for (let i = 0; i < count; i += 1) {
    p.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld).toArray(out, i * 3);
    mean.addScaledVector(p, 1 / count);
  }
  if (wood) {
    // The direction in which the points are spread the most.
    direction.set(1, 0.9, 0.2);
    for (let step = 0; step < 12; step += 1) {
      const next = new Vector3();
      for (let i = 0; i < count; i += 7) {
        p.fromArray(out, i * 3).sub(mean);
        next.addScaledVector(p, p.dot(direction));
      }
      direction.copy(next).normalize();
    }
    for (let i = 0; i < count; i += 1) {
      p.fromArray(out, i * 3);
      p.addScaledVector(direction, -0.94 * p.dot(direction)).toArray(out, i * 3);
    }
  }
  geometry.setAttribute("grain", new BufferAttribute(out, 3));
}
