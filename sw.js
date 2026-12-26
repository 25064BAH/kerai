// Réseau d'abord : toujours la dernière version, le cache ne sert que hors ligne
const CACHE="kerai-v1";
self.addEventListener("fetch",e=>{const u=new URL(e.request.url);
if(e.request.method!="GET"||u.origin!=location.origin||!/(\/|\.(html|js|css|png|woff2|webmanifest))$/.test(u.pathname))return;
e.respondWith(fetch(e.request).then(r=>{if(r.ok){const c=r.clone();caches.open(CACHE).then(x=>x.put(e.request,c))}return r}).catch(()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||Response.error())))});

self.addEventListener('install', (event) => {
  self.skipWaiting(); // Force la nouvelle version à s'installer immédiatement
});
self.addEventListener('activate', (event) => {
  event.waitUntil(clients.claim()); // Prend le contrôle tout de suite
});

const API_BASE = "https://kerai-ivory.vercel.app";