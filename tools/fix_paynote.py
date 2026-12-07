#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Free-note line: no inline colour, colour comes from CSS only (cream on navy)."""
import re
PAGES=['legal-fees-contract.html','property-sale-contract.html','agency-contract.html','partnership-contract.html']
STYLE='<style id="paynote-color">.paynote{color:#6B5228}</style>'
n=0
for p in PAGES:
    s=open(p,encoding='utf-8').read(); o=s
    # 1) drop any inline colour on .paynote (keep size/weight/margin)
    def clean(m):
        tag=m.group(0)
        tag=re.sub(r'\s*color\s*:\s*#?[0-9A-Fa-f]{3,8}\s*;?', '', tag)
        tag=re.sub(r'style="\s*;', 'style="', tag)
        return tag
    s=re.sub(r'<p class="paynote"[^>]*>', clean, s)
    # 2) replace the old media block, ensure the CSS rule exists once
    s=re.sub(r'<style id="paynote-mobile">.*?</style>', '', s, flags=re.S)
    if 'id="paynote-color"' in s:
        s=re.sub(r'<style id="paynote-color">.*?</style>', STYLE, s, flags=re.S)
    else:
        s=s.replace('</body>', STYLE+'</body>', 1)
    if s!=o:
        open(p,'w',encoding='utf-8').write(s); n+=1
print('paynote pages updated', n)
