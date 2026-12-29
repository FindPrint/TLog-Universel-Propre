# Addendum v2.11.3 — protocol v2.3 (A, B, C, D) + Lorenz embedding cap

In plain terms: four questions tested under a frozen protocol (rules and
success criteria written before any computation, 29 December 2026).
**One arm out of four held: B yes, A no, C no, D inconclusive.** The
plateau criterion certifies criticality on the 4D cube given 8,000
points, with no false criticality on the 3D and 5D cubes. Lengthening
the Lorenz series fixes nothing, the C4 null class separates but does
not calibrate, and the sine bias stays inconclusive under the frozen
criteria.

No integration: the 2.11.0 monolith (SHA-256
`364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`)
is intact and the C1–C8 theory is unchanged. Reference 4, T_log as a
law, regime and prediction remain **not demonstrated**. No PDAC
connection, no clinical conclusion.

## Lorenz embedding cap — not held

Full report (French): `rapports/RAPPORT_LORENZ_PLAFOND.md` (copy at root).
Same test as arm A, one declared change: embedding of **1,968 vectors,
fixed stride 10** instead of the 260-vector cap / stride ~77, fresh seeds
3000–3019, plateau criterion unchanged. Result: point plateau **1/20**
(seed 3003, d_plateau 1.760, bootstrap frequency 0.695 < 0.80),
**success 0/20** against ≥ 16/20; controls clean, **k = 0/60** false
regimes, IAAFT 95/95 no plateau. The embedding cap was not the lock;
no integration.

## v2.3 verdicts in numbers

Full report (French): `rapports/RAPPORT_PROTOCOLE_V23.md` (copy at root).

1. **Arm B — cubes, held.** At n = 8,000, 20 seeds per cube: cube4
   **criticality 20/20**, d_plateau 3.81–4.15, bootstrap frequencies
   0.96–1.00; cube3 **saturation 20/20** (d_plateau 2.91–3.04); cube5
   **0 criticality** (2 divergence, 16 indeterminate, 2 no plateau;
   d_plateau 4.64–4.92). Frozen criterion (criticality ≥ 16/20 cube4,
   0 criticality cube3/cube5): held. In the pilot at n = 2,000 the best
   cube4 frequency was 0.785: the pilot failure was a sample-size
   effect, not a logic flaw. This validates the plateau criterion on
   its central positive case, in this exact configuration; it does not
   demonstrate a universal d_ref = 4 or T_log.
2. **Arm A — long Lorenz, failed.** Plateau 2/20 seeds at n = 8,000,
   **0/20 at n = 20,000**; success 0/20 at both sizes (frozen criterion
   ≥ 16/20 at n = 20,000). Long null controls clean: **k = 0 false
   regimes out of 120** null cells (white noise, AR 0.5/0.9,
   n = 8,000/20,000); Lorenz IAAFT surrogates 100% no plateau. Frozen
   reading: the D2 estimator in this configuration (embedding capped
   at 260 vectors, stride growing with n) does not saturate on Lorenz;
   more raw points stretch the stride without adding vectors. This
   does not show Lorenz lacks a finite dimension (≈ 2.05).
3. **Arm C — d_null / C4, failed (2 of 4 tests).** Separation held
   (two-sided AUC 1.000 on fresh seeds) and non-circularity held
   (static audit: no band, no d_ref in the path); invariance failed
   (slope +0.036/doubling, 95% CI [+0.027, +0.045] excludes 0) and
   calibration failed (C4 coherence weighting: MAE 0.592 vs 0.171 for
   the median, −246%). d_null separates but is not validated as a
   decision counterweight; C4 remains a descriptive witness. T_log
   still not demonstrated.
4. **Arm D — sine bias, inconclusive.** Mean bias d_plateau − 1.0 of
   **+0.13 to +0.23** across periods 37, 50, 61 outside the peak, with
   a specific period-50 × n = 2,000 peak at +0.34 that falls back at
   n = 8,000 (+0.196); 20/20 plateaus everywhere. Neither the
   commensurability artefact nor a simple growing estimator bias is
   demonstrated under the frozen criteria. Sine d_plateau must not be
   read as an absolute measure without calibration; the saturation
   regime is not threatened.

## Contents and reproduction

- `rapports/RAPPORT_PROTOCOLE_V23.md` and root copy
  `RAPPORT_PROTOCOLE_V23.md`: full report, verdicts, limits.
- `checkpoints/protocole_v23/`: frozen protocol
  (`PROTOCOLE_GELE_V23.md`, SHA-256 `955778d1...`), erratum frozen
  before the first cell (`ERRATUM_GELE_V23.md`), `GEL_SHA256.txt`,
  runner `run_v23.py`, analysis `analyse_v23.py`, C kernel
  `cube_hist.c`, `resultats.json`, text logs `run_w0.log` /
  `run_w1.log`, batch `MANIFEST_SHA256.txt`, and `checkpoints/`:
  **655 individual checkpoints** (one JSON per cell, seed and SHA-256
  of the series/cloud). Data 100% synthetic, truth by construction.
- `checkpoints/lorenz_plafond/`: frozen protocol
  (`PROTOCOLE_GELE_LORENZ_PLAFOND.md`, SHA-256 `082aab5f...`),
  `GEL_SHA256.txt`, runner, analysis, C kernel `slope_fast.c`,
  `resultats.json`, batch manifest, and `checkpoints/`:
  **85 individual checkpoints**. Replay: build
  `gcc -O3 -shared -fPIC -o slope_fast.so slope_fast.c -lm`, then
  `python3 run_lorenz_plafond.py --concordance`, two workers
  `--worker 0/1 --nworkers 2`, `python3 analyse_lorenz_plafond.py`
  (adapt the runner's absolute paths locally).
- `PROVENANCE.md`: source, data nature, how each value was produced,
  hashes, exclusions, what is missing.
- `MANIFEST_SHA256.txt`: SHA-256 of every file in this addendum
  (except itself). Verify: `sha256sum -c MANIFEST_SHA256.txt`.
- Replay: build the kernel
  `gcc -O3 -shared -fPIC -o cube_hist.so cube_hist.c`, then
  `python3 run_v23.py --concordance`, two workers
  `--worker 0/1 --nworkers 2` (resumable), `python3 analyse_v23.py`.
  The frozen runner contains absolute paths from the original machine
  (see erratum): adapt them locally before replay, without modifying
  the published frozen file. Delivered checkpoints are those of the
  published run, not a regeneration.

French README: `README.md`. License: MIT (see repository).
Repository: FindPrint/TLog-Universel-Propre, addendum of 29 December
2026, after addendum v2.11.2. No integration into the monolith.
