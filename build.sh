#!/bin/sh
# Build the patched Miller: fetch the pinned version, check it, apply patches/, compile.
# Needs git and Go; with Go 1.26.10 the program is byte for byte the released one. Usage: ./build.sh [output-file]   (GOOS/GOARCH are honored)
set -eu
TAG=v6.25.0 COMMIT=be73dcd88b96976f06c21e2a2cd9c0f74b653bd5
here=$(cd "$(dirname "$0")" && pwd)
out=${1:-mlr-unofficial}
case $out in /*|?:*) ;; *) out=$PWD/$out ;; esac
src=$here/miller-src
[ -d "$src" ] || git -c advice.detachedHead=false clone -q --depth 1 --branch "$TAG" https://github.com/johnkerl/miller "$src"
cd "$src"
git checkout -q -f "$COMMIT"
git clean -q -fd
git apply --whitespace=nowarn "$here"/patches/*.patch
CGO_ENABLED=0 go build -trimpath -buildvcs=false -ldflags '-s -w' -o "$out" ./cmd/mlr
echo "built $out"
