#!/bin/sh
# Reruns the independent checker's computations (check 1 of proofs.md); each script prints its numbers.
set -e
cd "$(dirname "$0")"
for s in h1_msmape.py signs.py h13.py h18.py h19.py cv.py; do
  echo "=== $s"
  python3 -I "$s"
done
