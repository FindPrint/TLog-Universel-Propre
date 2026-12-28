# TLog — clean universal instrument (workshop, 27–28 December 2026)

**Verdict first.** This prepared repository holds a domain-agnostic
analysis instrument for series and fluxes that refuses cleanly when
conditions are not met. The software is proven as software (self-tests,
equivalences, regeneration). The science — a universal reference 4,
`T_log` as a law, a demonstrated regime, prediction — remains
**not demonstrated**, and the instrument says so in its own outputs
(`verdict_regime = None`, `prediction = NON_DEMONTREE`).

## Read in order
1. `BILAN_COMPLET.md` (French) — one simple page, then full detail:
   demonstrated / failed / open.
2. `PROVENANCE.md` — sources, row nature, licences, what is missing.
3. `docs/REPRODUCTION.md` — clean-copy start, numbered tests.
4. `rapports/` — 67 campaign reports (failures included, same level).
5. `protocoles/` — protocols frozen before results.
6. `resultats/` — aggregated results and per-campaign manifests.
7. `figures/` — micro / meso / macro figures (human reading, not proof).

## Quick start
```bash
python3 code/TLog_Universel_Propre.py --verify
python3 code/TLog_Universel_Propre.py --capabilities
python3 code/TLog_Universel_Propre.py --selftest   # ~90 s, expect 23/23
python3 code/TLog_Universel_Propre.py --theory
```
Dependencies: Python 3.12, numpy, scipy (`requirements.txt`).
Version `2.10.0-universel-propre-multi-references`, 15,743 lines,
SHA-256 `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`.

Excluded on purpose: per-sample PDAC data and per-cohort outputs (no
licence/consent review for public release), raw bulk checkpoints
(Release zip only), restricted raw data (e.g. SILSO CC BY-NC) — sources
and attributions are named in `PROVENANCE.md`, never relicensed as MIT.

Code and original texts: MIT (`LICENSE`).
Author: Zackary Drasse-Ménard, ORCID 0009-0001-0166-6264 (`CITATION.cff`).
