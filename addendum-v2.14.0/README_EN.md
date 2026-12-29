# Addendum v2.14.0 — mandatory confounder guard

[Français](README.md) · [Provenance](PROVENANCE.md)

**Verdict first.** The opt-in `--apport-structure` route of monolith
**2.14.0** (17,184 lines, SHA-256
`d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
selftest 26/26) now requires declared confounders — or an explicit
no-known-confounder declaration — reports gains without and with
confounders side by side, and judges the gate on the **with** gain.
Unchanged C1–C8 theory ships alongside (`theorie/`, SHA `60717262…`).

| Lot | Gate / reading | Held-out result | Verdict |
|---|---|---|---|
| WISDM activity (17 subjects) | gain > 0.03, no confounders declared (demographics not provided) | +0.083015, subject CI95 [−0.026481; +0.198042] | Held at frozen criterion, wide uncertainty |
| PTB-XL age (declared sensitivity, 1,031 patients) | no recycled gate | age-adjusted gain +0.008921 vs +0.033580, CI95 includes 0 | Much weakened, not demonstrated beyond age |
| BNCI lateralization (9 new subjects) | pooled gain > 0.03 | +0.039310, within-group null p = 0.33, 4/9 subjects | Pooled held narrowly, weak per subject, no integration |
| Parkinsons Telemonitoring (14 subjects) | gain with age/sex/time > 0.03 | +0.010450 (without −0.021738) | Not held |
| Multi-sensor 67 subjects (22 held out) | gain with age/sex/height/weight > 0.03 | +0.000503 (without −0.004984), CI95 [−0.000009; +0.001095] | Not held |

In plain terms: structure sometimes adds beyond amplitude (EmoDB,
unadjusted PTB-XL, WISDM, each in its named scope), but once declared
confounders are included, the frozen > 0.03 gate is held on neither
confounder terrain tested so far. The secondary direct-traits model
can carry information (multi-sensor +0.046786); it is never the gate.

**Not demonstrated, unchanged: universal reference 4, T_log as law,
physical regime, superior prediction, causality, clinical use.**
No diagnosis. Negative results kept at the same level.

Contents: 5 `RAPPORT_*.md` reports (French), monolith + modules,
theory, frozen protocols, replayable runners, results and derived
CSVs where licences allow. BNCI (CC BY-ND 4.0): aggregates only, no
row-level derived data redistributed. Verify with
`sha256sum -c MANIFEST_SHA256.txt` inside this folder, plus
`--verify` / `--selftest` on the monolith.
