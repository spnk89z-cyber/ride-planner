// Browser PWA only. Never cache private API responses, OTA manifests or APK downloads.
const CACHE_PREFIX = 'ride-planner-shell-';
const CACHE = CACHE_PREFIX+'v23';
const SHELL = ['./','./index.html','./manifest.webmanifest','./icon-512.png','./privacy.html'];
self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(SHELL)));
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k=>k.startsWith(CACHE_PREFIX)&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));
});
self.addEventListener('fetch', event => {
  const request=event.request, url=new URL(request.url), root=new URL(self.registration.scope);
  if(request.method!=='GET'||url.origin!==root.origin||!url.pathname.startsWith(root.pathname))return;
  const path=url.pathname.slice(root.pathname.length);
  if(request.mode==='navigate'&&['','index.html','app.html'].includes(path)){
    event.respondWith((async()=>{
      const cache=await caches.open(CACHE);
      const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),3500);
      try {
        const response=await fetch(request,{cache:'no-cache',signal:controller.signal});
        if(!response.ok)throw Error('navigation unavailable');
        if(!url.search)await cache.put('./index.html',response.clone());
        return response;
      }catch{
        return await cache.match('./index.html')||Response.error();
      }finally{clearTimeout(timer)}
    })());return;
  }
  if(['manifest.webmanifest','icon-512.png','privacy.html'].includes(path)){
    event.respondWith(caches.open(CACHE).then(async cache=>await cache.match('./'+path)||fetch(request)));return;
  }
});
