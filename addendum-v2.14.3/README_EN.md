# Addendum v2.14.3 — eligibility, local calibration, second domain

**Verdict.** MotionSense: eligibility held 12/12 and 12/12,
local mix calibration held strongly on new subjects
(3,831/4,620 = 0.829, gain +0.056), frozen synthetic mixes not
held (0.539), abstention gain not held (+0.024). Second domain
USC-HAD: eligibility not held (calibration 0/7, reserved 6/7,
running trials too short for the frozen windows), no mix
computed. **No integration, monolith 2.14.0 unchanged**
(`d74a705b...`, 17,184 lines), C1-C8 theory unchanged and
included here. Local calibration remains a single named-domain
result, unconfirmed on a second domain. Reference 4, T_log as
law, regime, prediction, causality, clinical claims: not
demonstrated.

## Contents
- Two reports (French), frozen protocols, amendments,
  provenance, runners, records/cells (MotionSense),
  eligibility metadata (USC-HAD), results, original manifests.
- `monolith/` unchanged 2.14.0 + source modules; `theorie/`
  unchanged C1-C8 theory.
- Verify: `sha256sum -c MANIFEST_SHA256.txt` in this folder;
  `python3 monolith/TLog_Universel_Propre.py --verify` and
  `--selftest`. Checkpoint runners re-download third-party
  data from official sources; raw data is not redistributed.
