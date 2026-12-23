export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const damp = (a, b, rate, dt) => b + (a - b) * Math.exp(-rate * dt);

export const LANDS = 0.6;
export const ease = {
  inOut: (t) => t * t * (3 - 2 * t),
  out: (t) => 1 - (1 - t) ** 3,
  back: (t) => 1 + 2.7 * (t - 1) ** 3 + 1.7 * (t - 1) ** 2,
  // Falls like something heavy and settles after one low hop. It lands at LANDS.
  drop: (t) => (t < LANDS ? (t / LANDS) ** 2 : 1 - 0.14 * ((t - LANDS) / (1 - LANDS)) * (1 - (t - LANDS) / (1 - LANDS))),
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
    this.list.forEach((t) => (t.over ||= t.tag === tag));
    this.list = this.list.filter((t) => !t.over);
  }

  // Jump everything with this tag to its end state.
  finish(tag) {
    for (let guard = 0; guard < 6; guard += 1) {
      const ending = this.list.filter((t) => t.tag === tag);
      if (!ending.length) return;
      this.clear(tag);
      ending.forEach((t) => {
        t.fn(1);
        t.done?.();
      });
    }
  }

  update(dt) {
    if (!this.list.length) return;
    // A step may add tweens, which start with the next frame, or clear some.
    const now = this.list;
    const count = now.length;
    for (let i = 0; i < count; i += 1) {
      const t = now[i];
      if (t.over) continue;
      t.time += dt;
      if (t.time < 0) continue;
      const k = Math.min(1, t.time / t.duration);
      t.fn(k);
      if (k < 1 || t.over) continue;
      t.over = true;
      t.done?.();
    }
    this.list = this.list.filter((t) => !t.over);
  }
}
