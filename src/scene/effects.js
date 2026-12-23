import {
  AdditiveBlending, BufferAttribute, BufferGeometry, Color, CanvasTexture, DynamicDrawUsage, ExtrudeGeometry, Group,
  InstancedMesh, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial, NormalBlending, Object3D, PlaneGeometry, Points,
  Quaternion, ShaderMaterial, Shape, Vector3, DoubleSide
} from "../../vendor/three.js";

const CONFETTI = ["#ff4d6d", "#ffd23f", "#3ddc97", "#4cc9f0", "#ff8a1f", "#b388ff", "#ffffff"];

const DUST = new Color("#fff3df");

// A soft round cloud with a few lumps, so that puffs do not look like balls.
function cloud() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const c = canvas.getContext("2d");
  for (const [x, y, r] of [[64, 66, 46], [42, 58, 30], [86, 56, 32], [58, 38, 28], [78, 84, 30], [46, 84, 26]]) {
    const g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, "rgba(255,255,255,.6)");
    g.addColorStop(0.55, "rgba(255,255,255,.32)");
    g.addColorStop(1, "rgba(255,255,255,0)");
    c.fillStyle = g;
    c.fillRect(0, 0, 128, 128);
  }
  return new CanvasTexture(canvas);
}

// Dust puffs, confetti and the stars around a knocked-out cowboy.
export class Effects {
  constructor(scene, calm) {
    this.calm = calm;
    this.dummy = new Object3D();
    const pool = (geometry, material, count) => {
      const mesh = new InstancedMesh(geometry, material, count);
      mesh.instanceMatrix.setUsage(DynamicDrawUsage);
      mesh.frustumCulled = false;
      const off = new Matrix4().makeScale(0, 0, 0);
      for (let i = 0; i < count; i += 1) mesh.setMatrixAt(i, off);
      scene.add(mesh);
      mesh.count = 0; // nothing to draw until something flies
      return { mesh, items: [], next: 0, count };
    };
    this.dust = pool(new PlaneGeometry(0.62, 0.62), new MeshBasicMaterial({ map: cloud(), transparent: true, opacity: 0.7, depthWrite: false }), 60);
    this.paper = pool(new PlaneGeometry(0.11, 0.17), new MeshStandardMaterial({ roughness: 0.6, side: DoubleSide }), calm ? 40 : 170);
    for (let i = 0; i < this.paper.count; i += 1) this.paper.mesh.setColorAt(i, new Color(CONFETTI[i % CONFETTI.length]));

    const shape = new Shape();
    for (let i = 0; i < 10; i += 1) {
      const r = i % 2 ? 0.045 : 0.1;
      const a = (i / 10) * Math.PI * 2;
      shape[i ? "lineTo" : "moveTo"](Math.sin(a) * r, Math.cos(a) * r);
    }
    const geometry = new ExtrudeGeometry(shape, { depth: 0.03, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 3 });
    geometry.center();
    this.halo = new Group();
    const gold = new MeshStandardMaterial({ color: "#ffd23f", emissive: "#a86a00", roughness: 0.3, metalness: 0.3 });
    for (let i = 0; i < 5; i += 1) this.halo.add(new Mesh(geometry, gold));
    this.halo.visible = false;
    scene.add(this.halo);
    this.haloTarget = null;
    this.haloScale = 0;
    this.scale = 1;
    this.shade = new Color();
    this.shift = new Vector3();
    this.turn = new Quaternion();
  }

  // Dust takes the colour of the light once for each world: lit clouds, one above
  // the other, cost a phone more than the whole cowboy.
  light(sun, power, sky, strength) {
    const { color } = this.dust.mesh.material;
    color.copy(sun).multiplyScalar(power * 0.17).add(this.shade.copy(sky).multiplyScalar(0.25 + strength * 0.45)).multiply(DUST);
    const most = Math.max(color.r, color.g, color.b);
    if (most > 1) color.multiplyScalar(1 / most);
  }

