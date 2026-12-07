#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""إعادة توليد صور المشاركة (og) من المولّد الواحد — بلا أي سعر."""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_og import build

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def page_title(src):
    m = re.search(r'<meta\s+property="og:title"\s+content="([^"]*)"', src)
    if not m:
        m = re.search(r'<title>(.*?)</title>', src, re.S)
    t = (m.group(1) if m else '').strip()
    t = re.sub(r'\s*[|—]\s*(عقود عربية|محامي عقود).*$', '', t)
    return t.strip()

def main(slugs):
    done, skipped, failed = [], [], []
    files = [s + '.html' for s in slugs] if slugs else [f for f in os.listdir(ROOT) if f.endswith('.html')]
    for f in files:
        src = open(os.path.join(ROOT, f), encoding='utf-8', errors='ignore').read()
        m = re.search(r'<meta\s+property="og:image"\s+content="https://arabiccontracts\.com/([^"]+)"', src)
        if not m:
            skipped.append((f, 'مفيش og:image')); continue
        rel = m.group(1)
        if not rel.lower().endswith(('.jpg', '.jpeg', '.png')):
            skipped.append((f, 'صورة مش محلية')); continue
        out = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        try:
            build(out, page_title(src) or f.replace('.html', ''))
            done.append((f, rel))
        except Exception as e:
            failed.append((f, str(e)[:100]))
    print(json.dumps({'generated': len(done), 'skipped': len(skipped), 'skipped_sample': skipped[:10], 'failed': failed[:10]}, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main(sys.argv[1:])
