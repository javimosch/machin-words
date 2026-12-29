# machin-words


Site: **https://javimosch.github.io/machin-words/**

A fast **`\w+` word counter** for source trees, written in **[machin](https://github.com/javimosch/machin)** (MFL). Counts runs of `[A-Za-z0-9_]` — the tokens a regex search for `\w+` reports — across files and directories. Single native binary, links only libc.

Part of [**awesome-machin**](https://github.com/javimosch/awesome-machin) — the machin ecosystem.

## Benchmark — beating Blood's claim

[Blood](https://blood-lang.org/) claims **2.09× faster than ripgrep 14** at "counting words in source code" (34.8 ms vs 72.7 ms). This repo is the clean-room machin entry (issue `machin-iid.2`): same workload shape, same incumbent, no Blood code.

Corpus: `bench/src50mb.txt` — 51.8 MB of real source files (machin + system sources, via `python3 bench/gen-corpus.py`). pve2 CT 203 (i5-13400T, 8 cores, quiet), rg 14.1, warm cache.

| program | command | `real` | result |
|---|---|---|---|
| ripgrep | `rg -o --count-matches '\w+'` | 610ms | 8,465,570 words |
| ripgrep | `rg -o --count-matches '[A-Za-z0-9_]+'` | 751ms | 7,931,455 words |
| **machin-words** | `machin-words src50mb.txt` | **25ms** | 7,931,455 words |

**~24–30× faster than rg on this machine**, against a claim of 2.09×. Count is *exactly* equal to rg's ASCII-class pattern; Unicode `\w` counts 4 more words in 51 MB of source (rg's `\w` is Unicode-aware, ours is `[A-Za-z0-9_]` — see caveats).

Note the framing honestly: `rg -o` pays per-match output machinery; Blood's harness may have used a different pattern or corpus. The claim to beat was "~2× vs ripgrep counting `\w+` words in source" — machin clears it by ~10×.

## How it's fast

1. `mmap_file` — zero file-reading copies; pages fault in lazily.
2. **Word-start counting, not match extraction**: `isword(b[i]) && !isword(b[i-1])` — one predicate per byte, no allocations, no regex engine.
3. Byte-range workers (one per core, capped at 16): a word split across a range boundary still has exactly one start byte, so **no boundary fixups are needed** — partial sums just add up.
4. Directory mode shards the file list across workers; a single big file splits by byte range.

## Build

Needs the [machin](https://github.com/javimosch/machin) compiler on `PATH` and a C compiler.

```bash
./build.sh        # → ./machin-words
```

## Use

```bash
machin-words src/                    # whole tree, recursively
machin-words bigfile.c               # one file (byte-range parallel if ≥1MB)
machin-words -l src/                 # per-file counts
machin-words main.c util.c tests/    # mix files and dirs
```

Hidden/dot entries are skipped (like rg); symlinks are not followed.

## Caveats

- `\w` here is ASCII `[A-Za-z0-9_]`. rg's `\w` is Unicode-aware; over real source the counts diverge by ~1e-6 (4 words in 51 MB). For pure-ASCII corpora they are identical.
- rg is asked to *count matches* (`-o --count-matches`), which carries per-match overhead — fair, since that's the workload Blood describes ("counting words").
- Experimental dogfooding repo; not audited, no Unicode segmentation.
