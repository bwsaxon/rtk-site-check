// Caches the app shell so the base-station check works with no signal.
// Carrier tiles you've already looked up are cached too, so revisited areas work offline.
// Map tiles and address lookups still need a connection.
const C='rtk-check-v3';
const SHELL=['./','index.html','manifest.webmanifest','icon.svg',
 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js',
 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css',
 'https://cdn.jsdelivr.net/npm/h3-js@4.1.0/dist/h3-js.umd.js'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.hostname.endsWith('openstreetmap.org'))return;
  // network first for the page (picks up new station data), cache fallback offline
  e.respondWith(fetch(e.request).then(r=>{if(r.ok){const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp))}return r}).catch(()=>caches.match(e.request)));
});
