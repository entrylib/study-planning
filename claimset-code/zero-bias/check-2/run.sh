#!/bin/sh
# Reruns the independent checker's computations (check 2 of proofs.md, revision 2); each script prints its numbers.
set -e
cd "$(dirname "$0")"
for s in r8d_example.py lemmaD_table.py poisson_remark.py h16_boundary.py signs_check.py; do
  echo "=== $s"
  python3 -I "$s"
done
