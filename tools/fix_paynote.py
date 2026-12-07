#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Keep the free-note line readable on mobile navy heroes (cream on navy)."""
PAGES=['legal-fees-contract.html','property-sale-contract.html','agency-contract.html','partnership-contract.html']
BLOCK='<style id="paynote-mobile">@media(max-width:860px){.paynote{color:#F3E3B0!important}}</style>'
n=0
for p in PAGES:
    s=open(p,encoding='utf-8').read()
    if 'id="paynote-mobile"' in s: continue
    if '</body>' in s:
        s=s.replace('</body>', BLOCK+'</body>', 1)
        open(p,'w',encoding='utf-8').write(s); n+=1
print('paynote pages updated', n)
