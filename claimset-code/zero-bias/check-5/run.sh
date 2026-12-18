#!/bin/sh
# Reruns the independent checker's computations (check 5 of proofs.md revision 12: msMAPE with negative actuals);
# each script prints its numbers and ends with ALL CHECKS PASSED. About one minute.
set -e
cd "$(dirname "$0")"
for s in c1_lemmaD_symbolic.py c2_section0_lemmaA.py c3_result_1_4.py c4_results_1_6_1_8_1_9.py \
         c5_result_2_7_summary.py c6_lemmaE.py; do
  echo "=== $s"
  python3 -I "$s"
done
