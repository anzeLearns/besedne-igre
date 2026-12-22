export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const damp = (a, b, rate, dt) => b + (a - b) * Math.exp(-rate * dt);

export const ease = {
  inOut: (t) => t * t * (3 - 2 * t),
  out: (t) => 1 - (1 - t) ** 3,
  back: (t) => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2,
  elastic: (t) => (t <= 0 ? 0 : t >= 1 ? 1 : 2 ** (-9 * t) * Math.sin((t * 9 - 0.75) * 2.0944) + 1),
  bounce(t) {
    if (t < 1 / 2.75) return 7.5625 * t * t;
    if (t < 2 / 2.75) return 7.5625 * (t - 1.5 / 2.75) ** 2 + 0.75;
    if (t < 2.5 / 2.75) return 7.5625 * (t - 2.25 / 2.75) ** 2 + 0.9375;
    return 7.5625 * (t - 2.625 / 2.75) ** 2 + 0.984375;
  }
};

export class Tweens {
  constructor() {
    this.list = [];
  }

  add({ tag = "", delay = 0, duration, fn, done }) {
    const tween = { tag, time: -delay, duration, fn, done };
    this.list.push(tween);
    return tween;
  }

  clear(tag) {
    this.list = this.list.filter((t) => t.tag !== tag);
  }

  // Jump everything with this tag to its end state.
  finish(tag) {
    for (let guard = 0; guard < 6; guard += 1) {
      const ending = this.list.filter((t) => t.tag === tag);
      if (!ending.length) return;
      this.list = this.list.filter((t) => t.tag !== tag);
      ending.forEach((t) => {
        t.fn(1);
        t.done?.();
      });
    }
  }

  update(dt) {
    for (const t of [...this.list]) {
      t.time += dt;
      if (t.time < 0) continue;
      const k = Math.min(1, t.time / t.duration);
      t.fn(k);
      if (k >= 1) {
        this.list.splice(this.list.indexOf(t), 1);
        t.done?.();
      }
    }
  }
}
