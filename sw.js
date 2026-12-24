// Offline-Fähigkeit mit "Netzwerk zuerst" für die Seite selbst:
// Online kommt immer die neueste Version, offline die zuletzt gespeicherte.
const CACHE = "stille-v41";
const AUDIO = "stille-audio-v3"; // Sprachdateien: unveränderlich, bleiben über Updates erhalten
// Neu kodierte Stimmdateien (96 statt 64 kbit/s): v2 = Metta + Kurze Pause, v3 = Ankommen im Atem.
// Ältere Audio-Caches werden übernommen, nur die ersetzten Dateien neu geladen.
const OLD_AUDIO = [["stille-audio-v2", /\/audio\/atem-/], ["stille-audio-v1", /\/audio\/(metta|pause|atem)-/]];
const ASSETS = ["./", "./index.html", "./manifest.webmanifest", "./icons/icon.svg",
  "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png"];

self.addEventListener("install", (e) => {
  // cache: "reload" umgeht den HTTP-Cache (GitHub Pages: max-age=600)
  e.waitUntil(caches.open(CACHE)
    .then((c) => c.addAll(ASSETS.map((u) => new Request(u, { cache: "reload" }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(migrateAudio().then(() => caches.keys())
    .then((keys) => Promise.all(keys.filter((k) => k !== CACHE && k !== AUDIO).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

async function migrateAudio() {
  const to = await caches.open(AUDIO);
  for (const [name, replaced] of OLD_AUDIO) {
    if (!(await caches.has(name))) continue;
    const from = await caches.open(name);
    for (const req of await from.keys()) {
      if (replaced.test(new URL(req.url).pathname) || (await to.match(req))) continue;
      const res = await from.match(req); if (res) await to.put(req, res);
    }
  }
}

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;

  const isPage = req.mode === "navigate" || req.destination === "document";
  if (isPage) {
    // Netzwerk zuerst, ohne HTTP-Cache; offline: gespeicherte Seite
    e.respondWith(
      fetch(req, { cache: "no-store" })
        .then((res) => {
          if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put("./index.html", copy)); }
          return res;
        })
        .catch(() => caches.match("./index.html").then((r) => r || caches.match("./")))
    );
    return;
  }

  // Geführte Meditationen: einmal laden, danach offline aus dem Cache
  if (new URL(req.url).pathname.includes("/audio/")) {
    e.respondWith(caches.open(AUDIO).then((c) => c.match(req).then((hit) => hit || fetch(req).then((res) => {
      if (res.ok && res.status === 200) c.put(req, res.clone());
      return res;
    }))));
    return;
  }

  // Icons & Manifest: gespeicherte Version sofort, im Hintergrund auffrischen
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then((hit) => {
      const net = fetch(req).then((res) => {
        if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
        return res;
      }).catch(() => hit);
      return hit || net;
    })
  );
});
