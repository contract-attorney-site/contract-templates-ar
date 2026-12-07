#!/usr/bin/env python3
"""Give every .art section an id ft-sec-N (in order, التمهيد not numbered) so the TOC anchors resolve."""
import re,sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read(); n=[0]
def rep(m):
    h=m.group(1)
    if 'التمهيد' in h: return m.group(0)
    n[0]+=1
    return '<div class="art" id="ft-sec-%d">%s'%(n[0],h)
s=re.sub(r'<div class="art">(<h3>.*?</h3>)',rep,s)
open(p,'w',encoding='utf-8').write(s)
print('ids added',n[0])
