// Minimal service worker: caches the app shell so it opens quickly and offline.
// Checks themselves always go to the server.
const CACHE = "kavach-v3";
const SHARE_CACHE = "kavach-share";
const SHELL = [
  "/", "/static/style.css", "/static/app.js", "/static/guide.js", "/guide",
  "/static/icon-192.png", "/manifest.webmanifest",
];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((cache) => cache.addAll(SHELL)));
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE && k !== SHARE_CACHE).map((k) => caches.delete(k))))
  );
  self.clients.claim();
});

// Share target: WhatsApp → Share → Kavach sends a POST with text and/or an image.
// Keep the image in a cache, then open the app, which picks it up and checks it.
async function handleShare(request) {
  const form = await request.formData();
  const params = new URLSearchParams();
  for (const key of ["title", "text", "url"]) {
    const value = form.get(key);
    if (typeof value === "string" && value) params.set(key, value.slice(0, 4000));
  }
  const image = form.get("image");
  if (image && typeof image !== "string" && image.size) {
    const cache = await caches.open(SHARE_CACHE);
    await cache.put("/shared-image", new Response(image, { headers: { "Content-Type": image.type || "image/jpeg" } }));
    params.set("image", "1");
  }
  return Response.redirect("/?" + params.toString(), 303);
}

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (event.request.method === "POST" && url.origin === location.origin && url.pathname === "/share") {
    event.respondWith(handleShare(event.request));
    return;
  }
  if (event.request.method !== "GET" || url.origin !== location.origin) return;
  // Network first, so a new version shows up right away; fall back to the cache offline.
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        if (response.ok && SHELL.includes(url.pathname)) {
          const copy = response.clone();
          caches.open(CACHE).then((cache) => cache.put(url.pathname, copy));
        }
        return response;
      })
      .catch(() => caches.match(url.pathname))
  );
});
