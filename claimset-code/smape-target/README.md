# Code of the study smape-target

Which point forecast minimises expected sMAPE, and why; where sMAPE and MAE both target the median, which one's minimiser
varies less; and how expected sMAPE flattens as the spread of the outcomes grows. The study's lab record is on the branch
`claimset/smape-target`; its hypotheses are formal results (proved in the study's proof document) whose predictions these
scripts compute exactly and check on simulated test sets.

- `dists.py`: the outcome distributions, each with a sampler, the density of ln y and which moments are finite.
- `theory.py`: what the derivations predict, computed from each distribution by quadrature (never from a sample):
  expected scores, every local minimum of expected sMAPE, the one-step formula, the zero threshold, the large-spread
  approximation, the large-sample variances.
- `measures.py`: the measures, scoring many fixed forecasts on one test set at once.
- `minimiser.py`: the exact sMAPE minimiser of a test set (always one of its outcomes).
- `targets.py` (plan PL1), `efficiency.py` (PL2), `flatness.py` (PL3): the simulations; `plot_*.py`: their figures.
- `cv_target.py`: the target of actuals $\mu(1 + cZ)$ against the coefficient of variation $c$ for normal, Laplace and
  uniform $Z$ (part `exact`: the roots of the equation against direct minimisation; part `simulate`: test-set minimisers
  and a first figure); `plot_cv_target.py`: the figure of PL25, redrawn from that run's `cv_target_simulate.csv`;
  `proofs-cv.md`: the proofs of its two results, before they join the proof document.
- `zb_check.py`: the numerical checks of H57 (one-sided derivatives of expected sMAPE and msMAPE, atoms included) and
  H58 (how far msMAPE can be from sMAPE); `proofs-zb.md`: their proofs, before they join the proof document.
- `test_smape.py`, `test_cv_target.py`: checks against exact results (`python3 -m unittest test_smape test_cv_target`).

Requirements: `pip install -r requirements.txt` (Python 3.10+).
