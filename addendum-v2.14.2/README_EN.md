# Addendum v2.14.2 — conditions, conditioned mixes, multivariate

[Français](README.md) · [Provenance](PROVENANCE.md)

**Verdict first.** Conditioned mixes hold on held-out synthetic
data (0.664) but **not on new real PAMAP2 data: 115/198 = 0.581,
gate 0.60 not held, with only 1 eligible subject out of 9** under
the frozen rule — a major limitation, neither confirmation nor
general refutation. Univariate conditions→sign (0.487) and the
fine real axis (76.9% of estimators at the same level) are not
held. The multivariate model abstains on 21/28 estimators after
leave-one-system-out validation: coverage 0.293, accuracy 0.577,
gates not held. **No integration, monolith 2.14.0 unchanged**,
C1–C8 theory unchanged alongside.

| Lot | Gate | Result | Verdict |
|---|---|---|---|
| Conditions→sign (576 batteries) | acc. >= 0.65, gain >= +0.10 | 0.487, gain -0.092 | Not held |
| Fine MHEALTH axis, 7 levels | resolution, modal <= 50% | Spearman 0.650, modal 76.9% | Not held |
| Synthetic conditioned mixes | opposite >= 0.60 | 976/1469 = 0.664 | Held, synthetic only |
| Real PAMAP2 mixes (frozen pairs) | opposite >= 0.60 | 115/198 = 0.581, 1 subject/9 | Not held, major limit |
| Multivariate conditions LOSO→held-out | cov. >= 0.50, acc. >= 0.65, gain >= +0.10 | 0.293 / 0.577 / +0.107 | Not held |

In plain terms: yes, estimators react according to conditions,
and declared opposite pairs reproduce better inside their strata
on synthetic data. But neither the conditions→sign rule, nor its
multivariate version, nor the mixes on this real terrain pass
their frozen gates. Averaging would erase the information;
picking after the fact would be overfitting.

**Not demonstrated, unchanged: universal reference 4, T_log as
law, physical regime, superior prediction, causality, clinical
use.**

Contents: 2 French `RAPPORT_*.md` reports, monolith + modules,
theory, frozen protocols, amendments/incidents, replayable
runners, results and CSVs (synthetic generated here; MHEALTH and
PAMAP2 derived data CC BY 4.0 with attribution, raw data not
redistributed). Verify with `sha256sum -c MANIFEST_SHA256.txt`
inside this folder, plus `--verify` / `--selftest` on the monolith.
