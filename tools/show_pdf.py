#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, sys
for f in sys.argv[1:]:
    s = open('/tmp/live4/' + f, encoding='utf-8').read()
    head = s.split('<div id="contract-fulltext"')[0]
    print('==', f)
    for c in re.findall(r'.{60}PDF.{50}', head)[:4]:
        print('   ', re.sub(r'\s+', ' ', c))
