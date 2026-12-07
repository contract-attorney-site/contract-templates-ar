#!/usr/bin/env python3
"""Inject a working mobile menu button into every page header (idempotent)."""
import glob, re, sys

STYLE = '''<style id="mnav">
.bar .menu-btn{display:none;background:transparent;border:0;box-shadow:none;color:#fff;padding:6px;cursor:pointer;align-items:center;justify-content:center;min-width:44px;min-height:44px;border-radius:8px;order:9;margin-inline-start:auto}
.bar .menu-btn svg{width:26px;height:26px;stroke:#fff;fill:none;stroke-width:2.2;stroke-linecap:round;display:block}
.bar .menu-btn:focus-visible{outline:2px solid #D8B95C;outline-offset:2px}
@media(max-width:820px){
 header .bar{flex-wrap:wrap!important}
 .bar .brand,.bar .logo{order:1}
 .bar .menu-btn{display:inline-flex!important}
 header nav:not(.open){display:none!important}
 header nav.open{display:flex!important;order:3;width:100%;flex-direction:column;align-items:stretch;gap:0;padding:6px 0 10px}
 header nav.open a{display:block!important;padding:11px 10px!important;font-size:15px!important;border-bottom:1px solid rgba(255,255,255,.10);white-space:normal!important}
 header nav.open a:last-child{border-bottom:0}
}
</style>
'''

BTN = ('<button class="menu-btn" type="button" aria-label="القائمة" aria-expanded="false" aria-controls="sitenav">'
       '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button>')

JS = '''<script id="mnavjs">(function(){var b=document.querySelector('header .menu-btn'),n=document.querySelector('header nav');if(!b||!n)return;n.id='sitenav';b.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();var o=n.classList.toggle('open');b.setAttribute('aria-expanded',o?'true':'false');});n.addEventListener('click',function(e){var t=e.target;if(t&&t.tagName==='A'){n.classList.remove('open');b.setAttribute('aria-expanded','false');}});document.addEventListener('keydown',function(e){if(e.key==='Escape'&&n.classList.contains('open')){n.classList.remove('open');b.setAttribute('aria-expanded','false');b.focus();}});})();</script>
'''

CSSVER = '27'

def bump(path):
    s = open(path, encoding='utf-8').read()
    n = re.sub(r'(mobile-fixes-v2\.css\?v=)[0-9a-z]+', r'\g<1>' + CSSVER, s)
    if n != s:
        open(path, 'w', encoding='utf-8').write(n)
        return True
    return False

def bump_style(path):
    s = open(path, encoding='utf-8').read()
    n = re.sub(r'(style\.css\?v=)[0-9a-z]+', r'\g<1>20261207b', s)
    if n != s:
        open(path, 'w', encoding='utf-8').write(n); return True
    return False

def bump_ds(path):
    s = open(path, encoding='utf-8').read()
    n = re.sub(r'(home-ds\.css\?v=)[0-9a-z]+', r'\g<1>17', s)
    if n != s:
        open(path, 'w', encoding='utf-8').write(n); return True
    return False

def patch(path):
    s = open(path, encoding='utf-8').read()
    if 'id="mnav"' in s:
        changed = False
        if 'id="mnavjs"' not in s and 'class="menu-btn"' in s:
            s = s.replace('</body>', JS + '</body>', 1) if '</body>' in s else s + JS
            open(path, 'w', encoding='utf-8').write(s)
            changed = True
        if 'border-radius:8px;order:9;margin-inline-start:auto' in s:
            open(path,'w',encoding='utf-8').write(s.replace('border-radius:8px;order:9;margin-inline-start:auto','border-radius:8px;order:2;margin-inline-start:auto'))
            return True
        return changed
    if '<header' not in s or '</head>' not in s:
        return False
    # صفحة عندها زر قائمة أصلاً: نضمن السكربت بس، من غير بلوك style ولا زر مكرر
    if 'class="menu-btn"' in s:
        if 'id="mnavjs"' not in s:
            s = s.replace('</body>', JS + '</body>', 1) if '</body>' in s else s + JS
            open(path, 'w', encoding='utf-8').write(s)
            return True
        return False
    # button as first child of the header bar
    m = re.search(r'<div class="wrap bar">', s)
    if not m:
        return False
    s = s[:m.end()] + BTN + s[m.end():]
    s = s.replace('</head>', STYLE + '</head>', 1)
    if '</body>' in s:
        s = s.replace('</body>', JS + '</body>', 1)
    else:
        s += JS
    open(path, 'w', encoding='utf-8').write(s)
    return True

n = 0
for p in sorted(glob.glob('*.html') + glob.glob('*/*.html') + glob.glob('*/*/*.html')):
    try:
        b1 = bump(p)
        b2 = bump_ds(p)
        b3 = bump_style(p)
        b = b1 or b2 or b3
        if patch(p) or b:
            n += 1
    except Exception as e:
        print('ERR', p, e, file=sys.stderr)
print('patched', n)
