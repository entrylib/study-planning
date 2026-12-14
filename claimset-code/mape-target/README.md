# Code of the study mape-target

What forecast minimises MAPE? Proofs and numerical checks for outcomes of either sign, including outcomes that reach
zero. The study's lab record is on the branch `claimset/mape-target`.

- `proofs-mape.md`: the proofs of hypotheses H1 to H5 (plans PL1 to PL3), H6, H7 (plan PL4) and H16, H17 (plan PL6).
- `check_mape.py`: the numerical checks of H1 to H5, H16 and H17, one part per plan (`python3 check_mape.py --part weighted|zero|ranking|extend OUT_DIR`).
- `mape_sim.py`: the simulations of plans PL4 (numerical checks of H6 and H7) and PL5 (the target and the precision of
  the test-set MAPE minimiser by coefficient of variation): `python3 mape_sim.py OUT_DIR`; `plot_mape.py OUT_DIR`: their
  figures.
- `plot_extend.py EXTEND_RUN OUT_DIR`: the figures of the numerical checks of H16 and H17 (`check_mape.py --part extend`).
- `test_mape_sim.py`: checks of `mape_sim.py` against exact results (`python3 -m unittest test_mape_sim`).

Requirements: `pip install -r requirements.txt` (Python 3.10+).
