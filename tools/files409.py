#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ملفات التحميل للصفحات اللي عندها حاوية عقد وبلا /files/ — Word للكل، PDF للعقود بس.

التشغيل من جذر الريبو:
    python3 tools/files409.py run            # الكل: بناء + PDF للعقود + الأزرار + تقرير
    python3 tools/files409.py build          # docx فقط
    python3 tools/files409.py pdf            # PDF للعقود فقط
    python3 tools/files409.py links          # أزرار التحميل + الهاشات
    python3 tools/files409.py report         # الأرقام
    python3 tools/files409.py targets        # يطبع قايمة المسارات

قواعد متعمدة:
  * الملف بيتولّد من نص الصفحة نفسه (#contract-fulltext) — مفيش نص خارجها.
  * العنوان بيتكتب أول بلوك في الـdocx (الحاجز بيشيله من المقارنة).
  * الصفحة اللي ملفها أقل من 100 كلمة بتتخطى (بتتطبع في التقرير) — مش نموذج حقيقي.
  * PDF للعقود بس: الحاوية فيها 40 بند مرقّم أو أكتر. أي صفحة يفشل تحويل PDF بتاعتِها
    بتتنشر بالـWord بس — مفيش صفحة بتفشل عشان الـPDF.
  * الهاش في اللينك = sha256 للملف (أول 8 حروف)، وبيتحدّث بعد كل تحويل.
  * تحويل PDF بيتم في دفعات ٤٠ ملف: soffice بيقف بصمت عند ~٢٥٠ ملف في الأمر الواحد
    (رجّع ٢٤٧ من ٤٠٩ مرة واحدة، والـ١٦٢ الباقيين اتحوّلوا عادي لما اتقسّموا).
    أي أداة بتستدعي soffice على قايمة كبيرة لازم تقسم — مش فونت ولا جدول.
"""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
os.environ['SITE_ROOT'] = ROOT
MIN_WORDS = 100
CLAUSE_MIN = 40

_spec = importlib.util.spec_from_file_location(
    'gen_from_page', os.path.join(ROOT, 'tools', 'gen_files_from_page.py'))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

DL_BOTH = ('<div class="egy-dl" style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;'
           'max-width:56rem;margin:16px auto;padding:0 16px">'
           '<a href="/files/%s.docx?v=%s" download style="display:inline-flex;align-items:center;'
           'padding:8px 14px;border:1px solid #2b579a;border-radius:8px;text-decoration:none;'
           'color:#1d3f73;font-weight:700;background:#fff">تحميل ملف Word</a>'
           '<a href="/files/%s.pdf?v=%s" download style="display:inline-flex;align-items:center;'
           'padding:8px 14px;border:1px solid #d32f2f;border-radius:8px;text-decoration:none;'
           'color:#a31515;font-weight:700;background:#fff">تحميل PDF</a></div>')
DL_WORD = ('<div class="egy-dl" style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;'
           'max-width:56rem;margin:16px auto;padding:0 16px">'
           '<a href="/files/%s.docx?v=%s" download style="display:inline-flex;align-items:center;'
           'padding:8px 14px;border:1px solid #2b579a;border-radius:8px;text-decoration:none;'
           'color:#1d3f73;font-weight:700;background:#fff">تحميل ملف Word</a></div>')


def targets():
    out = []
    for f in sorted(os.listdir('.')):
        if not f.endswith('.html'):
            continue
        try:
            h = open(f, encoding='utf-8', errors='ignore').read()
        except Exception:
            continue
        if 'id="contract-fulltext"' not in h or '/files/' in h:
            continue
        out.append(f[:-5])
    return out


def wordcount(path):
    import docx
    d = docx.Document(path)
    w = sum(len(p.text.split()) for p in d.paragraphs)
    for t in d.tables:
        for r in t.rows:
            for c in r.cells:
                w += len(c.text.split())
    return w


def clause_count(path):
    import docx
    d = docx.Document(path)
    return sum(1 for p in d.paragraphs
               if re.match(r'^\s*[٠-٩0-9]{1,3}\s*[-.)ـ]', p.text))


def build(slugs):
    done = {}
    for s in slugs:
        out = os.path.join('files', s + '.docx')
        try:
            G.build(s, out)
            done[s] = wordcount(out)
        except Exception as e:
            print('ERR-BUILD\t%s\t%s' % (s, repr(e)[:90]))
    return done


def to_pdf(slugs):
    files = [os.path.join('files', s + '.docx') for s in slugs
             if not os.path.exists(os.path.join('files', s + '.pdf'))]
    for i in range(0, len(files), 40):          # soffice بيقف عند ~٢٥٠ ملف في الأمر الواحد
        subprocess.run(['soffice', '--headless',
                        '-env:UserInstallation=file:///tmp/loprofile-files409',
                        '--convert-to', 'pdf', '--outdir', 'files'] + files[i:i + 40],
                       capture_output=True, text=True, timeout=900)


def links(slugs):
    add = chg = 0
    for s in slugs:
        p = s + '.html'
        try:
            t = open(p, encoding='utf-8').read()
        except Exception:
            continue
        o = t
        for ext in ('docx', 'pdf'):
            f = 'files/%s.%s' % (s, ext)
            if not os.path.exists(f):
                continue
            h = hashlib.sha256(open(f, 'rb').read()).hexdigest()[:8]
            t = re.sub(r'/files/%s\.%s\?v=[0-9a-f]+' % (re.escape(s), ext),
                       '/files/%s.%s?v=%s' % (s, ext, h), t)
        if 'egy-dl' not in t:
            hd = hashlib.sha256(open('files/%s.docx' % s, 'rb').read()).hexdigest()[:8]
            pf = 'files/%s.pdf' % s
            if os.path.exists(pf):
                hp = hashlib.sha256(open(pf, 'rb').read()).hexdigest()[:8]
                block = DL_BOTH % (s, hd, s, hp)
            else:
                block = DL_WORD % (s, hd)
            t = t.replace('</main>', block + '</main>', 1)
            add += 1
        if t != o:
            open(p, 'w', encoding='utf-8').write(t)
            chg += 1
    print('links: أزرار مضافة %d | صفحات اتغيرت %d' % (add, chg))


def run(slugs):
    words = build(slugs)
    ok = [s for s in slugs if words.get(s, 0) >= MIN_WORDS]
    short = [(s, words.get(s, 0)) for s in slugs if words.get(s, 0) < MIN_WORDS]
    print('built %d | >=%d كلمة %d | أقل %d' % (len(words), MIN_WORDS, len(ok), len(short)))
    contracts = [s for s in ok if clause_count('files/%s.docx' % s) >= CLAUSE_MIN]
    print('عقود (بنود مرقّمة >= %d): %d | نماذج/خطابات: %d'
          % (CLAUSE_MIN, len(contracts), len(ok) - len(contracts)))
    to_pdf(contracts)
    have_pdf = [s for s in contracts if os.path.exists('files/%s.pdf' % s)]
    print('PDF اتحوّل %d من %d' % (len(have_pdf), len(contracts)))
    links(ok)
    report(slugs, words)


def report(slugs=None, words=None):
    slugs = slugs or targets()
    short = []
    withdl = 0
    for s in slugs:
        h = open(s + '.html', encoding='utf-8').read() if os.path.exists(s + '.html') else ''
        if '/files/' in h:
            withdl += 1
        w = words.get(s) if words else None
        if w is not None and w < MIN_WORDS:
            short.append((s, w))
    print('إجمالي الصفحات المستهدفة %d | بقى عندها /files/ %d' % (len(slugs), withdl))
    for s, w in sorted(short, key=lambda x: x[1]):
        print('SHORT\t%s\t%d' % (s, w))


if __name__ == '__main__':
    phase = sys.argv[1] if len(sys.argv) > 1 else 'run'
    sl = targets()
    if phase == 'targets':
        print('\n'.join(sl))
        print('TOTAL %d' % len(sl), file=sys.stderr)
    elif phase == 'build':
        print(build(sl))
    elif phase == 'pdf':
        to_pdf(sl)
    elif phase == 'links':
        links(sl)
    elif phase == 'report':
        report(sl)
    else:
        run(sl)
