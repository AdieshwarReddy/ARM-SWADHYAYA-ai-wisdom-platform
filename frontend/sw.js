const CACHE_NAME = "arm-swadhyaya-static-v2";
const PUBLIC_SCRIPTURE_CACHE = "arm-swadhyaya-public-corpus-v1";
const STATIC_ASSETS = [
  "./",
  "./index.html",
  "./styles.css",
  "./app.js",
  "./manifest.webmanifest"
];

const PUBLIC_API_PREFIXES = [
  "/v1/verses",
  "/v1/stories",
  "/v1/daily",
  "/v1/library/collections",
  "/v1/offline-bundle"
];

const PRIVATE_API_PREFIXES = [
  "/v1/guidance",
  "/v1/session",
  "/v1/multimodal",
  "/v1/admin",
  "/v1/feedback"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS))
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  // Privacy rule: never cache POST requests or private session/problem/telemetry routes.
  if (req.method !== "GET" || PRIVATE_API_PREFIXES.some((p) => req.url.includes(p))) {
    return;
  }

  // Stale-while-revalidate for public redistributable scriptures & daily wisdom only.
  if (PUBLIC_API_PREFIXES.some((p) => req.url.includes(p))) {
    event.respondWith(
      caches.open(PUBLIC_SCRIPTURE_CACHE).then((cache) =>
        cache.match(req).then((cached) => {
          const networkFetch = fetch(req).then((resp) => {
            if (resp && resp.ok) {
              cache.put(req, resp.clone());
            }
            return resp;
          });
          return cached || networkFetch;
        })
      )
    );
    return;
  }

  event.respondWith(
    caches.match(req).then((cached) => cached || fetch(req))
  );
});
