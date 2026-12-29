# Addendum v2.13.0 — three gates, PTB-XL confirmation, apport-structure route

**Verdict first.** The "amplitude + structure residual" construction
holds at its frozen criterion on a second domain with many held-out
groups (PTB-XL, out-of-sample gain **+0.033580 > 0.03**, 1,031 held-out
patients), narrowly: the patient-bootstrap interval [+0.0165, +0.0514]
includes gains below the gate. A generic opt-in route
`--apport-structure --enable-apport-structure` therefore enters monolith
**2.13.0** as a guarded evaluation instrument. **Universal reference 4,
`T_log` as a law, regime and prediction remain undemonstrated. No
clinical claim.**

| Gate | Held-out gain | Held-out groups | Honest bound |
|---|---|---|---|
| EmoDB contribution | +0.220648 (AUC 0.727 → 0.948) | 4 actors | Acted emotions, no out-of-corpus generalization; structure alone 0.948 |
| EEGMMIDB lateralization | +0.065078 (AUC 0.562) | 20 new subjects | Modest, heterogeneous (primary < 0.50 in 6/20) |
| Synthetic weak amplitude | +0.5 (AUC 0.5 → 1.0) | 40 simulated subjects | Declared favorable construction, too easy, no real generalization |
| PTB-XL confirmation | **+0.033580** (AUC 0.682 → 0.716) | **1,031 patients** | Pure MI/NORM contrast, lead II 100 Hz, age/sex unadjusted, CI includes < 0.03 |

Reports are in French (`RAPPORT_*.md`), each opening in plain language,
then numbers, frozen protocol, provenance and limits. Earlier failures
(RAVDESS −0.135, EEGMMIDB structure −0.009, Boston +0.022, Siena −0.040,
UCI HAR +0.001) remain published in previous addenda at the same level.

Monolith 2.13.0: `monolith/TLog_Universel_Propre.py`, 17,005 lines,
SHA-256 `5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56`,
`--verify` PROPRE_VERIFIE, `--selftest` 26/26. The new route requires a
declared baseline, declared traits, calibration-only directions and
residualization, out-of-sample AUC gain against the baseline, a declared
group, refuses group leakage and missing opt-in/baseline/group, and
always reports `verdict_regime = None`, `prediction = NON_DEMONTREE`.
Modular sources in `monolith/modules_propre/`; unchanged C1–C8 theory in
`theorie/`.

Licences: original code/text MIT. EmoDB licence uncertain — **no raw or
row-level derived EmoDB data redistributed** (aggregates, protocol,
runner only; re-download from source and check the licence before any
use). EEGMMIDB derived traits under ODC-By 1.0 (Schalk 2009,
DOI 10.13026/C28G6P). PTB-XL derived traits under CC BY 4.0 (Wagner et
al., DOI 10.13026/kfzx-aw45); metadata and raw `.hea`/`.dat` not
redistributed (hashed, re-downloadable via `runner.py`). See
`PROVENANCE.md` and `MANIFEST_SHA256.txt` (verify from this folder with
`sha256sum -c MANIFEST_SHA256.txt`).
