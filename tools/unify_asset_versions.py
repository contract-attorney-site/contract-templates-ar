#!/usr/bin/env python3
"""يوحّد بصمة ?v= لكل أصل محلي (css/js) على هاش المحتوى، ويصلّح اسم التحميل الناقص."""
import glob, re, os, hashlib, collections

pages = [p for p in glob.glob('*.html') + glob.glob('*/*.html')
         if not p.startswith(('tools/', '.git'))]
ASSET = re.compile(r'((?:"|\(|\')((?!/|http|#)[^"\')]*\.(?:css|js)))(?:\?v=[^"\')\s]*)?(?=("|\)|\'))')
changed = 0
cache = {}
for p in pages:
    h = open(p, encoding='utf-8').read()
    base = os.path.dirname(p) or '.'

    def repl(m):
        path = m.group(2)
        real = os.path.normpath(os.path.join(base, path))
        if not os.path.isfile(real):
            return m.group(1)
        if real not in cache:
            cache[real] = hashlib.sha256(open(real, 'rb').read()).hexdigest()[:8]
        return f'{m.group(1)}?v={cache[real]}'

    new = ASSET.sub(repl, h)
    if new != h:
        open(p, 'w', encoding='utf-8').write(new)
        changed += 1
print('صفحات اتغيّرت:', changed, '| أصول محسوبة:', len(cache))
