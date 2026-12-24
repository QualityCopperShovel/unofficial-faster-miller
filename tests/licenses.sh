#!/bin/sh
# Print the license of every Go module compiled into the program, and of Go itself. Run inside miller-src.
set -eu
echo "This program contains the following software, under the licenses given."
r=$(go env GOROOT); printf '\n==== The Go programming language and its standard library\n\n'; cat "$r/LICENSE"
go list -deps -f '{{with .Module}}{{if .Version}}{{.Path}}|{{.Version}}|{{.Dir}}{{end}}{{end}}' ./cmd/mlr | sort -u | while IFS='|' read -r p v d; do
  printf '\n==== %s %s\n\n' "$p" "$v"
  found=0
  for f in "$d"/LICENSE* "$d"/LICENCE* "$d"/COPYING* "$d"/NOTICE* "$d"/PATENTS*; do [ -f "$f" ] && { cat "$f"; echo; found=1; }; done
  [ $found = 1 ] || echo "NO LICENSE FILE FOUND"
done
