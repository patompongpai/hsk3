// Offline support for the whole site. Pages are network first, so an edit to any app shows the next time it is
// opened online: no version number to bump here. The list of apps comes from apps.js.
importScripts('apps.js');
const CACHE = 'lang-v1', FONTS = 'hsk3-fonts', WAIT = 4000;
const SHELL = ['./', 'apps.js', 'shell.js', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png'];
const url = p => new URL(p, self.registration.scope).href;
const keep = async (key, r) => { if (r.status === 200 && !r.redirected) await (await caches.open(CACHE)).put(key, r); };

self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(CACHE);
  await c.addAll(SHELL.map(p => new Request(url(p), { cache: 'reload' })));
  // one broken app must not stop the others from being saved
  await Promise.allSettled(self.APPS.map(a => c.add(new Request(url(a.dir + '/'), { cache: 'reload' }))));
  await self.skipWaiting();
})()));

self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k !== CACHE && k !== FONTS) await caches.delete(k);
  await self.clients.claim();
})()));

self.addEventListener('fetch', e => {
  const req = e.request, u = new URL(req.url);
  if (req.method !== 'GET' || req.headers.has('range')) return;
  if (u.hostname === 'fonts.googleapis.com' || u.hostname === 'fonts.gstatic.com') {
    e.respondWith((async () => {
      const c = await caches.open(FONTS), hit = await c.match(req);
      if (hit) return hit;
      const r = await fetch(req);
      c.put(req, r.clone());
      return r;
    })());
    return;
  }
  if (u.origin !== location.origin) return;
  // Pages are stored under their folder address; the host redirects /x and /x/index.html to /x/.
  let key = u.origin + u.pathname;
  if (req.mode === 'navigate') key = key.replace(/index\.html$/, '').replace(/\/([^/.]+)$/, '/$1/');
  const net = fetch(req).then(r => { e.waitUntil(keep(key, r.clone()).catch(() => {})); return r; });
  e.waitUntil(net.catch(() => {}));
  e.respondWith((async () => {
    const hit = await caches.match(key);
    if (!hit) return net;
    const slow = new Promise(ok => setTimeout(ok, WAIT, hit.clone()));
    return Promise.race([net.then(r => r.status >= 500 ? hit : r, () => hit), slow]);
  })());
});
