// Offline support. Big, rarely changing art is served from the cache first;
// everything else comes from the network with the cache as a fallback.
const CACHE = "vislice-v14";
const SHELL = [
  "./", "./index.html", "./styles.css", "./manifest.webmanifest", "./vendor/three.js",
  "./src/main.js", "./src/assets.js", "./src/native.js",
  "./src/data/na-crko-data.js", "./src/data/bosses.js", "./src/game/na-crko-engine.js", "./src/game/na-crko-state.js", "./src/game/na-crko-storage.js", "./src/game/challenge.js", "./src/game/word-level.js", "./src/game/boss.js", "./src/game/wardrobe.js",
  "./src/scene/stage.js", "./src/scene/framing.js", "./src/scene/grain.js", "./src/scene/backdrop.js", "./src/scene/effects.js", "./src/scene/hangman.js", "./src/scene/boss.js", "./src/scene/thieves.js", "./src/scene/chest.js", "./src/scene/look.js", "./src/scene/paint.js", "./src/scene/rope.js", "./src/scene/boards.js", "./src/scene/tiles.js", "./src/scene/tween.js", "./src/scene/worlds.js", "./src/scene/props.js", "./src/scene/spots.js",
  "./src/ui/view.js", "./src/ui/rules.js", "./src/ui/wardrobe.js", "./src/ui/fallback.js", "./src/ui/sound.js", "./src/data/sounds.js"
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL.map((url) => new Request(url, { cache: "reload" })))).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

function store(request, response) {
  if (response.status === 200) {
    const copy = response.clone();
    caches.open(CACHE).then((cache) => cache.put(request, copy)).catch(() => {});
  }
  return response;
}

self.addEventListener("fetch", (event) => {
  const { request } = event;
  const url = new URL(request.url);
  if (request.method !== "GET" || url.origin !== location.origin) return;

  if (url.pathname.includes("/assets/") || url.pathname.includes("/vendor/")) {
    event.respondWith(caches.match(request).then((hit) => hit || fetch(request).then((r) => store(request, r))));
    return;
  }
  // "no-cache" asks the server whether the browser's own copy is still current.
  event.respondWith(
    fetch(request, { cache: "no-cache" }).then((r) => store(request, r)).catch(async () =>
      (await caches.match(request)) || (await caches.match(request, { ignoreSearch: true })) || caches.match("./index.html"))
  );
});
