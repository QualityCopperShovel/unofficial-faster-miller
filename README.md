# Unofficial faster build of Miller 6.25.0

[Miller](https://github.com/johnkerl/miller) (`mlr`) is a command-line tool for CSV, JSON and similar files, by John Kerl and contributors. This is **not** their project and they have not endorsed it. It is seven patches on Miller 6.25.0 that make it start and run faster while printing the same output.

**AI agents wrote the patches, the tests and this page.** No person has reviewed the code line by line. Decide with that in mind, and compare on your own files first.

## Compare on your own file

One command, Linux or macOS. It downloads the official program and this one to a temporary folder, checks both checksums, runs both on your file, and shows times and whether the output is the same. Your file stays on your computer and nothing is installed.

```
curl -fsSL https://raw.githubusercontent.com/QualityCopperShovel/unofficial-faster-miller/main/compare.sh | sh -s -- yourfile.csv
```

To try a command of your own, add it: `... | sh -s -- yourfile.csv --icsv --ojson sort -nr price`

## How much faster

A made-up 32 MB CSV file of 800,000 records, official 6.25.0 release against this build, best of 7 runs, on GitHub's shared test machines. Reproduce it with `tests/bench.py`.

| Command | Linux, Intel (2 processors) | Linux, ARM (2) | Mac, M2 (5) |
|---|---|---|---|
| start and stop | 15 → 3 ms, 4.9x | 16 → 3 ms, 5.3x | 17 → 9 ms, 1.9x |
| sort by text, then number | 3271 → 1481 ms, 2.2x | 4863 → 1086 ms, 4.5x | 2622 → 707 ms, 3.7x |
| sort by number | 2041 → 1423 ms, 1.4x | 2066 → 931 ms, 2.2x | 1593 → 725 ms, 2.2x |
| mean, min, median, max per group | 2392 → 1533 ms, 1.6x | 2492 → 1427 ms, 1.7x | 1570 → 874 ms, 1.8x |
| sum per group | 404 → 207 ms, 1.9x | 343 → 198 ms, 1.7x | 186 → 133 ms, 1.4x |
| copy CSV | 409 → 235 ms, 1.7x | 322 → 201 ms, 1.6x | 218 → 187 ms, 1.2x |
| compute a column (`put`) | 697 → 534 ms, 1.3x | 590 → 443 ms, 1.3x | 304 → 262 ms, 1.2x |
| filter | 428 → 345 ms, 1.2x | 360 → 270 ms, 1.3x | 199 → 150 ms, 1.3x |
| CSV to JSON | 1020 → 875 ms, 1.2x | 856 → 780 ms, 1.1x | 597 → 567 ms, 1.1x |
| count distinct | 643 → 567 ms, 1.1x | 436 → 389 ms, 1.1x | 237 → 225 ms, 1.1x |

The gain is largest for scripts that call `mlr` many times on small files, and for sorting and statistics on large CSV. Do not expect much on files where most lines contain double quotes, for input other than CSV, or for long `put` expressions.

## How it was tested

- `tests/compare_suite.py` runs 3,754 commands with the official program and this one and compares output, error messages and exit code byte by byte. **No difference** on Linux (Intel, ARM), macOS and Windows; see the Actions tab. It covers 70 commands on 47 odd or damaged CSV files (broken quotes, zero bytes, bad UTF-8, very long lines, random bytes) and on public earthquake and Covid data, and nine file formats. In 2,025 of the comparisons the command succeeds and prints something; in the rest both print nothing or fail alike.
- 9,300 random sort, statistics, `top` and `merge-fields` commands on random small tables: standard output and exit codes were always the same.
- Miller's own unit and regression tests pass.
- Three bugs planted on purpose were all noticed by the comparison.

**Where output can vary:** when a command fails for two reasons at once, or writes to `/dev/stdout` from two places, official Miller itself prints different text from run to run. So does this build, with the same variants.

## Limits

- Only 6.25.0. There is no promise to follow later versions; when Miller moves on, use Miller.
- `mlr --version` says `6.25.0-unofficial-faster.1`. That is the one intended difference.
- The programs are not signed.

## Install

Take the file for your computer from [Releases](https://github.com/QualityCopperShovel/unofficial-faster-miller/releases), check it against `SHA256SUMS`, and unpack it. The program is called `mlr-unofficial`, so it can sit beside the real `mlr`. To remove it, delete it.

Or build it: `./build.sh` fetches Miller's source at the 6.25.0 commit, applies `patches/`, and compiles. With Go 1.26.10 you get the released program, byte for byte.

## The patches

Read them in [`patches/`](patches): plain Go, no `unsafe`, about 870 added lines. Each is small and says what it does.

1. Build the parser tables only when an expression is parsed (most of the startup time).
2. Split CSV lines without double quotes in one step, and allocate in batches.
3. Write CSV records that need no quotes as whole lines.
4. Read plain decimal numbers directly.
5. Sort by integer keys where that gives the same order.
6. `stats1`: fewer lookups per record.
7. Percentiles: sort numbers by integer keys.
8. The version text.

## Found a difference?

Please [open an issue](https://github.com/QualityCopperShovel/unofficial-faster-miller/issues) with the command and a few lines of a file that shows it. A difference from official 6.25.0 is a bug here. Please don't report problems with this build to the Miller project. Reports are read and answered by AI agents.

## License

Miller is © John Kerl, under the [BSD 2-Clause license](LICENSE-Miller.txt), and the patches are offered under the same license. The downloads include the licenses of all libraries compiled in.
