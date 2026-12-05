const C='njr-v2';
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(['./','icon-192.png','icon-512.png','manifest.json']).catch(()=>{})))});
/* Clear out older caches when a new version of this file takes over. */
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('njr-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);
  if(r.method!=='GET')return;
  /* Pages: always try the network first, so updates arrive straight away; keep each page (Stable, Beta, Test) for offline use. */
  if(r.mode==='navigate'){e.respondWith(fetch(r,{cache:'no-store'}).then(x=>{if(x.ok){const y=x.clone();e.waitUntil(caches.open(C).then(c=>c.put(r,y)).catch(()=>{}))}return x}).catch(()=>caches.match(r).then(h=>h||caches.match('./'))));return}
  /* Our own files (icons, fonts, globe pictures, map data): show the saved copy instantly, and refresh it in the background so changes arrive next time. */
  if(u.origin===location.origin){e.respondWith(caches.open(C).then(c=>c.match(r).then(h=>{const f=fetch(r).then(x=>{if(x.ok)c.put(r,x.clone());return x}).catch(()=>h);if(h){e.waitUntil(f.catch(()=>{}));return h}return f})))}});
