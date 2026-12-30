# Addendum v2.14.4 — local mix calibration, WISDM confirmation

**Verdict.** WISDM 25/26: eligibility held (calibration
23/25, held-out 26/26, before any mix), strong opposite-sign
proportion on new subjects (10,226/12,212 = 0.837, per
subject 0.704 to 0.914), but gain against unstratified
+0.019, below the frozen +0.03 gate. **Confirmation not
held under the frozen protocol, no integration, monolith
2.14.0 unchanged** (`d74a705b...`, 17,184 lines), C1-C8
theory unchanged, included here. After MotionSense (0.829,
gain +0.056), strong local reproduction repeats in a second
named domain; the added value of stratum conditioning is
not confirmed here. Reference 4, T_log as a law, regime,
prediction, causality, clinical use: not demonstrated.

## Contents
- `RAPPORT_CALIBRATION_LOCALE_WISDM.md` — verdict, numbers,
  limits (French).
- `checkpoints/calibration_locale_wisdm/` — protocol frozen
  before download, provenance, runner, eligibility metadata,
  records (2,352 batteries), cells, results, original
  manifest.
- `monolith/` — unchanged monolith 2.14.0 + source modules.
- `theorie/` — unchanged C1-C8 theory.
- `PROVENANCE.md`, `MANIFEST_SHA256.txt` (verify with
  `sha256sum -c MANIFEST_SHA256.txt` in this folder).

## Reproduce
```bash
python3 monolith/TLog_Universel_Propre.py --verify
python3 monolith/TLog_Universel_Propre.py --selftest
```
The checkpoint runner re-downloads WISDM from the official
UCI source (DOI 10.24432/C5HK59, CC BY 4.0, raw data not
redistributed here) and regenerates records/results.
