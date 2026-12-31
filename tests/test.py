#!/usr/bin/env python3
"""Oracle: Python re over the same bytes, with its own tree walk.
Usage: tests/test.py [path/to/machin-words]"""
import os, random, re, subprocess, sys, tempfile

BIN = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "machin-words")
os.chdir(tempfile.mkdtemp())
os.environ["ASAN_OPTIONS"] = "detect_leaks=0"
W = re.compile(rb"[A-Za-z0-9_]+")
fails = 0

def check(name, args, want):
    global fails
    p = subprocess.run([BIN, *args], capture_output=True, text=True, timeout=60)
    got = p.stdout.strip().split("\n")[-1]
    if p.returncode or got != str(want):
        fails += 1
        print("FAIL", name, args, "got", got, "want", want, p.stderr[:200])

def write(path, data):
    with open(path, "wb") as f:
        f.write(data)
    return len(W.findall(data))

R = random.Random(3)
alpha = b"ab_Z9 \n.-\x00\xc3\xa9"
sizes = [0, 1, 4095, 4096, 4097, 1048575, 1048576, 1048577, 2097152]
sizes += [R.randint(0, 3000000) for _ in range(20)] + [R.randint(0, 3000) for _ in range(100)]
for s in sizes:
    n = write("one", bytes(R.choices(alpha, k=s)))
    check("single", ["one"], n)
    check("single -l", ["-l", "one"], n)

os.makedirs("t/d/.hid")
os.makedirs("t/outside")
total = write("t/d/a", b"one two three\n")
total += write("t/d/big", b"word " * 300000)
write("t/d/.dot", b"x " * 5)
write("t/d/.hid/c", b"y " * 7)
out = write("t/outside/b", b"x y\n")
os.symlink("../outside/b", "t/d/link_out")
os.symlink("a", "t/d/link_in")
os.symlink("../outside", "t/d/link_dir")
os.symlink("..", "t/d/loop")
os.symlink("missing", "t/d/dangling")
check("tree skips links", ["t/d"], total)
check("two args", ["t/d", "t/outside"], total + out)
check("explicit file link followed", ["t/d/link_out"], out)
check("explicit dir link followed", ["t/d/link_dir"], out)
os.makedirs("t/only")
os.symlink("../outside/b", "t/only/l")
check("tree of only links", ["t/only"], 0)

print("failures:", fails)
sys.exit(1 if fails else 0)
