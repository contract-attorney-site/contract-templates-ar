#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد كامل قابل للتشغيل في الخلفية — بيتجاوز حد الـ١٢٠ ثانية للأمر الواحد.

الاستخدام:
  python3 tools/gen_all.py                 # يبني كل الصفحات في build/
  python3 tools/gen_all.py --out /tmp/x    # يبني في مجلد تاني (للتجربة)
  python3 tools/gen_all.py --only a,b,c    # ٣ صفحات بس

بيكتب سجل تقدّم في /tmp/gen.log وسطر أخير GEN-DONE مع الأعداد.
"""
import argparse, glob, os, sys, time, traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import app  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--out', default=None)
ap.add_argument('--only', default=None)
a = ap.parse_args()

if a.out:
    app.BUILD = os.path.abspath(a.out)

slugs = sorted(os.path.basename(f)[:-5] for f in glob.glob('*.html')
               if os.path.basename(f) not in ('index.html', 'catalog.html'))
if a.only:
    want = [s.strip() for s in a.only.split(',') if s.strip()]
    slugs = [s for s in slugs if s in want]

log = open('/tmp/gen.log', 'a', encoding='utf-8', buffering=1)
t0 = time.time()
ok, fail = 0, []
log.write(f'--- بدء {time.strftime("%H:%M:%S")} | صفحات: {len(slugs)} | مجلد: {app.BUILD}\n')
for i, s in enumerate(slugs, 1):
    try:
        app.gen(only=[s], quiet=True)
        ok += 1
    except Exception as e:
        fail.append((s, str(e)[:120]))
        log.write(f'فشل {s}: {str(e)[:120]}\n')
    if i % 25 == 0:
        log.write(f'  {i}/{len(slugs)} — {round(time.time()-t0)}ث\n')

built = len(glob.glob(os.path.join(app.BUILD, '*.html')))
log.write(f'GEN-DONE ok={ok} fail={len(fail)} html_in_build={built} ثانية={round(time.time()-t0)}\n')
log.write('FAILS ' + repr(fail) + '\n')
print(f'GEN-DONE ok={ok} fail={len(fail)} html_in_build={built} ثانية={round(time.time()-t0)}')
