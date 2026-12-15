#!/bin/sh
# Reruns the independent checker's computations (check 4 of proofs.md revision 7: Results 1.1, 1.3, 1.4, 1.5, 1.10,
# Section 2's penalised forms and the reorganisation); each script prints its numbers. About 30 seconds.
# crossrefs.py reads the current proofs.md and the lab record (claimset/zero-bias/lab, the record's worktree).
set -e
cd "$(dirname "$0")"
for s in check_numbers.py deadzone_stress.py lipschitz_terms.py counterexamples.py testset.py crossrefs.py; do
  echo "=== $s"
  python3 -I "$s"
done
