#!/usr/bin/env python3
"""قاعدة ٤.٣ (خطة حسن): كل صفحة عقد إيجار ترجع للمحور /namadhij/rental/.

    python3 tools/link-lease-pillar.py

بيربط صفحة العقد بالمحور بنص رابط «كل نماذج الإيجار» جوه بلوك
«عقود ذات صلة» الموجود أصلًا، ومش بيلمس أي نص تاني في الصفحة.
"""
import glob
import re

PILLAR = '/namadhij/rental/'
ANCHOR = 'كل نماذج الإيجار'
LINK_STYLE = ('style="color:#826536!important;font-weight:600;text-decoration:none!important;'
              'background:transparent!important;display:inline-flex;align-items:center;min-height:24px"')
START = 'related-contracts:start'
END = 'related-contracts:end'


def h1_text(html):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    return re.sub(r'<[^>]+>', '', m.group(1)) if m else ''


def is_lease_page(html):
    t = h1_text(html)
    return 'عقد إيجار' in t or 'نموذج إيجار' in t


def main():
    changed = []
    for path in sorted(glob.glob('*.html')):
        html = open(path, encoding='utf-8').read()
        if START not in html or END not in html:
            continue
        if not is_lease_page(html) or PILLAR in html:
            continue
        a, b = html.index(START), html.index(END)
        block = html[a:b]
        m = re.search(r'</ul>', block)
        if not m:
            continue
        item = f'<li><a href="{PILLAR}" {LINK_STYLE}>{ANCHOR}</a></li>'
        new_block = block[:m.start()] + item + block[m.start():]
        open(path, 'w', encoding='utf-8').write(html[:a] + new_block + html[b:])
        changed.append(path)
    print(f'linked {len(changed)} lease pages to {PILLAR}')
    for p in changed:
        print('  ' + p)


if __name__ == '__main__':
    main()
