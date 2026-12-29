# Addendum v2.14.1 — 29-estimator atlas, real pairs, calibrated order

[Français](README.md) · [Provenance](PROVENANCE.md)

**Verdict first.** The synthetic atlas opposite pairs (32/48 held)
**do not transfer** to new real MHEALTH data: 73/240 = 0.304 across
5 held-out subjects, gate 0.60 not held. Calibrated order holds at
its criterion (Spearman 1.0) but is degenerate: almost every
estimator reacts already at walking. **No integration, monolith
2.14.0 unchanged**, C1–C8 theory unchanged alongside.

| Lot | Gate | Result | Verdict |
|---|---|---|---|
| Synthetic 29 atlas (288 batteries) | pairs > 0.50; signs >= 0.70; order >= 0.50 | pairs 32/48 = 0.667; signs 35/51 = 0.686; order Spearman 0.096 | Pairs held, signs and order not held |
| Real MHEALTH pairs (5 held-out subjects) | concordance >= 0.60 | 73/240 = 0.304 | Not held, no integration |
| Calibrated order MHEALTH (cal. 1-5 -> held 6-10) | Spearman >= 0.50 | 1.0 over 26, onsets 23/26 at walking | Held at criterion, degenerate |

In plain terms: one estimator can fall while another rises and say
the same transition (atlas), but which estimators rise depends on
conditions: on real activity, LZ76, SampleEn, PermutationEntropy
and MaxLyapunov fall in all 5 held-out subjects while the synthetic
consensus had them rising. Averaging would erase this. The 5/5
concordant pairs named in the report are descriptive only, not a
recycled gate.

**Not demonstrated, unchanged: universal reference 4, T_log as law,
physical regime, superior prediction, causality, clinical use.**

Contents: 2 French `RAPPORT_*.md` reports, monolith + modules,
theory, frozen protocols, replayable runners, results and CSVs
(synthetic generated here; MHEALTH derived data CC BY 4.0 with
attribution, raw data not redistributed). Verify with
`sha256sum -c MANIFEST_SHA256.txt` inside this folder, plus
`--verify` / `--selftest` on the monolith.
