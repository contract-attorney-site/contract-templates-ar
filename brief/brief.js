(function(){
var WA='https://wa.me/201094475294?text=';
var root=document.getElementById('brief');if(!root)return;
var types=JSON.parse(document.getElementById('brief-types').textContent);
var countries=['مصر','السعودية','الإمارات','الكويت','قطر','البحرين','عُمان','الأردن','لبنان','العراق','سوريا','اليمن','ليبيا','تونس','الجزائر','المغرب','السودان','فلسطين'];
var A={};
var steps=[
{k:'type',q:'ما نوع العقد؟',kind:'select',opts:types.concat(['لا أعرف'])},
{k:'role',q:'ما دورك؟',kind:'radio',opts:['طرف أول','طرف ثان','وسيط','لا أعرف']},
{k:'country',q:'في أي دولة سينفذ العقد؟',hint:'نسأل لأن القانون يختلف من دولة لأخرى.',kind:'select',opts:countries.concat(['غير ذلك']),other:true},
{k:'parties',q:'من هم الأطراف؟',kind:'parties'},
{k:'deal',q:'ما أهم ما اتفقتم عليه؟',hint:'مثل المبلغ والمدة والالتزامات. اكتب باختصار. لا ترسل أرقام هويات أو حسابات بنكية.',kind:'text'},
{k:'when',q:'متى تحتاج العقد؟',kind:'radio',opts:['عاجل','خلال أسبوع','لا يوجد موعد']}
];
var i=0,box=document.getElementById('brief-step'),bar=document.getElementById('brief-bar'),live=document.getElementById('brief-live'),prog=document.getElementById('brief-prog');
function el(t,a,h){var e=document.createElement(t);for(var k in a||{})e.setAttribute(k,a[k]);if(h!=null)e.textContent=h;return e}
function val(s){
 if(s.kind==='radio'){var r=box.querySelector('input[name=f]:checked');return r?r.value:''}
 if(s.kind==='select'){var v=box.querySelector('select').value;if(v==='غير ذلك'){var o=box.querySelector('#other');return o&&o.value.trim()?o.value.trim():''}return v}
 if(s.kind==='parties'){var r2=box.querySelector('input[name=f]:checked');if(!r2)return '';var n=box.querySelector('#cnt').value.trim();return r2.value+(n?' ('+n+')':'')}
 return box.querySelector('textarea').value.trim()
}
function render(){
 var s=steps[i];box.innerHTML='';bar.style.width=Math.round((i+1)/steps.length*100)+'%';prog.setAttribute('aria-valuenow',i+1);
 var sn=el('p',{class:'stepno'},(i+1)+' من '+steps.length);box.appendChild(sn);var fs=el('fieldset',{});var lg=el('legend',{},s.q);lg.id='lg';fs.appendChild(lg);
 if(s.hint)fs.appendChild(el('p',{class:'hint'},s.hint));
 var cur=A[s.k]||'';
 if(s.kind==='radio'||s.kind==='parties'){
  var opts=s.kind==='parties'?['أفراد','شركة','جهة حكومية']:s.opts;
  opts.forEach(function(o,n){var id='o'+n;var l=el('label',{class:'opt',for:id});var r=el('input',{type:'radio',name:'f',id:id,value:o});if(cur.indexOf(o)===0)r.checked=true;l.appendChild(r);l.appendChild(el('span',{},o));fs.appendChild(l)});
  if(s.kind==='parties'){var l2=el('label',{for:'cnt',class:'lbl'},'عدد الأطراف (اختياري)');var c=el('input',{type:'number',id:'cnt',min:'1',max:'50',inputmode:'numeric'});var m=cur.match(/\((\d+)\)/);if(m)c.value=m[1];fs.appendChild(l2);fs.appendChild(c)}
 }else if(s.kind==='select'){
  var sel=el('select',{'aria-labelledby':'lg'});sel.appendChild(el('option',{value:''},'اختر'));
  var known=s.opts.indexOf(cur)>-1;s.opts.forEach(function(o){var op=el('option',{value:o},o);if(o===cur||(!known&&cur&&o==='غير ذلك'))op.selected=true;sel.appendChild(op)});
  fs.appendChild(sel);
  if(s.other){var ol=el('label',{for:'other',class:'lbl'},'اكتب اسم الدولة');var ot=el('input',{type:'text',id:'other',maxlength:'40'});ol.id='ol';ot.value=(!known&&cur)?cur:'';fs.appendChild(ol);fs.appendChild(ot);var tog=function(){var v=sel.value==='غير ذلك';ol.style.display=ot.style.display=v?'block':'none'};sel.addEventListener('change',tog);tog()}
 }else{
  var t=el('textarea',{rows:'5',maxlength:'600','aria-labelledby':'lg'});t.value=cur;fs.appendChild(t);
 }
 box.appendChild(fs);
 var nav=el('div',{class:'bnav'});
 if(i>0){var b=el('button',{type:'button',class:'btn2'},'السابق');b.onclick=function(){A[s.k]=val(s);i--;render()};nav.appendChild(b)}
 var nx=el('button',{type:'button',class:'btn1'},i===steps.length-1?'عرض الملخص':'التالي');
 nx.onclick=function(){var v=val(s);if(!v&&s.kind!=='text'){live.textContent='اختر إجابة للمتابعة.';return}live.textContent='';A[s.k]=v;if(i===steps.length-1)done();else{i++;render()}};
 nav.appendChild(nx);box.appendChild(nav);
 live.textContent='السؤال '+(i+1)+' من '+steps.length;
 if(i>0){var fc=box.querySelector('select,input[type=radio]');if(fc)fc.focus()}
}
function summary(){
 return 'طلب عقد - محامي عقود\n'+
 'نوع العقد: '+(A.type||'-')+'\n'+'دوري: '+(A.role||'-')+'\n'+'الدولة: '+(A.country||'-')+'\n'+
 'الأطراف: '+(A.parties||'-')+'\n'+'أهم الاتفاق: '+(A.deal||'-')+'\n'+'الموعد المطلوب: '+(A.when||'-');
}
function done(){
 bar.style.width='100%';prog.setAttribute('aria-valuenow',6);var txt=summary();box.innerHTML='';
 var h=el('h2',{},'ملخص طلبك');box.appendChild(h);
 var pre=el('pre',{class:'sum'},txt);box.appendChild(pre);
 var a=el('a',{class:'btn1 lnk',href:WA+encodeURIComponent(txt),target:'_blank',rel:'noopener'},'أرسل على واتساب');box.appendChild(a);
 box.appendChild(el('p',{class:'hint'},'سنرد عليك على واتساب.'));
 var row=el('div',{class:'bnav'});
 var cp=el('button',{type:'button',class:'btn2'},'نسخ الملخص');cp.onclick=function(){
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){live.textContent='تم النسخ'},function(){sel()})}else sel();
  function sel(){var r=document.createRange();r.selectNodeContents(pre);var s=getSelection();s.removeAllRanges();s.addRange(r);live.textContent='حدد النص ثم انسخه'}};
 var dl=el('button',{type:'button',class:'btn2'},'حفظ كملف نصي');dl.onclick=function(){var b=new Blob(['\ufeff'+txt],{type:'text/plain;charset=utf-8'});var u=URL.createObjectURL(b);var x=el('a',{href:u,download:'ملخص-الطلب.txt'});document.body.appendChild(x);x.click();x.remove();setTimeout(function(){URL.revokeObjectURL(u)},500)};
 var rs=el('button',{type:'button',class:'btn2'},'ابدأ من جديد');rs.onclick=function(){A={};i=0;render()};
 row.appendChild(cp);row.appendChild(dl);row.appendChild(rs);box.appendChild(row);a.focus();
}
render();
})();
