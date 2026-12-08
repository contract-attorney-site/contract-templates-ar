#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة فهرس قسم «صيغ ونماذج قانونية مصرية»: الصيغ المنشورة فقط (روابط) + عدّ المخطط لكل تصنيف/تقسيم فرعي. تتحمّل ٢٧٧+ صفحة."""
import openpyxl, json, glob, html, re, subprocess, sys, os, collections
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SL=os.environ.get("SECTION_SLUG","egyptian-legal-forms"); NAME=os.environ.get("SECTION_NAME","صيغ ونماذج قانونية مصرية"); JP=os.environ.get("SECTION_JSON","/tmp/forms_"); DIRECT=os.environ.get("SECTION_DIRECT")=="1"
MAP=sys.argv[1]; XL=sys.argv[2]
m=[] if DIRECT else [r for r in openpyxl.load_workbook(MAP).active.iter_rows(values_only=True)][1:]
plan=collections.OrderedDict()
for c in (os.environ.get('SECTION_CATS','').split('|') if DIRECT else []): plan[c]=collections.Counter()
for r in m: plan.setdefault(r[1],collections.Counter())[r[2] or 'عام']+=1
H=None; pub=[]
for f in sorted(glob.glob(JP+'batch*.json')): pub+=json.load(open(f,encoding='utf-8'))
CATMAP={'أعمال التوثيق والشهر العقاري':'أعمال التوثيق والشهر العقاري','التأجير التمويلي والتفريغ الائتماني':'التأجير التمويلي والتفريغ الائتماني','قرض':'القروض','شركات':'عقود الشركات','وصية':'الوصايا','هبة':'الهبة والتصرفات التبرعية','مقاولة':'عقود المقاولة والأعمال','صلح':'الصلح','ضمان/كفالة':'الضمان والكفالة','بيع':'عقود البيع','إقرار':'الإقرارات','رهن':'الرهون والتأمينات','إيجار':'عقود الإيجار','توكيل':'التوكيلات والوكالات'}
HRMAP={'الرعاية الطبية والتأمينات':'الرواتب والأجور والمزايا','التأمين الطبي':'الرواتب والأجور والمزايا','إصابات العمل':'الرواتب والأجور والمزايا','نماذج التأمينات والاشتراكات':'الرواتب والأجور والمزايا','السكن والبدلات':'الرواتب والأجور والمزايا','السيارات والتأمين':'الرواتب والأجور والمزايا','النقل وإعادة التوزيع':'شئون العاملين وملفات الموظفين','الإجازات':'الإجازات والحضور والدوام','النماذج الإدارية العامة':'نماذج إدارية عامة','تذاكر السفر':'التدريب والانتداب','إنهاء الخدمة والتسويات':'إنهاء الخدمة والاستقالة'}
if DIRECT:
    for d in pub:
        if d['cat'] in HRMAP: d['sub']=d['cat']; d['cat']=HRMAP[d['cat']]
if DIRECT:
    for _c in [c for c in plan if not any(d['cat']==c for d in pub)]: del plan[_c]
NEWCATS={'التأجير التمويلي والتفريغ الائتماني','أعمال التوثيق والشهر العقاري'}
CATIDS={'أعمال التوثيق والشهر العقاري':'notary'}
byc=collections.OrderedDict((c,collections.OrderedDict()) for c in plan)
for d in pub:
    if DIRECT:
        plan.setdefault(d['cat'],collections.Counter())[d['sub'] or 'عام']+=1; byc.setdefault(d['cat'],collections.OrderedDict())
    _c=d['cat'] if DIRECT else CATMAP.get(d['cat'],'متفرقات')
    if not DIRECT and _c not in plan: plan[_c]=collections.Counter(); byc[_c]=collections.OrderedDict()
    if not DIRECT and _c in NEWCATS: plan[_c][d['sub'] or 'عام']+=1
    byc[_c].setdefault(d['sub'] or 'عام',[]).append(d)
out=['<div id="egy-idx"><p>'+('فهرس '+NAME+'، مرتبة بالتصنيف. لكل نموذج صفحة بنصه الكامل القابل للتعبئة.' if DIRECT else 'فهرس الصيغ والنماذج القانونية المصرية، مرتبة بالتصنيف والتقسيم الفرعي. لكل صيغة صفحة بنصها الكامل القابل للتعبئة.')+'</p>',
 '<p><input id="egy-q" type="search" placeholder="ابحث" aria-label="ابحث" style="width:100%;max-width:420px;padding:10px;border:1px solid #b8a577;border-radius:8px"></p><div id="egy-chips" style="display:flex;flex-wrap:wrap;gap:8px;margin:12px 0"><button type="button" class="egy-chip on" data-c="">الكل</button>']
