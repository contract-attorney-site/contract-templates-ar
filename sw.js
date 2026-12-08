/* خدمة العمل: كاش للسرعة، ومن غير أي صفحة احتياطية مختلفة عن المطلوب.
   نسخة الكاش: v3 — v2 كانت بترجّع index.html لأي صفحة مش متخزنة عند فشل الشبكة. */
const C='motjar-ar-v3';
const PRE=['./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./style.css','./extras.js'];
const OFFLINE='<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>مفيش اتصال بالإنترنت</title><body style="font-family:system-ui,Tahoma,sans-serif;padding:48px 20px;text-align:center;background:#f7f5f0;color:#12263A"><h1 style="font-size:22px;margin:0 0 12px">مفيش اتصال بالإنترنت</h1><p style="font-size:16px;line-height:1.9;margin:0">الصفحة اللي طلبتها مش متخزنة على جهازك، والاتصال بالموقع مش شغال دلوقتي.<br>جرّب تاني لما الاتصال يرجع.</p></body></html>';
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>Promise.allSettled(PRE.map(u=>c.add(u)))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;
  if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(u.origin!==location.origin)return;
  e.respondWith(
    fetch(r).then(res=>{
      if(res.ok){const cp=res.clone();caches.open(C).then(c=>c.put(r,cp));}
      return res;
    }).catch(()=>caches.match(r,{ignoreSearch:true}).then(hit=>{
      if(hit)return hit;
      // ممنوع نرجّع صفحة HTML غير اللي اتطلبت: صفحة «مفيش اتصال» صريحة، أو فشل طبيعي
      if(r.mode==='navigate')return new Response(OFFLINE,{status:503,statusText:'Offline',headers:{'Content-Type':'text/html; charset=utf-8'}});
      return Response.error();
    }))
  );
});
