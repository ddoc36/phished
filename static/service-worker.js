// Service worker minimale: rende l'app installabile e tiene in cache i file statici.
const CACHE = "phished-v7";
const SHELL = ["/static/css/fonts.css", "/static/css/style.css", "/static/js/shared-helpers.js", "/static/js/game-play.js", "/static/js/linklab-stories-academy.js",
  "/static/js/glossary.js", "/static/js/lofi-music.js", "/static/js/phishy-mascot.js", "/static/js/landing-page.js", "/static/js/home-profile-settings.js", "/static/app-icon.svg", "/manifest.webmanifest",
  "/static/fonts/fredoka-latin.woff2", "/static/fonts/fredoka-latin-ext.woff2", "/static/fonts/nunito-latin.woff2",
  "/static/fonts/nunito-latin-ext.woff2", "/static/fonts/jetbrains-mono-latin.woff2", "/static/fonts/jetbrains-mono-latin-ext.woff2"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname.startsWith("/api/")) return;
  e.respondWith(
    fetch(e.request)
      .then((res) => {
        const copy = res.clone();
        caches.open(CACHE).then((c) => c.put(e.request, copy));
        return res;
      })
      .catch(() => caches.match(e.request).then((r) => r || caches.match("/")))
  );
});
