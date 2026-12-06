#!/usr/bin/env bash
# tqdm redraws its progress bar with carriage returns, so the raw tee'd logs are
# ~380 KB of overwritten frames each.  This keeps only the final state of every
# line, which is what you actually want to read and commit.
set -euo pipefail
mkdir -p results/raw
for f in results/*.txt; do
  [ -e "$f" ] || continue
  case "$f" in *.clean.txt) continue;; esac
  cp "$f" "results/raw/$(basename "$f")"
  sed 's/.*\r//' "$f" > "${f%.txt}.clean.txt"
  echo "$(basename "$f"): $(du -h "$f" | cut -f1) -> $(du -h "${f%.txt}.clean.txt" | cut -f1)"
done
echo
echo "raw copies in results/raw/ (gitignored); commit the .clean.txt files"