  puff(at, size = 1, count = 8, ring = false) {
    for (let i = 0; i < (this.calm ? Math.ceil(count / 3) : count); i += 1) {
      const a = Math.random() * Math.PI * 2;
      const v = (ring ? 2.2 : 1.1) * (0.5 + Math.random()) * size * this.scale;
      this.spawn(this.dust, {
        p: at.clone().add(this.shift.set(Math.cos(a), Math.random() - 0.5, Math.sin(a)).multiplyScalar(0.22 * size * this.scale)),
        v: new Vector3(Math.cos(a) * v, (0.4 + Math.random()) * (ring ? 0.7 : 1.1) * this.scale, Math.sin(a) * v * 0.6),
        life: 0, max: 0.55 + Math.random() * 0.45, turn: Math.random() * 6, size: size * (0.6 + Math.random() * 0.8) * this.scale
      });
    }
  }

  confetti(at, power = 1) {
    const n = Math.round((this.calm ? 24 : 90) * power);
    for (let i = 0; i < n; i += 1) {
      const a = Math.random() * Math.PI * 2;
      const r = Math.random() * 2.6;
      this.spawn(this.paper, {
        p: at.clone(),
        v: new Vector3(Math.cos(a) * r, 4.2 + Math.random() * 4.2, Math.sin(a) * r * 0.7).multiplyScalar(this.scale),
        q: new Quaternion().random(),
        spin: new Vector3(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).normalize(),
        rate: 4 + Math.random() * 9, life: 0, max: 2.2 + Math.random() * 1.2, size: this.scale * (0.8 + Math.random() * 0.6), sway: Math.random() * 6
      });
    }
  }

  spawn(pool, item) {
    item.slot = pool.next;
    pool.next = (pool.next + 1) % pool.count;
    const old = pool.items.findIndex((other) => other.slot === item.slot);
    if (old < 0) pool.items.push(item);
    else pool.items[old] = item;
    pool.mesh.count = pool.count;
  }

  stars(target) {
    this.haloTarget = target;
    if (target) this.halo.visible = true;
  }

  update(dt, now) {
    const d = this.dummy;
    const q = this.turn;
    for (const pool of [this.dust, this.paper]) {
      if (!pool.items.length) continue;
      pool.items = pool.items.filter((it) => {
        it.life += dt;
        const k = it.life / it.max;
        if (pool === this.dust) {
          it.v.multiplyScalar(Math.exp(-4 * dt));
          d.scale.setScalar(k >= 1 ? 0 : it.size * (0.5 + k) * (1 - k ** 3));
          d.rotation.set(0, 0, it.turn + k * 0.6);
        } else {
          it.v.y -= 7.5 * dt * this.scale;
          it.v.multiplyScalar(Math.exp(-1.5 * dt));
          it.p.x += Math.sin(now * 5 + it.sway) * dt * 0.5 * this.scale;
          it.q.multiply(q.setFromAxisAngle(it.spin, it.rate * dt));
          d.quaternion.copy(it.q);
          d.scale.setScalar(k >= 1 ? 0 : it.size * Math.min(1, (1 - k) * 4));
        }
        it.p.addScaledVector(it.v, dt);
        d.position.copy(it.p);
        d.updateMatrix();
        pool.mesh.setMatrixAt(it.slot, d.matrix);
        return k < 1;
      });
      pool.mesh.instanceMatrix.needsUpdate = true;
      if (!pool.items.length) pool.mesh.count = 0;
    }

    this.haloScale += ((this.haloTarget ? 1 : 0) - this.haloScale) * Math.min(1, dt * 7);
    this.halo.visible = this.haloScale > 0.02;
    if (this.halo.visible) {
      if (this.haloTarget) {
        this.haloTarget.localToWorld(this.halo.position.set(0, 1.22, 0));
        this.halo.position.z += 0.02;
      }
      this.halo.children.forEach((star, i) => {
        const a = now * 3.1 + (i / 5) * Math.PI * 2;
        star.position.set(Math.cos(a) * 0.86, Math.sin(a * 2) * 0.07, Math.sin(a) * 0.72);
        star.rotation.set(0, now * 4 + i, 0);
      });
      this.halo.scale.setScalar(this.haloScale * this.scale);
    }
  }
}

