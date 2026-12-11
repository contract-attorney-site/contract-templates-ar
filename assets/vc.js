/* عدّاد المشاهدات #vc — للصفحات اللى فيها الـspan ومفيش فيها سكربت تعبئة.
   بيقرا TOTAL من GoatCounter (نفس الخدمة اللى الموقع بيستخدمها أصلًا) مرة كل ساعة،
   بيحجز عرض الرقم قبل ما يجى (صفر انزياح)، ولو الطلب فشل السطر بيتخفى بدل ما يفضل "...".
   الحاجز الأول: لو الصفحة فيها سكربت تعبئة داخلى، الملف ده مبيعملش حاجة. */
(function(){
if(!document.getElementById('vc'))return;
var sc=document.querySelectorAll('script:not([src])');
for(var i=0;i<sc.length;i++){if(sc[i].textContent.indexOf('counter/TOTAL')>-1)return;}
var e=document.getElementById('vc'),p=e.parentElement;if(!p)return;
try{var cs=window.getComputedStyle(p);
 if(parseFloat(cs.fontSize)===0){
  for(var j=0;j<p.childNodes.length;j++){var n=p.childNodes[j];
   if(n.nodeType===3&&n.textContent.replace(/\s/g,'')!==''){
     var w=document.createElement('span');w.style.cssText='font-size:13px;color:#D7E0EE';
     p.insertBefore(w,n);w.appendChild(n);break;}}}
}catch(x){}
function set(t){e.textContent=t;}
var c=null;try{c=sessionStorage.getItem('vc_n');}catch(x){}
if(c){set(c);return;}
e.style.minWidth='52px';
function hide(){p.style.display='none';}
if(!window.fetch){hide();return;}
fetch('https://mashroo1.goatcounter.com/counter/TOTAL.json',{mode:'cors'})
 .then(function(r){if(!r.ok)throw 0;return r.json();})
 .then(function(d){var n=d&&(d.count||d.count_unique);if(!n||n==='0')throw 0;set(n);try{sessionStorage.setItem('vc_n',n);}catch(x){}})
 .catch(hide);})();
