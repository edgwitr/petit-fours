#!/bin/sh
# Copy unmodified EEL sources into the installed Effects tree for REAPER.
set -eu
cd "$(dirname "$0")"
fx=../../Effects
case "${1:-}" in
  ''|--clean) ;;
  *) echo "Usage: sh lab.sh [--clean]" >&2; exit 2 ;;
esac
for file in *.jsfx.in *.jsfx-inc; do
  case "$file" in
    *.jsfx.in) dest="$fx/lab-${file%.jsfx.in}-check.jsfx" ;;
    *) dest="$fx/$file" ;;
  esac
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ -L "$dest" ] || ! cmp -s "$file" "$dest"; then
      echo "Refusing to replace $dest" >&2
      exit 1
    fi
    if [ "${1:-}" = --clean ]; then rm "$dest"; fi
  elif [ "${1:-}" != --clean ]; then
    cp "$file" "$dest"
  fi
done
if [ "${1:-}" != --clean ]; then
  dir=$(mktemp -d "${TMPDIR:-/tmp}/recipe-lab.XXXXXX")
  cp RecipeLab.RPP.in "$dir/RecipeLab.RPP"
  cp Slots.RPP.in "$dir/Slots.RPP"
  echo "$dir/RecipeLab.RPP"
  echo "$dir/Slots.RPP"
fi