// Ambient motes: fireflies, sprinkles, petals, dust – animated on the GPU. They stay
// behind the gallows, drift slowly and hardly twinkle.
export class Motes {
  constructor(scene) {
    const n = 80;
    const seed = new Float32Array(n * 4);
    for (let i = 0; i < seed.length; i += 1) seed[i] = Math.random();
    const geometry = new BufferGeometry();
    geometry.setAttribute("position", new BufferAttribute(new Float32Array(n * 3), 3));
    geometry.setAttribute("seed", new BufferAttribute(seed, 4));
    geometry.setAttribute("tint", new BufferAttribute(new Float32Array(n * 3), 3));
    this.uniforms = { time: { value: 0 }, size: { value: 0.06 }, fall: { value: 0 }, sway: { value: 1 }, glow: { value: 0 }, px: { value: 800 }, fade: { value: 0 } };
    this.points = new Points(geometry, new ShaderMaterial({
      uniforms: this.uniforms, transparent: true, depthWrite: false, toneMapped: false,
      vertexShader: `
        attribute vec4 seed; attribute vec3 tint;
        uniform float time, size, fall, sway, px;
        varying vec3 vTint; varying float vA;
        void main() {
          float s = 0.6 + seed.w;
          vec3 p = vec3(mix(-7.0, 12.0, seed.x), 0.0, mix(-12.0, 0.0, seed.z));
          p.y = 7.0 * fract(seed.y - time * fall * s / 7.0) - 0.4;
          p.x += sin(time * 0.16 * s + seed.y * 40.0) * sway * 0.5;
          p.y += sin(time * 0.21 * s + seed.x * 50.0) * sway * 0.18;
          vTint = tint;
          float y = (p.y + 0.4) / 7.0;
          vA = smoothstep(0.0, 0.1, y) * smoothstep(1.0, 0.88, y) * (0.68 + 0.26 * sin(time * (0.25 + 0.35 * seed.w) + seed.z * 30.0));
          vec4 mv = modelViewMatrix * vec4(p, 1.0);
          gl_Position = projectionMatrix * mv;
          gl_PointSize = size * s * px / -mv.z;
        }`,
      fragmentShader: `
        uniform float glow, fade; varying vec3 vTint; varying float vA;
        void main() {
          float d = length(gl_PointCoord - 0.5) * 2.0;
          float a = mix(smoothstep(1.0, 0.75, d), pow(max(0.0, 1.0 - d), 1.8) * 1.6, glow);
          gl_FragColor = vec4(vTint + glow * smoothstep(0.35, 0.0, d) * 0.6, a * vA * fade);
          #include <colorspace_fragment>
        }`
    }));
    this.points.frustumCulled = false;
    this.points.renderOrder = 5;
    scene.add(this.points);
  }

  set(config) {
    const tint = this.points.geometry.attributes.tint;
    const c = new Color();
    for (let i = 0; i < tint.count; i += 1) {
      c.set(config.colors[i % config.colors.length]);
      tint.setXYZ(i, c.r, c.g, c.b);
    }
    tint.needsUpdate = true;
    this.points.geometry.setDrawRange(0, config.count);
    const u = this.uniforms;
    u.size.value = config.size * (config.glow ? 3.2 : 1.4);
    u.fall.value = config.fall;
    u.sway.value = config.sway;
    u.glow.value = config.glow;
    this.points.material.blending = config.glow ? AdditiveBlending : NormalBlending;
  }
}
