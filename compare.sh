#!/bin/sh
# Run the official Miller 6.25.0 and this patched build on your own CSV file; compare output and time.
#   sh compare.sh yourfile.csv                          a few common commands
#   sh compare.sh yourfile.csv --icsv --ojson sort -f x   your own command (the file name is added)
# Both programs are downloaded to a temporary folder and checked against SHA-256 checksums.
# Your file stays on your computer. Nothing is installed.
set -eu
REPO=https://github.com/QualityCopperShovel/unofficial-faster-miller
VERSION=v6.25.0-unofficial.1
[ $# -ge 1 ] && [ -r "$1" ] || { echo "usage: sh compare.sh yourfile.csv [mlr arguments]" >&2; exit 2; }
file=$1; shift
case $(uname -s) in Linux) os=linux ;; Darwin) os=darwin ;; *) echo "only Linux and macOS here; on Windows use the .zip" >&2; exit 2 ;; esac
case $(uname -m) in x86_64|amd64) cpu=amd64 ;; aarch64|arm64) cpu=arm64 ;; *) echo "no build for $(uname -m)" >&2; exit 2 ;; esac
case $os-$cpu in
  linux-amd64)  sum=9ae4cf8c3746cbd3c34f80c95dae6c2e28c8d40136cfa089b30a167c0d0d0b04 ;;
  linux-arm64)  sum=6ef30f543fca1d7fa8b243b7117b8dcf38d8d5c412181287eddef4e967420cb9 ;;
  darwin-amd64) sum=c9bdfd0cf49686c2e2c2f0417aedc8dc4cf53d0339939a73505b8f02e201a306 ;;
  darwin-arm64) sum=5ca9e4f6da8dbc536b465f5e9bd5119598c025b5eae52b17a5d549bd7296a0bb ;;
esac
sha() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }
check() { [ "$(sha "$1")" = "$2" ] || { echo "checksum of $1 is wrong; stopping" >&2; exit 1; }; }
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; trap 'exit 1' INT TERM
echo "downloading both programs ..." >&2
curl -fsSL -o "$t/old.tgz" "https://github.com/johnkerl/miller/releases/download/v6.25.0/miller-6.25.0-$os-$cpu.tar.gz"
check "$t/old.tgz" $sum
new=mlr-unofficial-6.25.0-$os-$cpu.tar.gz
curl -fsSL -o "$t/new.tgz" "$REPO/releases/download/$VERSION/$new"
curl -fsSL -o "$t/SHA256SUMS" "$REPO/releases/download/$VERSION/SHA256SUMS"
check "$t/new.tgz" "$(grep " $new\$" "$t/SHA256SUMS" | cut -d' ' -f1)"
mkdir "$t/old" "$t/new"
tar xzf "$t/old.tgz" -C "$t/old" --strip-components 1
tar xzf "$t/new.tgz" -C "$t/new" --strip-components 1
mv "$t/new/mlr-unofficial" "$t/new/mlr"
now() { perl -MTime::HiRes=time -e 'printf "%.0f\n", time*1000' 2>/dev/null || echo "$(date +%s)000"; }
bad=0
one() { # one mlr-arguments... ; best of three, taking turns
  bo= bn=
  for i in 1 2 3; do for v in old new; do
    a=$(now); rc=0; "$t/$v/mlr" "$@" "$file" >"$t/$v.out" 2>"$t/$v.err" || rc=$?; b=$(( $(now) - a ))
    echo "$rc" >>"$t/$v.err"
    if [ $v = old ]; then [ -n "$bo" ] && [ "$bo" -le $b ] || bo=$b; else [ -n "$bn" ] && [ "$bn" -le $b ] || bn=$b; fi
  done; done
  if cmp -s "$t/old.out" "$t/new.out" && cmp -s "$t/old.err" "$t/new.err"; then same="same output"; else same="OUTPUT DIFFERS"; bad=1; fi
  printf '%7s ms %7s ms   %s   mlr %s\n' "$bo" "$bn" "$same" "$*"
}
echo "  official   patched"
if [ $# -gt 0 ]; then one "$@"; else
  col() { "$t/old/mlr" --icsv --ojson head -n 1 then put -q "for(k,v in \$*){if($1){print k;break}}" "$file" 2>/dev/null || true; }
  first=$(col true); num=$(col 'is_int(v)||is_float(v)')
  one --csv cat
  one --icsv --ojson cat
  if [ -n "$first" ]; then one --csv sort -f "$first"; fi
  if [ -n "$num" ]; then one --csv sort -nr "$num"; one --icsv --ojson stats1 -a count,mean,min,p50,max -f "$num"; fi
fi
if [ $bad = 1 ]; then
  echo "Please report this: $REPO/issues (the command, and a few lines of a file that shows it)"
  exit 1
fi
