/* FINGAME 서비스 워커 — 게임 화면은 오프라인 실행, 뉴스는 항상 최신 우선 */
const V='fingame-v3';
const SHELL=['./','./index.html','./manifest.webmanifest','./pwa/icon-192.png','./pwa/icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin)return;
  const net=()=>fetch(e.request).then(r=>{if(r.ok){const c=r.clone();caches.open(V).then(x=>x.put(e.request,c))}return r});
  if(u.pathname.endsWith('news.json')||e.request.mode==='navigate'){e.respondWith(net().catch(()=>caches.match(e.request).then(r=>r||caches.match('./index.html'))));return}
  e.respondWith(caches.match(e.request).then(r=>r||net()));
});
