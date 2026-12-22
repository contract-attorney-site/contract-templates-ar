#!/usr/bin/env python3
"""توليد sitemap.xml من ملفات الريبو نفسها.

    python3 tools/sitemap.py            # يكتب sitemap.xml
    python3 tools/sitemap.py --check    # يفشل لو الملف المتولّد مختلف عن اللى فى الريبو

القاعدة: كل صفحة HTML قابلة للفهرسة بتدخل، ومفيش صفحة بتتدخل بالإيد.
الاستثناءات (وكلها بسبب مكتوب):
  • ستَب ٣٠١ — مسجّلة فى .github/internal/guard/redirects.json (مش صفحات).
  • صفحات `noindex` — مش المفروض تتفهرس.
  • 404.html.
  • ملفات تحقق الملكية (مفيش فيها `<html>`).
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://store.arabiccontracts.com'
OUT = os.path.join(ROOT, 'sitemap.xml')


def stubs():
    import json
    p = os.path.join(ROOT, '.github/internal/guard/redirects.json')
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        return set()
    out = set()
    for key in ('file_redirects', 'path_redirects', 'host_redirects'):
        out |= {k.lstrip('/') for k in d.get(key, {})}
    return out


def last_commit_dates():
    """أحدث تاريخ كوميت لكل ملف — من مرور واحد على git log."""
    out = subprocess.run(['git', '-C', ROOT, 'log', '--format=C%ad', '--date=short', '--name-only'],
                         capture_output=True, text=True).stdout
    dates = {}
    cur = None
    for line in out.splitlines():
        if line.startswith('C') and len(line) == 11:
            cur = line[1:]
        elif line.strip() and cur and line.strip() not in dates:
            dates[line.strip()] = cur
    return dates


def url_for(rel):
    if rel == 'index.html':
        return BASE + '/'
    if rel.endswith('/index.html'):
        return BASE + '/' + rel[:-len('index.html')]
    return BASE + '/' + rel


def collect():
    skip = stubs() | {'404.html'}
    dates = last_commit_dates()
    pages = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if not d.startswith('.') and d not in ('node_modules', 'tools', 'files')]
        for fn in filenames:
            if not fn.endswith('.html'):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, '/')
            if rel in skip:
                continue
            try:
                s = open(os.path.join(ROOT, rel), encoding='utf-8', errors='replace').read()
            except Exception:
                continue
            if '<html' not in s.lower():
                continue
            if re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', s, re.I):
                continue
            m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)["\']', s, re.I)
            if m:
                own = url_for(rel).rstrip('/')
                can = m.group(1).strip().rstrip('/')
                if can and can != own:
                    continue
            pages.append((url_for(rel), dates.get(rel, '')))
    pages.sort()
    return pages


def render(pages):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in pages:
        if d:
            lines.append('  <url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, d))
        else:
            lines.append('  <url><loc>%s</loc></url>' % u)
    lines.append('</urlset>')
    return '\n'.join(lines) + '\n'


def main():
    pages = collect()
    xml = render(pages)
    if '--check' in sys.argv:
        old = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
        # المقارنة على اللينكات بس: <lastmod> مشتق من تاريخ الكوميت، فلو اتولّد قبل
        # الكوميت بيبقى متأخر يوم، وفى كلون shallow مفيش تاريخ أصلاً — والاتنين
        # بيعملوا FAIL كاذب على كلون نضيف. المهم إن كل صفحة ليها لينك، ولا لينك زيادة.
        import re as _re
        def locs(x):
            return sorted(_re.findall(r'<loc>([^<]+)</loc>', x))
        lo, ln = locs(old), locs(xml)
        if lo != ln:
            miss = [u for u in ln if u not in set(lo)]
            extra = [u for u in lo if u not in set(ln)]
            print('sitemap.xml مش متزامن مع الريبو — شغّل: python3 tools/sitemap.py')
            print('  ناقص %d: %s' % (len(miss), miss[:5]))
            print('  زايد %d: %s' % (len(extra), extra[:5]))
            return 1
        print('sitemap.xml متزامن (%d صفحة، اللينكات مطابقة)' % len(pages))
        return 0
    open(OUT, 'w', encoding='utf-8').write(xml)
    print('sitemap.xml: %d صفحة' % len(pages))
    return 0


if __name__ == '__main__':
    sys.exit(main())
