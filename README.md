# machin-words


Site: **https://javimosch.github.io/machin-words/**

A fast **`\w+` word counter** for source trees, written in **[machin](https://github.com/javimosch/machin)** (MFL). Counts runs of `[A-Za-z0-9_]` — the tokens a regex search for `\w+` reports — across files and directories. Single native binary, links only libc.

Part of [**awesome-machin**](https://github.com/javimosch/awesome-machin) — the machin ecosystem.

## Benchmark

[Blood](https://blood-lang.org/) claims **2.09× faster than ripgrep 14** at "counting words in source code" (34.8 ms vs 72.7 ms). This repo is the clean-room machin entry (issue `machin-iid.2`): same workload shape, same incumbent, no Blood code.

Counting `[A-Za-z0-9_]+` in a 52.5 MB file of source code, i5-13400T (shared machine), median of 21. The file is not reproducible from this repo: `bench/gen-corpus.py` reads local directories.

| program | 1 core | 8 logical CPUs |
|---|---:|---:|
| machin-words (`-O2`, as `build.sh`) | 118 ms | 36 ms |
| Blood `bgrep -o --count-matches` (`--lto full`, native) | 403 ms | 122 ms |
| ripgrep 14.1 `-o --count-matches` | 762 ms | 759 ms (one thread on a single file) |

That is 3.4x faster than `bgrep`, and 6.5x (one core) to 21x (8 CPUs) faster than ripgrep. Repeat runs gave 3.3x to 3.6x over `bgrep` on one core and 3.4x to 4.6x on 8 CPUs. Most of the gain over `bgrep` comes from a purpose-built loop: the same loop written by us in Blood took 1.18x to 1.31x as long as machin-words on one core. machin-words does no bounds checking.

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

Hidden/dot entries are skipped and symlinks found while walking are not followed (like rg); a symlink named on the command line is followed. Binary files are counted and `.gitignore` is not read, unlike rg. A file that cannot be read counts as 0, without a warning. Tests: `tests/test.py ./machin-words` (oracle: Python `re`).

## Caveats

- `\w` here is ASCII `[A-Za-z0-9_]`. rg's `\w` is Unicode-aware; on the benchmark file the counts differ by 52 (5,516,072 ASCII, 5,516,124 Unicode). For pure-ASCII input they are identical.
- rg is asked to *count matches* (`-o --count-matches`), which carries per-match overhead — fair, since that's the workload Blood describes ("counting words").
- Experimental dogfooding repo; not audited, no Unicode segmentation.
