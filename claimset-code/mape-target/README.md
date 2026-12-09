# Code of the study mape-target

What forecast minimises MAPE? Proofs and numerical checks for outcomes of either sign, including outcomes that reach
zero. The study's lab record is on the branch `claimset/mape-target`.

- `proofs-mape.md`: the proofs of hypotheses H1 to H5 (plans PL1 to PL3).
- `check_mape.py`: their numerical checks, one part per plan (`python3 check_mape.py --part weighted|zero|ranking OUT_DIR`).

Requirements: `pip install -r requirements.txt` (Python 3.10+).
