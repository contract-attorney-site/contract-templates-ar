#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Restore the three section-gateway pages deleted in batch 4 by mistake."""
import subprocess, os, sys, json, re, glob

FILES = ['de/index.html', 'packs/index.html', 'books/index.html']
BASE = 'a79ce1d^'
for f in FILES:
    r = subprocess.run(['git', 'show', BASE + ':' + f], capture_output=True, text=True)
    if r.returncode == 0:
        os.makedirs(os.path.dirname(f) or '.', exist_ok=True)
        open(f, 'w', encoding='utf-8', errors='surrogateescape').write(r.stdout)
        print('restored', f, len(r.stdout))
subprocess.run([sys.executable, 'tools/sitemap.py'], check=False)
