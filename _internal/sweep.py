#!/usr/bin/env python3
"""يفحص الموقع الحي على دفعات ويكمّل حالة اللوحة: python3 sweep.py 0 60"""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gate

a = sys.argv[1:]
start = int(a[0]) if a else 0
end = int(a[1]) if len(a) > 1 else 60
gate.BASE = "https://arabiccontracts.com"
locs = gate.sitemap_urls()
keys = [gate.key_of(u) for u in locs]
chunk = keys[start:end]
env = dict(os.environ, GATE_BASE="https://arabiccontracts.com")
r = subprocess.run([sys.executable, os.path.join(HERE, "gate.py"), "--no-visual", "--pages", ",".join(chunk)],
                   capture_output=True, text=True, env=env, timeout=600)
lines = [l for l in r.stdout.splitlines() if l.startswith("[") or "صفحات مفحوصة" in l]
print("chunk %d-%d من %d | exit=%d" % (start, end, len(keys), r.returncode))
print("\n".join(lines[:14]))
