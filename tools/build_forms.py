#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قسم «صيغ ونماذج قانونية مصرية»: نشر دفعة صيغ في قالب الموقع (بدون بوابة العقود، بفحص form: ٥ بنود+)."""
import re, sys, os, json, subprocess, html, openpyxl
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, XLSX, TAG = sys.argv[1], sys.argv[2], sys.argv[3]   # مجلد الصيغ، xlsx، وسم (batch1)
CAT=os.environ.get("SECTION_NAME","صيغ ونماذج قانونية مصرية"); PFX=os.environ.get("SECTION_PREFIX","egy-"); JP=os.environ.get("SECTION_JSON","/tmp/forms_"); RENAME={"commercial-lease":"egy-commercial-lease-form","vacant-land-lease":"egy-vacant-land-lease-form"}
MAN=os.path.join(ROOT,"tools","contracts_manifest.json"); keep=open(MAN,encoding="utf-8").read()
_all=list(openpyxl.load_workbook(XLSX).active.iter_rows(values_only=True)); H=_all[0]; rows=[]
for _r in _all[1:]:
    g=dict(zip(H,_r)); rows.append((g['م'],g['العنوان'],g['التصنيف'],g['التصنيف الفرعي'],g['وصف SEO'],g['الميتا: العنوان'],g['الميتا: الوصف'],g['الكلمات المفتاحية'],g['ملف HTML'],g['عدد الكلمات']))
SKIP=set(json.load(open("/tmp/forms_batch1.json",encoding="utf-8"))[i]["slug"] for i in range(17)) if os.path.exists("/tmp/forms_batch1.json") and TAG!="batch1" else set()
done=[]; rejected=[]; COLL=[]; AG=[]
BAD=re.compile(r"السعود|الإمارات|الكويت|قطر|الأردن|لبنان|عُمان|البحرين|العراق|ليبيا|تونس|الجزائر|المغرب|سوريا|Word|وورد")
for r in rows:
    n,title,cat,sub,seo,mt,md,kw,fn,wc=r[:10]; fn=str(fn); old=fn[:-5]; sl=RENAME.get(old,old)
    PUB=set(d["slug"] for f in __import__("glob").glob(JP+"batch*.json") for d in json.load(open(f,encoding="utf-8")))
    if sl in PUB: continue
    if os.path.exists(os.path.join(ROOT,sl+".html")):
        sl=sl if sl.startswith(PFX) else PFX+sl+"-form"; COLL.append((old,sl))
        if sl in PUB or os.path.exists(os.path.join(ROOT,sl+".html")): continue
    s=open(os.path.join(SRC,fn),encoding="utf-8").read()
    m=re.search(r'<div class="paper">(.*?)</div>\s*<aside class="tips">(.*?)</aside>',s,re.S)
    if not m: rejected.append((sl,"لا يوجد paper/tips")); continue
    paper,tips=m.group(1),m.group(2)
    paper2,k=re.subn(r'<p><strong>(البند [^<]*?)</strong>\s*',lambda x:'<h3>%s</h3><p>'%x.group(1),paper)
    if k<5 and len(re.sub(r"<[^>]+>","",paper2))<900: rejected.append((sl,"بنود %d وقصير جدًا"%k)); continue
    txt=re.sub(r"<[^>]+>"," ",paper2)
    if BAD.search(txt+md): rejected.append((sl,"دولة أخرى/Word")); continue
    if txt.count("....")<3 and "guide" not in sl: rejected.append((sl,"فراغات تعبئة قليلة")); continue
    li=re.findall(r"<li>(.*?)</li>",tips,re.S)
    body=paper2+'<div class="fill-tips"><p><strong>إرشادات التعبئة</strong></p><ul>'+"".join("<li>%s</li>"%x for x in li)+"</ul></div>"
    bp="/tmp/fb_%s.body.html"%sl; open(bp,"w",encoding="utf-8").write(body)
    r2=subprocess.run([sys.executable,os.path.join(ROOT,"tools","publish_contract.py"),"--slug",sl,"--body",bp,"--title",str(title),"--category",CAT,"--no-push"],capture_output=True,text=True)
    open(MAN,"w",encoding="utf-8").write(keep)
    if r2.returncode and "عقد الوكالة" in (r2.stdout+r2.stderr):
        _e=dict(os.environ,EGY_FORM_EXCEPTION=sl); AG.append(sl)
        r2=subprocess.run([sys.executable,os.path.join(ROOT,"tools","publish_contract.py"),"--slug",sl,"--body",bp,"--title",str(title),"--category",CAT,"--no-push"],capture_output=True,text=True,env=_e); open(MAN,"w",encoding="utf-8").write(keep)
    if r2.returncode: rejected.append((sl,"publish: "+(r2.stdout+r2.stderr)[-200:])); continue
    p=os.path.join(ROOT,sl+".html"); h=open(p,encoding="utf-8").read(); d=html.escape(str(md),quote=True)
    h=re.sub(r'(<meta name="description" content=")[^"]*',lambda x:x.group(1)+d,h,count=1)
    h=re.sub(r'(<meta property="og:description" content=")[^"]*',lambda x:x.group(1)+d,h,count=1)
    h=h.replace('"description": "%s — النص كامل على الصفحة، جاهز للنسخ والتعديل، وليس استشارة قانونية."'%title,'"description": "%s"'%str(md).replace('"',"'"))
    h2s=[re.sub(r"<[^>]+>","",x).strip() for x in re.findall(r"<h2[^>]*>(.*?)</h2>",body,re.S)]
    cover="يشمل النموذج: "+"، ".join(h2s)+"."
    h=re.sub(r"(<summary>ما الذي يغطيه النموذج؟</summary><p>)[^<]*",lambda x:x.group(1)+cover,h)
    h=re.sub(r'("name": "ما الذي يغطيه النموذج؟", "acceptedAnswer": \{"@type": "Answer", "text": ")[^"]*',lambda x:x.group(1)+cover,h)
    if 'fill-tips' not in h: rejected.append((sl,"الاستبدال لم يتم")); os.remove(p); continue
    css='<style id="fill-tips-css">.fill-tips{margin:22px 0;padding:14px 18px;border:1px dashed #b8a577;border-radius:10px;background:#fbf7ec;color:#12263A}.fill-tips *{color:#12263A}.fill-tips ul{margin:6px 0 0;padding-inline-start:20px}.dl-slot[hidden]{display:none}</style>'
    h=h.replace("</head>",css+"</head>",1)
    open(p,"w",encoding="utf-8").write(h)
    done.append(dict(slug=sl,title=str(title),sub=str(sub),cat=str(cat),desc=str(md),clauses=k))
json.dump(done,open(JP+"%s.json"%TAG,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("تعارض أسماء",COLL,"استثناء تشابه",AG); print("نُشر",len(done),"مرفوض",len(rejected)); [print(" ✗",x) for x in rejected]
