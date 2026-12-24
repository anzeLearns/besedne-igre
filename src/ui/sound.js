// The sounds of the game. Each set is one file with all its sounds one after the
// other; src/data/sounds.js says where each of them is. A browser lets a page make
// a sound only after the first tap, so everything starts there.
import { asset } from "../assets.js";
import { SOUNDS } from "../data/sounds.js";

const STORAGE_KEY = "vislice-zvok-v1";
const LATE = 0.25; // seconds after which a sound no longer belongs to what is seen
const SCALE = [0, 2, 4, 7, 9, 12, 14, 16]; // each right letter of a word is one step higher

export const SETS = [["vestern", "Vestern"], ["risanka", "Risanka"], ["nezno", "Nežno"]];
export const SAMPLE = "solved"; // is heard when a set is chosen

function load() {
  try {
    const { on, set } = JSON.parse(localStorage.getItem(STORAGE_KEY)) || {};
    return { on: on !== false, set: SETS.some(([id]) => id === set) ? set : SETS[0][0] };
  } catch {
    return { on: true, set: SETS[0][0] };
  }
}

// Some browsers keep the short silence that every mp3 begins with, and all sounds then lie a little later.
function shiftOf(sounds, set) {
  const samples = sounds.getChannelData(0);
  const first = Math.min(...Object.values(SOUNDS[set]).flat().map(([start]) => start));
  const heard = samples.findIndex((sample) => Math.abs(sample) > 0.01) / sounds.sampleRate;
  return Math.abs(heard - first) < 0.08 ? heard - first : 0;
}

export class Sound {
  constructor() {
    Object.assign(this, load());
    this.files = new Map(); // set -> its file, not unpacked yet
    this.buffers = new Map(); // set -> its sounds
    this.last = {};
    this.playing = new Set();
    // An iPhone lets the sound start only at some of these.
    for (const type of ["pointerdown", "pointerup", "touchend", "click", "keydown"]) window.addEventListener(type, () => this.wake(), { capture: true, passive: true });
    document.addEventListener("visibilitychange", () => this.breathe());
  }

  save() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ on: this.on, set: this.set }));
    } catch {
      // Then it only holds until the page is closed.
    }
  }

  // Fetches the file of the chosen set, so that it is there at the first tap.
  fetch(set = this.set) {
    if (!this.files.has(set)) {
      const file = fetch(asset(`sound/${set}.mp3`)).then((answer) => (answer.ok ? answer.arrayBuffer() : Promise.reject(new Error(answer.status))));
      file.catch(() => this.files.delete(set));
      this.files.set(set, file);
    }
    return this.files.get(set);
  }

  open(set = this.set) {
    if (!this.buffers.has(set)) {
      const buffer = this.fetch(set).then((file) => this.context.decodeAudioData(file.slice(0))).then((sounds) => ({ sounds, shift: shiftOf(sounds, set) }));
      buffer.then(() => this.files.delete(set), () => this.buffers.delete(set));
      this.buffers.set(set, buffer);
    }
    return this.buffers.get(set);
  }

  wake() {
    if (!this.on || !window.AudioContext) return;
    if (!this.context) {
      this.context = new AudioContext({ latencyHint: "interactive" });
      this.out = this.context.createGain();
      this.out.gain.value = 0.85;
      // Holds back the loudest moments, when several sounds come together.
      const limit = this.context.createDynamicsCompressor();
      Object.entries({ threshold: -8, knee: 6, ratio: 12, attack: 0.003, release: 0.15 }).forEach(([name, value]) => (limit[name].value = value));
      this.out.connect(limit).connect(this.context.destination);
      this.open().catch(() => {});
    }
    this.breathe();
  }

  // No sound, and no work for the battery, when the page is not seen or the sound is off.
  breathe() {
    const { context } = this;
    if (!context) return;
    const wanted = this.on && !document.hidden;
    // Else the silent switch of an iPhone mutes a page, though the button here says that the sound is on.
    if (navigator.audioSession) navigator.audioSession.type = wanted ? "playback" : "auto";
    if (wanted && context.state !== "running") context.resume().catch(() => {});
    else if (!wanted && context.state === "running") context.suspend().catch(() => {});
  }

  // `step` raises the pitch along a scale, `wait` is in seconds, `volume` 0 to 1.
  async play(name, { step = 0, wait = 0, volume = 1 } = {}) {
    if (!this.on || !this.context || document.hidden) return;
    const { context, set } = this;
    const asked = performance.now();
    try {
      const { sounds, shift } = await this.open(set);
      if (context.state !== "running") await context.resume();
      const late = (performance.now() - asked) / 1000;
      if (!this.on || set !== this.set || late > LATE + wait) return;
      const takes = SOUNDS[set][name];
      if (!takes) return;
      // Not the same one twice in a row.
      let take = Math.floor(Math.random() * takes.length);
      if (takes.length > 1 && take === this.last[name]) take = (take + 1) % takes.length;
      this.last[name] = take;
      const [start, length] = takes[take];
      const source = context.createBufferSource();
      source.buffer = sounds;
      source.playbackRate.value = 2 ** (SCALE[Math.min(step, SCALE.length - 1)] / 12);
      const gain = context.createGain();
      gain.gain.value = volume;
      source.connect(gain).connect(this.out);
      this.playing.add(source);
      source.onended = () => {
        this.playing.delete(source);
        gain.disconnect();
      };
      source.start(context.currentTime + Math.max(0, wait - late), start + shift, length);
    } catch {
      // A game without a sound is still a game.
    }
  }

  stop() {
    for (const source of this.playing) source.stop();
  }

  toggle(on = !this.on) {
    this.on = on;
    this.save();
    if (on) this.wake();
    else this.stop();
    this.breathe();
  }

  choose(set) {
    this.stop();
    this.set = set;
    this.toggle(true);
    this.play(SAMPLE);
  }
}
