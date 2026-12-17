#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Corrective pass: honour the GSC protection rules on the 17 Dec cleanup.

Restores every law article page that had GSC impressions (class A >=10, class B 1-9)
plus enough class-C pages to keep this batch at exactly 500 removals; drops chapter
pages whose articles are all restored; removes noindex from any page in class A.
"""
import json, os, re, subprocess, sys

RESTORE = ["civil-code-131-1948/article-100.html", "civil-code-131-1948/article-102.html", "civil-code-131-1948/article-103.html", "civil-code-131-1948/article-104.html", "civil-code-131-1948/article-105.html", "civil-code-131-1948/article-106.html", "civil-code-131-1948/article-108.html", "civil-code-131-1948/article-115.html", "civil-code-131-1948/article-125.html", "civil-code-131-1948/article-127.html", "civil-code-131-1948/article-129.html", "civil-code-131-1948/article-131.html", "civil-code-131-1948/article-134.html", "civil-code-131-1948/article-136.html", "civil-code-131-1948/article-138.html", "civil-code-131-1948/article-142.html", "civil-code-131-1948/article-143.html", "civil-code-131-1948/article-146.html", "civil-code-131-1948/article-147.html", "civil-code-131-1948/article-148.html", "civil-code-131-1948/article-149.html", "civil-code-131-1948/article-150.html", "civil-code-131-1948/article-151.html", "civil-code-131-1948/article-153.html", "civil-code-131-1948/article-154.html", "civil-code-131-1948/article-163.html", "civil-code-131-1948/article-165.html", "civil-code-131-1948/article-167.html", "civil-code-131-1948/article-169.html", "civil-code-131-1948/article-170.html", "civil-code-131-1948/article-173.html", "civil-code-131-1948/article-174.html", "civil-code-131-1948/article-178.html", "civil-code-131-1948/article-181.html", "civil-code-131-1948/article-182.html", "civil-code-131-1948/article-184.html", "civil-code-131-1948/article-185.html", "civil-code-131-1948/article-188.html", "civil-code-131-1948/article-190.html", "civil-code-131-1948/article-204.html", "civil-code-131-1948/article-206.html", "civil-code-131-1948/article-208.html", "civil-code-131-1948/article-211.html", "civil-code-131-1948/article-213.html", "civil-code-131-1948/article-214.html", "civil-code-131-1948/article-215.html", "civil-code-131-1948/article-216.html", "civil-code-131-1948/article-217.html", "civil-code-131-1948/article-218.html", "civil-code-131-1948/article-219.html", "civil-code-131-1948/article-220.html", "civil-code-131-1948/article-221.html", "civil-code-131-1948/article-222.html", "civil-code-131-1948/article-223.html", "civil-code-131-1948/article-224.html", "civil-code-131-1948/article-225.html", "civil-code-131-1948/article-226.html", "civil-code-131-1948/article-230.html", "civil-code-131-1948/article-231.html", "civil-code-131-1948/article-232.html", "civil-code-131-1948/article-234.html", "civil-code-131-1948/article-236.html", "civil-code-131-1948/article-237.html", "civil-code-131-1948/article-241.html", "civil-code-131-1948/article-243.html", "civil-code-131-1948/article-244.html", "civil-code-131-1948/article-251.html", "civil-code-131-1948/article-252.html", "civil-code-131-1948/article-254.html", "civil-code-131-1948/article-259.html", "civil-code-131-1948/article-260.html", "civil-code-131-1948/article-274.html", "civil-code-131-1948/article-285.html", "civil-code-131-1948/article-294.html", "civil-code-131-1948/article-300.html", "civil-code-131-1948/article-301.html", "civil-code-131-1948/article-302.html", "civil-code-131-1948/article-313.html", "civil-code-131-1948/article-323.html", "civil-code-131-1948/article-326.html", "civil-code-131-1948/article-327.html", "civil-code-131-1948/article-336.html", "civil-code-131-1948/article-338.html", "civil-code-131-1948/article-350.html", "civil-code-131-1948/article-351.html", "civil-code-131-1948/article-352.html", "civil-code-131-1948/article-357.html", "civil-code-131-1948/article-360.html", "civil-code-131-1948/article-362.html", "civil-code-131-1948/article-364.html", "civil-code-131-1948/article-373.html", "civil-code-131-1948/article-374.html", "civil-code-131-1948/article-375.html", "civil-code-131-1948/article-376.html", "civil-code-131-1948/article-377.html", "civil-code-131-1948/article-378.html", "civil-code-131-1948/article-381.html", "civil-code-131-1948/article-383.html", "civil-code-131-1948/article-384.html", "civil-code-131-1948/article-385.html", "civil-code-131-1948/article-386.html", "civil-code-131-1948/article-387.html", "civil-code-131-1948/article-418.html", "civil-code-131-1948/article-419.html", "civil-code-131-1948/article-421.html", "civil-code-131-1948/article-425.html", "civil-code-131-1948/article-428.html", "civil-code-131-1948/article-430.html", "civil-code-131-1948/article-433.html", "civil-code-131-1948/article-435.html", "civil-code-131-1948/article-439.html", "civil-code-131-1948/article-441.html", "civil-code-131-1948/article-447.html", "civil-code-131-1948/article-453.html", "civil-code-131-1948/article-457.html", "civil-code-131-1948/article-458.html", "civil-code-131-1948/article-459.html", "civil-code-131-1948/article-465.html", "civil-code-131-1948/article-466.html", "civil-code-131-1948/article-470.html", "civil-code-131-1948/article-471.html", "civil-code-131-1948/article-487.html", "civil-code-131-1948/article-488.html", "civil-code-131-1948/article-489.html", "civil-code-131-1948/article-494.html", "civil-code-131-1948/article-500.html", "civil-code-131-1948/article-501.html", "civil-code-131-1948/article-502.html", "civil-code-131-1948/article-507.html", "civil-code-131-1948/article-517.html", "civil-code-131-1948/article-519.html", "civil-code-131-1948/article-525.html", "civil-code-131-1948/article-529.html", "civil-code-131-1948/article-544.html", "civil-code-131-1948/article-558.html", "civil-code-131-1948/article-559.html", "civil-code-131-1948/article-563.html", "civil-code-131-1948/article-565.html", "civil-code-131-1948/article-570.html", "civil-code-131-1948/article-574.html", "civil-code-131-1948/article-576.html", "civil-code-131-1948/article-579.html", "civil-code-131-1948/article-581.html", "civil-code-131-1948/article-588.html", "civil-code-131-1948/article-589.html", "civil-code-131-1948/article-590.html", "civil-code-131-1948/article-592.html", "civil-code-131-1948/article-594.html", "civil-code-131-1948/article-595.html", "civil-code-131-1948/article-598.html", "civil-code-131-1948/article-601.html", "civil-code-131-1948/article-606.html", "civil-code-131-1948/article-614.html", "civil-code-131-1948/article-619.html", "civil-code-131-1948/article-641.html", "civil-code-131-1948/article-644.html", "civil-code-131-1948/article-649.html", "civil-code-131-1948/article-650.html", "civil-code-131-1948/article-651.html", "civil-code-131-1948/article-657.html", "civil-code-131-1948/article-662.html", "civil-code-131-1948/article-663.html", "civil-code-131-1948/article-669.html", "civil-code-131-1948/article-671.html", "civil-code-131-1948/article-676.html", "civil-code-131-1948/article-682.html", "civil-code-131-1948/article-685.html", "civil-code-131-1948/article-686.html", "civil-code-131-1948/article-687.html", "civil-code-131-1948/article-89.html", "civil-code-131-1948/article-90.html", "civil-code-131-1948/article-93.html", "civil-code-131-1948/article-95.html", "civil-code-131-1948/article-96.html", "civil-code-131-1948/article-99.html", "labor-law-14-2025/article-1.html", "labor-law-14-2025/article-100.html", "labor-law-14-2025/article-101.html", "labor-law-14-2025/article-104.html", "labor-law-14-2025/article-105.html", "labor-law-14-2025/article-106.html", "labor-law-14-2025/article-107.html", "labor-law-14-2025/article-108.html", "labor-law-14-2025/article-109.html", "labor-law-14-2025/article-11.html", "labor-law-14-2025/article-111.html", "labor-law-14-2025/article-113.html", "labor-law-14-2025/article-114.html", "labor-law-14-2025/article-117.html", "labor-law-14-2025/article-12.html", "labor-law-14-2025/article-121.html", "labor-law-14-2025/article-122.html", "labor-law-14-2025/article-125.html", "labor-law-14-2025/article-126.html", "labor-law-14-2025/article-128.html", "labor-law-14-2025/article-129.html", "labor-law-14-2025/article-131.html", "labor-law-14-2025/article-132.html", "labor-law-14-2025/article-134.html", "labor-law-14-2025/article-135.html", "labor-law-14-2025/article-136.html", "labor-law-14-2025/article-137.html", "labor-law-14-2025/article-138.html", "labor-law-14-2025/article-139.html", "labor-law-14-2025/article-14.html", "labor-law-14-2025/article-140.html", "labor-law-14-2025/article-141.html", "labor-law-14-2025/article-142.html", "labor-law-14-2025/article-143.html", "labor-law-14-2025/article-145.html", "labor-law-14-2025/article-147.html", "labor-law-14-2025/article-148.html", "labor-law-14-2025/article-149.html", "labor-law-14-2025/article-150.html", "labor-law-14-2025/article-152.html", "labor-law-14-2025/article-153.html", "labor-law-14-2025/article-154.html", "labor-law-14-2025/article-159.html", "labor-law-14-2025/article-162.html", "labor-law-14-2025/article-164.html", "labor-law-14-2025/article-165.html", "labor-law-14-2025/article-166.html", "labor-law-14-2025/article-167.html", "labor-law-14-2025/article-168.html", "labor-law-14-2025/article-169.html", "labor-law-14-2025/article-170.html", "labor-law-14-2025/article-171.html", "labor-law-14-2025/article-172.html", "labor-law-14-2025/article-177.html", "labor-law-14-2025/article-179.html", "labor-law-14-2025/article-18.html", "labor-law-14-2025/article-182.html", "labor-law-14-2025/article-185.html", "labor-law-14-2025/article-187.html", "labor-law-14-2025/article-188.html", "labor-law-14-2025/article-19.html", "labor-law-14-2025/article-190.html", "labor-law-14-2025/article-192.html", "labor-law-14-2025/article-199.html", "labor-law-14-2025/article-202.html", "labor-law-14-2025/article-203.html", "labor-law-14-2025/article-204.html", "labor-law-14-2025/article-205.html", "labor-law-14-2025/article-206.html", "labor-law-14-2025/article-21.html", "labor-law-14-2025/article-216.html", "labor-law-14-2025/article-217.html", "labor-law-14-2025/article-219.html", "labor-law-14-2025/article-223.html", "labor-law-14-2025/article-224.html", "labor-law-14-2025/article-229.html", "labor-law-14-2025/article-231.html", "labor-law-14-2025/article-237.html", "labor-law-14-2025/article-238.html", "labor-law-14-2025/article-239.html", "labor-law-14-2025/article-241.html", "labor-law-14-2025/article-242.html", "labor-law-14-2025/article-245.html", "labor-law-14-2025/article-247.html", "labor-law-14-2025/article-249.html", "labor-law-14-2025/article-250.html", "labor-law-14-2025/article-253.html", "labor-law-14-2025/article-255.html", "labor-law-14-2025/article-256.html", "labor-law-14-2025/article-259.html", "labor-law-14-2025/article-26.html", "labor-law-14-2025/article-261.html", "labor-law-14-2025/article-263.html", "labor-law-14-2025/article-264.html", "labor-law-14-2025/article-265.html", "labor-law-14-2025/article-268.html", "labor-law-14-2025/article-269.html", "labor-law-14-2025/article-271.html", "labor-law-14-2025/article-272.html", "labor-law-14-2025/article-275.html", "labor-law-14-2025/article-276.html", "labor-law-14-2025/article-282.html", "labor-law-14-2025/article-286.html", "labor-law-14-2025/article-288.html", "labor-law-14-2025/article-289.html", "labor-law-14-2025/article-29.html", "labor-law-14-2025/article-291.html", "labor-law-14-2025/article-293.html", "labor-law-14-2025/article-294.html", "labor-law-14-2025/article-295.html", "labor-law-14-2025/article-296.html", "labor-law-14-2025/article-298.html", "labor-law-14-2025/article-32.html", "labor-law-14-2025/article-33.html", "labor-law-14-2025/article-35.html", "labor-law-14-2025/article-38.html", "labor-law-14-2025/article-4.html", "labor-law-14-2025/article-41.html", "labor-law-14-2025/article-42.html", "labor-law-14-2025/article-48.html", "labor-law-14-2025/article-5.html", "labor-law-14-2025/article-54.html", "labor-law-14-2025/article-57.html", "labor-law-14-2025/article-58.html", "labor-law-14-2025/article-64.html", "labor-law-14-2025/article-65.html", "labor-law-14-2025/article-67.html", "labor-law-14-2025/article-7.html", "labor-law-14-2025/article-70.html", "labor-law-14-2025/article-75.html", "labor-law-14-2025/article-76.html", "labor-law-14-2025/article-78.html", "labor-law-14-2025/article-8.html", "labor-law-14-2025/article-80.html", "labor-law-14-2025/article-82.html", "labor-law-14-2025/article-83.html", "labor-law-14-2025/article-87.html", "labor-law-14-2025/article-88.html", "labor-law-14-2025/article-89.html", "labor-law-14-2025/article-90.html", "labor-law-14-2025/article-91.html", "labor-law-14-2025/article-92.html", "labor-law-14-2025/article-93.html", "labor-law-14-2025/article-94.html", "labor-law-14-2025/article-95.html", "labor-law-14-2025/article-96.html"]
UN_NOINDEX = ["government-contracts.html"]
BASE = '855984f'

def read(p):
    return open(p, encoding='utf-8', errors='surrogateescape').read()

def write(p, s):
    open(p, 'w', encoding='utf-8', errors='surrogateescape').write(s)

# 1. restore pages
n = 0
for p in RESTORE:
    r = subprocess.run(['git', 'show', BASE + ':' + p], capture_output=True, text=True)
    if r.returncode == 0:
        write(p, r.stdout)
        n += 1
print('restored', n)

# 2. rebuild the redirect map from the files themselves (no stale entries)
import glob as _g

def rebuild():
    rp = '.github/internal/guard/redirects.json'
    red = json.load(open(rp, encoding='utf-8'))
    fr = {}
    for f in _g.glob('**/*.html', recursive=True):
        if f.startswith(('tools/', 'build/')):
            continue
        head = open(f, encoding='utf-8', errors='ignore').read()[:4000]
        if 'http-equiv="refresh"' not in head:
            continue
        m = re.search(r'http-equiv="refresh" content="0;\s*url=([^"]+)"', head, re.I)
        if m:
            t = m.group(1).strip().replace('https://arabiccontracts.com', '')
            if not t.startswith('/'):
                t = '/' + t
            fr['/' + f] = t
    red['file_redirects'] = fr
    red['_count'] = len(fr) + len(red.get('path_redirects', {})) + len(red.get('host_redirects', {}))
    json.dump(red, open(rp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return len(fr)

# 3. chapter pages: delete any whose articles are all restored
kept = 0
for f in _g.glob('*/chapter-*.html'):
    s = read(f)
    ids = re.findall(r'id="a(\d+)"', s)
    d = f.split('/')[0]
    still = []
    for i in ids:
        ap = '%s/article-%s.html' % (d, i)
        if os.path.exists(ap) and 'http-equiv="refresh"' in read(ap)[:3000]:
            still.append(i)
    if not still:
        os.remove(f)
    else:
        kept += 1
print('chapters kept', kept)
print('redirects rebuilt', rebuild())

# 3b. honest stub titles
for f in _g.glob('**/*.html', recursive=True):
    if f.startswith(('tools/', 'build/')):
        continue
    s = read(f)
    head = s[:4000]
    if 'http-equiv="refresh"' not in head:
        continue
    m = re.search(r'http-equiv="refresh" content="0;\s*url=([^"]+)"', head, re.I)
    if not m:
        continue
    tgt = m.group(1).split('#')[0].lstrip('/')
    if tgt.endswith('/'):
        tgt += 'index.html'
    name = ''
    if os.path.exists(tgt):
        tm = re.search(r'<title>(.*?)</title>', read(tgt), re.S)
        if tm:
            name = re.sub(r'\s*\|\s*محامي عقود\s*$', '', tm.group(1)).strip()
    new_t = 'تحويل — ' + name if name else 'تحويل — صفحة بديلة'
    s2 = re.sub(r'<title>.*?</title>', '<title>%s</title>' % new_t, s, count=1, flags=re.S)
    s2 = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda mm: mm.group(1) + new_t + mm.group(2), s2, count=1)
    if s2 != s:
        write(f, s2)

# 4. never noindex a page with GSC impressions
for p in UN_NOINDEX:
    if os.path.exists(p):
        s = read(p)
        s2 = re.sub(r'<meta name="robots" content="noindex,follow">\s*', '', s, count=1)
        s2 = re.sub(r'<meta name="robots" content="noindex">\s*', '', s2, count=1)
        if s2 != s:
            write(p, s2)
print('un-noindexed', len(UN_NOINDEX))

# 5. owner-approved about line + stub link fix
p = 'about/index.html'
if os.path.exists(p):
    s = read(p)
    s = s.replace('ومراجعة العقود، والعمل يشمل', 'ومراجعة العقود، بخبرة تتجاوز عشرين عامًا في العمل التعاقدي، والعمل يشمل', 1)
    write(p, s)
for f in ('shop-partnership-contract.html', 'articles/founders-agreement-basics.html', 'articles/partnership-agreement-basics.html'):
    if os.path.exists(f):
        s = read(f).replace('href="/partner.html"', 'href="/partnership-contract.html"')
        write(f, s)

subprocess.run([sys.executable, 'tools/sitemap.py'], check=False)
print('done')
