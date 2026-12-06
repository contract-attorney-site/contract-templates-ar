#!/usr/bin/env python3
"""يبني من src/<slug>.json :
   - ملف Word في files/<slug>.docx
   - بلوك نص العقد الكامل داخل <slug>.html
"""
import json, os, re, sys, html as H
sys.path.insert(0, os.path.dirname(__file__))
from make_docx import build as build_docx

ROOT = os.getcwd()
SRC = os.path.join(ROOT, 'src')
FILES = os.path.join(ROOT, 'files')
NOTE = 'النسخ ممنوع. لتحميل النموذج استخدم زرار التحميل.'

CSS = ('<style id="contract-fulltext-css">'
 '#contract-fulltext{background:#fff;border:1px solid #e2ddd3;border-radius:12px;'
 'padding:22px 20px;margin:26px auto;max-width:75ch;text-align:right;'
 '-webkit-user-select:none;-moz-user-select:none;user-select:none;line-height:2}'
 '#contract-fulltext h2{font-size:22px;margin:0 0 6px;font-weight:800}'
 '#contract-fulltext .art{margin:20px 0 0}'
 '#contract-fulltext .art h3{font-size:16px;margin:0 0 6px;font-weight:800;color:#12203a}'
 '#contract-fulltext .art p{margin:0 0 8px;font-size:16px;color:#1c1c1c}'
 '#contract-fulltext .copy-note{margin-top:18px;padding-top:12px;border-top:1px solid #eee;'
 'font-size:13px;color:#8a6d3b;font-weight:700}'
 '</style>')

GUARD = ('<script>(function(){var b=document.getElementById("contract-fulltext");if(!b)return;'
 '["copy","cut","contextmenu","dragstart","selectstart"].forEach(function(t){'
 'b.addEventListener(t,function(e){e.preventDefault();return false})});'
 'document.addEventListener("keydown",function(e){var k=(e.key||"").toLowerCase();'
 'if((e.ctrlKey||e.metaKey)&&(k==="c"||k==="x"||k==="u"||k==="s"||k==="a")){'
 'var t=e.target;if(b.contains(t)||t===document.body){e.preventDefault()}}})})();</script>')

def block(d):
    out = ['<div id="contract-fulltext" dir="rtl">', '<h2>نص العقد الكامل</h2>']
    for p in d.get('preamble', []):
        out.append('<p>%s</p>' % H.escape(p))
    for i, art in enumerate(d.get('articles', []), 1):
        out.append('<div class="art"><h3>المادة %s – %s</h3>' % (H.escape(art['title']), ''))
        out[-1] = '<div class="art"><h3>المادة %s – %s</h3>' % (ARABIC_NUM(i), H.escape(art['title']))
        for cl in art['clauses']:
            out.append('<p>%s</p>' % H.escape(cl))
        out.append('</div>')
    if d.get('disclaimer'):
        out.append('<p style="font-size:13px;color:#555;margin-top:16px">%s</p>' % H.escape(d['disclaimer']))
    out.append('<p class="copy-note">%s</p>' % NOTE)
    out.append('</div>')
    return '\n'.join(out)

AR_ORD = ['الأولى','الثانية','الثالثة','الرابعة','الخامسة','السادسة','السابعة','الثامنة','التاسعة','العاشرة',
          'الحادية عشرة','الثانية عشرة','الثالثة عشرة','الرابعة عشرة','الخامسة عشرة','السادسة عشرة',
          'السابعة عشرة','الثامنة عشرة','التاسعة عشرة','العشرون','الحادية والعشرون','الثانية والعشرون']
def ARABIC_NUM(i):
    return AR_ORD[i-1] if i <= len(AR_ORD) else str(i)

def inject(page_path, blk):
    s = open(page_path, encoding='utf-8').read()
    s = re.sub(r'<style id="contract-fulltext-css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<div id="contract-fulltext".*?</div>\s*(?=<)', '', s, flags=re.S)
    s = re.sub(r'<script>\(function\(\)\{var b=document\.getElementById\("contract-fulltext"\).*?</script>', '', s, flags=re.S)
    anchor = re.search(r'<section[^>]*>(?:(?!</section>).)*?الأنظمة التي تحكم العقد', s, flags=re.S)
    ins = CSS + blk + GUARD
    if anchor:
        s = s[:anchor.start()] + ins + s[anchor.start():]
    elif '</main>' in s:
        s = s.replace('</main>', ins + '</main>', 1)
    else:
        s = s.replace('</body>', ins + '</body>', 1)
    open(page_path, 'w', encoding='utf-8').write(s)

def main():
    os.makedirs(FILES, exist_ok=True)
    for f in sorted(os.listdir(SRC)):
        if not f.endswith('.json') or f.startswith('_'):
            continue
        slug = f[:-5]
        d = json.load(open(os.path.join(SRC, f), encoding='utf-8'))
        docx_path = os.path.join(FILES, slug + '.docx')
        build_docx(os.path.join(SRC, f), docx_path)
        page = os.path.join(ROOT, slug + '.html')
        if os.path.exists(page):
            inject(page, block(d))
            print('page', slug)
        else:
            print('no page for', slug)

if __name__ == '__main__':
    main()

