#!/usr/bin/env python3
"""Build a ~50MB 'source code' corpus by concatenating real source files."""
import os, sys
roots = [os.path.expanduser("~/ai/machin"), "/usr/lib/go/src", "/usr/include"]
out = open("src50mb.txt", "wb")
total = 0
LIMIT = 50 * 1024 * 1024
files = []
for root in roots:
    if not os.path.isdir(root):
        continue
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if not d.startswith(".")]
        for fn in fns:
            p = os.path.join(dp, fn)
            if os.path.isfile(p) and not os.path.islink(p):
                files.append(p)
files.sort()
while total < LIMIT:
    for p in files:
        try:
            data = open(p, "rb").read()
        except OSError:
            continue
        out.write(data)
        total += len(data)
        if total >= LIMIT:
            break
print(total, "bytes")
