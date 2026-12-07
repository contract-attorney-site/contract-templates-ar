#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضمن وجود زر تحميل Word ظاهر على كل صفحة عقد منشورة، مربوط بملف موجود بمسار مطلق."""
import os, re, sys

BTN = ('<div class="dlwrap" style="margin:22px 0;text-align:center">'
       '<a class="cta2" style="display:inline-block;padding:12px 22px;border-radius:8px;'
       'background:#D8B95C;color:#12203A;font-weight:700;text-decoration:none" '
       'href="/files/%s.docx" download="%s.docx">تحميل ملف Word</a></div>')
PAGES = {
    'social-media-management.html': ('social-media-management', 'عقد إدارة حسابات التواصل الاجتماعي'),
    'full-time.html': ('full-time', 'عقد عمل بدوام كامل'),
    'free-work.html': ('free-work', 'عقد عمل حر'),
}
log = []
for page, (slug, title) in PAGES.items():
    if not os.path.exists(page):
        log.append('%s: missing' % page)
        continue
    s = open(page, encoding='utf-8').read()
    if 'class="dlwrap"' in s:
        log.append('%s: has button' % page)
        continue
    btn = BTN % (slug, title)
    m = re.search(r'<p class="copy-note">.*?</p>', s, re.S)
    if m:
        s = s[:m.end()] + btn + s[m.end():]
    else:
        m = re.search(r'<div id="contract-fulltext"', s)
        s = s[:m.start()] + btn + s[m.start():] if m else s.replace('</main>', btn + '</main>', 1)
    open(page, 'w', encoding='utf-8').write(s)
    log.append('%s: button added' % page)
print('\n'.join(log))
print('DL OK')
