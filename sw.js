const V='mtbe-studio-v5', FILES=['./','index.html','app.js','style.css','manifest.webmanifest','icons/icon-192.png'];
self.addEventListener('install',e=>self.skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(FILES))));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(u.pathname.endsWith('data.json')||u.pathname.includes('/videos/')||u.origin!==location.origin){return;}
  e.respondWith(fetch(e.request).then(r=>{const c=r.clone();caches.open(V).then(x=>x.put(e.request,c));return r;}).catch(()=>caches.match(e.request)));
});