for c in plan: out.append('<button type="button" class="egy-chip" data-c="%s">%s (%d)</button>'%(html.escape(c),html.escape(c),sum(plan[c].values())))
out.append('</div>')
for c in plan:
    n=sum(plan[c].values()); k=sum(len(v) for v in byc[c].values())
    out.append('<section class="egy-cat"%s data-c="%s"><h2>%s</h2><p>%d صيغة مخططة في هذا التصنيف، منشور منها %d.</p>'%((' id="%s"'%CATIDS[c]) if c in CATIDS else '',html.escape(c),html.escape(c),n,k))
    for sub,cnt in plan[c].items():
        items=byc[c].get(sub,[])
        out.append('<h3>%s <small>(%d)</small></h3>'%(html.escape(sub),cnt))
        if items: out.append('<ul>'+''.join('<li class="egy-it" data-t="%s"><a href="%s.html">%s</a></li>'%(html.escape(d['title']),d['slug'],html.escape(d['title'])) for d in items)+'</ul>')
    for sub,items in byc[c].items():
        if sub not in plan[c]: out.append('<h3>%s</h3><ul>'%html.escape(sub)+''.join('<li class="egy-it" data-t="%s"><a href="%s.html">%s</a></li>'%(html.escape(d['title']),d['slug'],html.escape(d['title'])) for d in items)+'</ul>')
    out.append('</section>')
out.append('<p><button type="button" id="egy-more" style="display:none">عرض المزيد</button></p></div>')
out.append('<style>.egy-chip{padding:8px 12px;border:1px solid #b8a577;border-radius:20px;background:#fff;color:#12263A;cursor:pointer}.egy-chip.on{background:#12263A;color:#fff}#egy-idx,#egy-idx *{color:#12263A}#egy-idx .egy-chip.on,#egy-idx .egy-chip.on *{color:#fff!important}body #egy-idx .egy-cat h2,body #egy-idx .egy-cat h3,body #egy-idx .egy-cat h3 small{color:#12263A!important;-webkit-text-fill-color:#12263A!important;background:none!important;text-shadow:none!important}body #egy-idx a{color:#0b4f8a!important;-webkit-text-fill-color:#0b4f8a!important}.egy-cat h3 small{font-weight:400;color:#5c6b7a}</style>')
out.append('<script>(function(){var P=40,lim=P,cur="",q="";var its=[].slice.call(document.querySelectorAll(".egy-it")),secs=[].slice.call(document.querySelectorAll(".egy-cat")),mb=document.getElementById("egy-more");function ap(){var shown=0,tot=0;secs.forEach(function(s){var ok=!cur||s.getAttribute("data-c")===cur;s.style.display=ok?"":"none";if(!ok)return;[].slice.call(s.querySelectorAll(".egy-it")).forEach(function(i){var m=!q||i.getAttribute("data-t").indexOf(q)>-1;tot+=m?1:0;var v=m&&shown<lim;if(m&&v)shown++;i.style.display=v?"":"none"})});mb.style.display=tot>shown?"":"none"}[].slice.call(document.querySelectorAll(".egy-chip")).forEach(function(b){b.addEventListener("click",function(){cur=b.getAttribute("data-c");[].slice.call(document.querySelectorAll(".egy-chip")).forEach(function(x){x.classList.remove("on")});b.classList.add("on");lim=P;ap()})});document.getElementById("egy-q").addEventListener("input",function(e){q=e.target.value.trim();lim=P;ap()});mb.addEventListener("click",function(){lim+=P;ap()});ap()})();</script>')
open('/tmp/egy_index.body.html','w',encoding='utf-8').write('<h2>%s</h2>'%NAME+''.join(out))
MAN=os.path.join(ROOT,'tools','contracts_manifest.json'); keep=open(MAN,encoding='utf-8').read()
r=subprocess.run([sys.executable,os.path.join(ROOT,'tools','publish_contract.py'),'--slug',SL,'--body','/tmp/egy_index.body.html','--title',NAME,'--category',NAME,'--no-push'],capture_output=True,text=True)
open(MAN,'w',encoding='utf-8').write(keep); print(r.stdout[-300:],r.stderr[-300:])
