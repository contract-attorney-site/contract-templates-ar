#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Set og:image / twitter:image per page to its own share image (idempotent)."""
import re, os
BASE='https://arabiccontracts.com/og/'
MAP={
 'social-media-management':'arabiccontracts-og-78-social-media-management-1200x630.jpg',
 'full-time':'arabiccontracts-og-79-full-time-1200x630.jpg',
 'free-work':'arabiccontracts-og-80-free-work-1200x630.jpg',
 'nda-mutual':'arabiccontracts-og-81-nda-mutual-1200x630.jpg',
 'marketing-services':'arabiccontracts-og-82-marketing-services-1200x630.jpg',
 'residential-lease':'arabiccontracts-og-83-residential-lease-1200x630.jpg',
 'commercial-lease':'arabiccontracts-og-84-commercial-lease-1200x630.jpg',
 'partnership-contract':'arabiccontracts-og-85-partnership-contract-1200x630.jpg',
 'agency-contract':'arabiccontracts-og-86-agency-contract-1200x630.jpg',
 'property-sale-contract':'arabiccontracts-og-87-property-sale-contract-1200x630.jpg',
 'legal-fees-contract':'arabiccontracts-og-88-legal-fees-contract-1200x630.jpg',
 'cleaning-services-contract':'arabiccontracts-og-89-cleaning-services-contract-1200x630.jpg',
 'catalog':'arabiccontracts-og-90-catalog-1200x630.jpg',
}
n=0
for slug,img in MAP.items():
    p=slug+'.html'
    if not os.path.exists(p): continue
    s=open(p,encoding='utf-8').read(); o=s
    url=BASE+img
    s=re.sub(r'(<meta\s+property="og:image"\s+content=")[^"]*(")', lambda m: m.group(1)+url+m.group(2), s)
    s=re.sub(r'(<meta\s+name="twitter:image"\s+content=")[^"]*(")', lambda m: m.group(1)+url+m.group(2), s)
    if 'name="twitter:image"' not in s:
        s=re.sub(r'(<meta\s+property="og:image"\s+content="[^"]*">)',
                 lambda m: m.group(1)+'\n<meta name="twitter:image" content="'+url+'">', s, count=1)
    if 'name="twitter:title"' not in s:
        s=re.sub(r'(<meta\s+property="og:title"\s+content="[^"]*">)',
                 lambda m: m.group(1)+'\n<meta name="twitter:title" content="'+re.search(r'property="og:title"\s+content="([^"]*)"',s).group(1)+'">', s, count=1)
    if 'name="twitter:card"' not in s:
        s=re.sub(r'(<meta\s+property="og:image"[^>]*>)',
                 lambda m: m.group(1)+'\n<meta name="twitter:card" content="summary_large_image">', s, count=1)
    if s!=o:
        open(p,'w',encoding='utf-8').write(s); n+=1
print('og pages updated', n)
