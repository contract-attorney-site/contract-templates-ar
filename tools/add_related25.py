#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضيف ٢ روابط داخلية ذات صلة لكل نموذج من الـ25 (بوابة ١٤-١٧)."""
import os, re

os.chdir('/tmp/live4')
GROUPS = [
 ['annual-leave-request', 'sick-leave-request', 'unpaid-leave-request', 'occasion-leave-request',
  'hajj-leave-request', 'exam-leave-request', 'remote-work-request'],
 ['written-warning', 'final-warning-letter', 'disciplinary-penalty-decision', 'investigation-summon',
  'employee-investigation-minutes'],
 ['experience-certificate', 'salary-certificate', 'end-of-service-settlement', 'resignation-request'],
 ['job-offer-letter', 'hiring-approval', 'vacancy-announcement', 'candidates-shortlist',
  'interview-evaluation', 'reference-check-form', 'probation-evaluation', 'performance-appraisal',
  'attendance-sheet'],
]


def title_of(slug):
    h = re.search(r'<h1[^>]*>(.*?)</h1>', open(slug + '.html', encoding='utf-8').read(), re.S)
    return re.sub('<[^>]+>', '', h.group(1)).strip() if h else slug


for grp in GROUPS:
    for slug in grp:
        p = slug + '.html'
        if not os.path.exists(p):
            print(slug, 'مفقود')
            continue
        s = open(p, encoding='utf-8').read()
        if 'class="related"' in s:
            print('%-32s عنده related' % slug)
            continue
        rel = [x for x in grp if x != slug and os.path.exists(x + '.html')][:2]
        items = ''.join('<li><a href="/%s.html">%s</a></li>' % (r, title_of(r)) for r in rel)
        blk = '<section class="related"><h2>نماذج ذات صلة</h2><ul class="clauses">%s</ul></section>\n' % items
        i = s.find('<div id="contract-fulltext"')
        s = s[:i] + blk + s[i:]
        open(p, 'w', encoding='utf-8').write(s)
        print('%-32s +%d روابط' % (slug, len(rel)))
