/* Minimal service worker: network-first for everything, falls back to the last cached copy when offline.
   Only same-origin GET requests are cached. Bump VER to drop old caches. */
const VER = "yn-v1", SHELL = ["./", "index.html", "css/style.css", "js/app.js", "js/filters.js", "manifest.webmanifest"];
self.addEventListener("install", e => { e.waitUntil(caches.open(VER).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== VER).map(x => caches.delete(x)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin) return;
  e.respondWith(fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(VER).then(c => c.put(r, cp)); } return res; }).catch(() => caches.match(r).then(m => m || caches.match("index.html"))));
});
