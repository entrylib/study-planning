# Code of the study mape-target

What forecast minimises MAPE? Proofs and numerical checks for outcomes of either sign, including outcomes that reach
zero. The study's lab record is on the branch `claimset/mape-target`.

- `proofs-mape.md`: the proofs of hypotheses H1 to H5 (plans PL1 to PL3) and H6, H7 (plan PL4).
- `check_mape.py`: the numerical checks of H1 to H5, one part per plan (`python3 check_mape.py --part weighted|zero|ranking OUT_DIR`).
- `mape_sim.py`: the simulations of plans PL4 (numerical checks of H6 and H7) and PL5 (the target and the precision of
  the test-set MAPE minimiser by coefficient of variation): `python3 mape_sim.py OUT_DIR`; `plot_mape.py OUT_DIR`: their
  figures.
- `test_mape_sim.py`: checks of `mape_sim.py` against exact results (`python3 -m unittest test_mape_sim`).

Requirements: `pip install -r requirements.txt` (Python 3.10+).
