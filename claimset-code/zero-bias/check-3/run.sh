#!/bin/sh
# Reruns the independent checker's computations (check 3 of proofs.md, focused on H1, H14, H16, H17 and H33); each script prints its numbers.
set -e
cd "$(dirname "$0")"
for s in h14_h16_paths.py r7_boundary.py h17_pctbias.py h33_grid.py h1_mape_negative.py; do
  echo "=== $s"
  python3 -I "$s"
done
