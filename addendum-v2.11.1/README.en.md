# Addendum v2.11.1 — linear map, response/dynamics separation, parametric persistent-regime null

In plain terms: three ideas were tested under frozen protocols (rules
written before computing, held-out systems never seen during
calibration). All three **failed their frozen gates**. Nothing is
integrated: monolith 2.11.0 (16,006 lines, SHA-256
`364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`)
is intact and the C1–C8 theory is unchanged. Reference 4, T_log as a
law, regime and prediction remain undemonstrated.

1. **Linear / nonlinear / mixed map** — not held. Family vote on
   dynamics: balanced accuracy 0.351 (gate ≥ 0.60; chance 0.333).
   False "nonlinear/mixed" on linear dynamics: 84.6% (gate ≤ 25%).
   A nonlinear observed response is confused with the dynamics.
2. **Observed response / true dynamics separation** — not held.
   Declared response removed by rank Gaussianization: false
   "nonlinear/mixed" on linear dynamics with monotone response falls
   to 40.0% (different bench, direction only), but the family vote
   stays at 0.417 (gate ≥ 0.60, abstention counted as error). IAAFT
   after separation: AUC 0.830 (gate ≥ 0.70 met) — a discriminating
   null, not a three-class classifier.
3. **Parametric persistent-regime null** — not held. Markov-switching
   AR(1) fitted on the declared pre-period only: long-series power
   F 54.8% / C 46.2% (gate ≥ 50% for both), long false alarms 5.7%
   held, short false alarms 11.1% (F) / 13.3% (C) (gate ≤ 7.5%).

Contents: `rapports/` (three full reports, French), `checkpoints/`
(frozen protocols, runners, results, individual checkpoints and
per-lot SHA-256 manifests), `PROVENANCE.md`, `MANIFEST_SHA256.txt`
(verify with `sha256sum -c MANIFEST_SHA256.txt` inside this folder).
Repository: FindPrint/TLog-Universel-Propre, 29 December 2026,
following addendum v2.11.0. No monolith integration. MIT licence.
