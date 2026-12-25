/* Vocal Sessions offline support.

   The app is index.html plus its files in css/ and js/, each with ?v=<version> in its address.
   - The page is fetched fresh when you're online, so updates arrive. A new version is only saved for offline
     use once the page AND every file it lists have downloaded, so the saved copy is never half old, half new, and
     (Q84) only shown then too: until it's all here, the saved version opens.
   - Versioned files never change, so they're served from the saved copy when there is one.
   - Other files (CHANGELOG.md) are fetched fresh, falling back to the saved copy.
   - Images rarely change, so they come from the saved copy.
   - Pinned libraries in js/vendor/<library>-<version>/ (Q42: pdf.js) are fetched the first time they're used, not at
     install, then always come from the saved copy. Their version is in the folder's name, so a release never fetches
     them again, and the clean-up below never removes them.
   - Sound files in audio/ (Q43: the piano's 17 notes in audio/piano/) are fetched the first time the pattern player
     makes its sound, then always come from the saved copy. Their addresses carry no version, so a release never
     fetches them again, and the clean-up below never removes them.
   - Classic (Q76), the 3.x app in classic/, has its own helper (classic/sw.js) and its own saved copy. This one answers
     nothing under classic/, and neither clears the other's copy: it only removes its own older ones (MINE).
   With no signal, or a network too slow to answer within 4 seconds, the saved copy is used. */
const CACHE = 'vocal-sessions-v4';
const MINE = /^vocal-sessions-/;
const EXTRA = ['./CHANGELOG.md', './icon.png?v=4', './splash/logo.png'];
const NET_TIMEOUT = 4000;
const UPDATE_WAIT = 30000; // pull to refresh: how long a new version's files may take
const IMAGE = /\.(png|jpe?g|webp|gif|svg|ico)$/i;
const APP_FILE = /\/(js|css)\/[^/]+$/;
const VENDOR = /\/js\/vendor\/[a-z0-9.-]+-\d[^/]*\/[^/]+$/i;
const SOUND = /\/audio\/.+\.mp3$/i;
const CLASSIC = new URL('classic/', self.registration.scope).pathname;

self.addEventListener('install', e => {
  e.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    try { const res = await fetch('./', { cache: 'reload' }); if (res.ok) await savePage(await res.text()); } catch (err) {}
    await Promise.all(EXTRA.map(u => cache.add(u).catch(() => {})));
  })());
  self.skipWaiting();
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of (await caches.keys()).filter(k => MINE.test(k) && k !== CACHE)) {
      await keepFetched(k).catch(() => {});
      await caches.delete(k);
    }
    await self.clients.claim();
  })());
});

// An older saved copy's libraries and sounds move to this one, so they aren't fetched again
async function keepFetched(name) {
  const from = await caches.open(name), to = await caches.open(CACHE);
  for (const req of await from.keys()) {
    const path = new URL(req.url).pathname;
    if (!path.startsWith(CLASSIC) && (VENDOR.test(path) || SOUND.test(path)) && !(await to.match(req))) await to.put(req, await from.match(req));
  }
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin || url.pathname.startsWith(CLASSIC)) return;
  if (isPage(req, url)) e.respondWith(page(e));
  else if ((APP_FILE.test(url.pathname) && url.search) || VENDOR.test(url.pathname) || SOUND.test(url.pathname) || IMAGE.test(url.pathname)) e.respondWith(cacheFirst(req));
  else e.respondWith(networkFirst(req, url));
});

const isPage = (req, url) => req.mode === 'navigate' || url.pathname.endsWith('/') || url.pathname.endsWith('.html');
const withTimeout = (p, ms = NET_TIMEOUT) => Promise.race([p, new Promise((_, reject) => setTimeout(() => reject(new Error('slow network')), ms))]);
const HOME = new URL(self.registration.scope).pathname;
const isApp = url => url.pathname === HOME || url.pathname === HOME + 'index.html';

// Q84 The app's own page. The saved version is shown until every file of a newer one is on the device, so a launch never
// gets the new page with some of its files missing. A launch waits NET_TIMEOUT in all, as before: on a good connection the
// new version arrives in that and opens at once; if not, it carries on downloading and opens next time. Pull to
// refresh's own check (not a navigation) waits longer for the files, since it reloads into the new version.
// Any other page (reference/) is only fetched, never saved as the app.
async function page(e) {
  const req = e.request, launch = req.mode === 'navigate';
  const cache = await caches.open(CACHE);
  const saved = (await cache.match('./')) || (await cache.match('./index.html'));
  const net = fetch(req);
  if (!isApp(new URL(req.url))) return withTimeout(net).catch(() => saved || Response.error());
  if (!saved) {
    const res = await net.catch(() => Response.error());
    if (res.ok) e.waitUntil(res.clone().text().then(savePage).catch(() => {}));
    return res;
  }
  const was = await saved.clone().text(), t0 = Date.now();
  const fresh = net.then(async res => {
    if (!res.ok) throw new Error('page ' + res.status);
    return { res, html: await res.clone().text() };
  });
  const whole = fresh.then(f => savePage(f.html));
  e.waitUntil(whole.catch(() => {}));
  try {
    const f = await withTimeout(fresh);
    if (f.html !== was) await withTimeout(whole, launch ? Math.max(0, NET_TIMEOUT - (Date.now() - t0)) : UPDATE_WAIT);
    return f.res;
  } catch (err) {
    return saved;
  }
}

// Save a version of the app for offline use, but only once every file it needs has downloaded.
const filesOf = html => [...html.matchAll(/(?:src|href)="((?:js|css)\/[^"?]+\?v=[^"]+)"/g)].map(m => m[1]);
async function savePage(html) {
  const files = filesOf(html);
  const cache = await caches.open(CACHE);
  const old = await cache.match('./'), was = old ? await old.text() : '';
  const fresh = await Promise.all(files.map(async f => {
    if (await cache.match(f)) return null;
    const r = await fetch(f, { cache: 'reload' });
    if (!r.ok) throw new Error('missing ' + f);
    // read it now: an unread response keeps its connection busy, and browsers only allow 6 per site
    return [f, new Response(await r.blob(), { headers: r.headers })];
  }));
  await Promise.all(fresh.filter(Boolean).map(([f, r]) => cache.put(f, r)));
  await cache.put('./', new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8' } }));
  // remove files that no saved version uses any more. Q84: the version this one replaces keeps its files until the next
  // launch, because it may be the one opening right now
  const keep = new Set(files.concat(filesOf(was)).map(f => new URL(f, self.registration.scope).href));
  for (const k of await cache.keys()) {
    const u = new URL(k.url);
    if (APP_FILE.test(u.pathname) && u.search && !keep.has(u.href)) await cache.delete(k);
  }
}

async function networkFirst(req, url) {
  const cache = await caches.open(CACHE);
  try {
    const res = await withTimeout(fetch(req));
    if (res && res.ok) cache.put(url.pathname, res.clone());
    return res;
  } catch (err) {
    return (await cache.match(url.pathname)) || (await cache.match(req, { ignoreSearch: true })) || Response.error();
  }
}

async function cacheFirst(req) {
  const hit = await caches.match(req);
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return res;
  } catch (err) {
    return Response.error();
  }
}
