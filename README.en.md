# TLog — clean universal instrument

[Français](README.md) · [Limitations](#limitations--read-first) · [Quick start](#quick-start-clean-copy) · [Addenda map](#addenda-map) · [Reproduce](docs/REPRODUCTION.md) · [Provenance](PROVENANCE.md) · [Cite](CITATION.cff)

**Verdict first.** A domain-agnostic instrument for analysing series and streams, organised around classes C1–C8 of Zackary Drasse-Ménard's TLog theory. The software is verified as software (seal, self-tests, regeneration from modules, equivalences). **The science is not demonstrated as a law**: a universal reference 4, `T_log` as a universal law, a demonstrated physical regime and superior prediction remain **not demonstrated**. The instrument states this in its outputs (`verdict_regime = None`, `prediction = NON_DEMONTREE`) and refuses or abstains when declared conditions are missing.

Current monolith: **2.16.2** (addendum v2.16.2: TLog theorem opt-in declared --R, prediction gain +0.0022 not held, flow saturation identifiable permutation not held; monolith in addendum-v2.16.2/monolith/). Previous: **2.15.0** (`2.15.0-universel-propre-mixes-locaux`), 17,526 lines, SHA-256 `4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be`, at `addendum-v2.15.1/monolith/TLog_Universel_Propre.py` (addendum v2.15.5: future selection rule held on new NYC 311 complaints terrain, 21/344 selections, reproduction 0.854167, gain +0.046122, candidate only, no integration, no retroactivity; NDBC wind not evaluable; unchanged monolith shipped in addendum-v2.15.1). New in 2.15.0: opt-in `--mixes-locaux` route (named domain and disjoint calibration required, reproduction gain-not-guaranteed / conditioning gain-required claims kept separate, refusal without calibration). Justified by two frozen protocols: client electricity load 0.868 gain +0.065 full gate held, no→yes speech 0.873 reproduction held; Beijing air not evaluable; no w option integrated. Root `code/` is the historical 2.10.0 from the initial deposit; do not confuse it with the current version. The unchanged C1–C8 theory accompanies each addendum.

## Limitations — read first
- **Not a diagnostic, not a medical device, not certified.** No clinical conclusion may be drawn from biological examples.
- **Not a proof of TLog.** A SHA-256 proves byte integrity, not scientific correctness. A self-test proves a software contract, not a physical law.
- **Universal = same procedure everywhere**, not same reference everywhere: declare conditions when known, calibrate out-of-sample when not, refuse otherwise. No domain is hard-coded; no reference 4 is fixed.
- **Analysis, not prediction.** Thresholds are zones with possible definition bias, never precise points without an instability zone.
- **Third-party data are not relicensed.** MIT covers this repository's code and original texts. Cited datasets keep their own licences (see [PROVENANCE.md](PROVENANCE.md)); some raw files are excluded and only hashed/named.
- Negative results are kept at the same level as positive ones. A failure falsifies the precise reading tested, not automatically the whole theory — and a local success does not demonstrate it.

## Quick start (clean copy)
Requires Python 3.12, `numpy>=1.26`, `scipy>=1.11` (see `requirements.txt`). No network, account or personal data needed for these commands.
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --verify
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --capabilities
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --doctor
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --selftest
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --theory
```
Expected outputs, troubleshooting and a minimal CSV example: [docs/REPRODUCTION.md](docs/REPRODUCTION.md) and [examples/README.md](examples/README.md). If output differs, first compare version, SHA-256 and Python/numpy/scipy (`--doctor`), then open an issue with those four items — never with sensitive data.

## How to read this repository (15 minutes)
1. This page, limitations included. 2. [docs/GLOSSAIRE.md](docs/GLOSSAIRE.md) (French glossary; terms defined). 3. [BILAN_COMPLET.md](BILAN_COMPLET.md) (state at 28 Dec, historical). 4. The most recent addendum below. 5. [PROVENANCE.md](PROVENANCE.md) before reusing any data or number.

## Addenda map
| Version | Content | Honest verdict |
|---|---|---|
| v2.10.0 | Initial deposit, multi-references | Real data not demonstrated |
| v2.10.1 | Derived streams, effective guard, dependence nulls | Not held as verdicts |
| v2.11.0 | Descriptive rank direction, opt-in | Strong/clean systems only |
| v2.11.1 | Linear map, separation, parametric null | Not held |
| v2.11.2 | Observability, Bonn 14/16, bell, confrontation | Bonn named domain; rest not held |
| v2.11.3 | Protocol v2.3, Lorenz ceiling | Cube4 held; Lorenz not |
| v2.11.4 | Bio rotation + external cohort | Not held, no clinical claim |
| v2.12.0 | Three transversal guards + real + audit | Guards held; real gain not held; audit 18/18 |
| v2.12.1 | Hard real data, structure transversal, consolidation | Hard real RAVDESS gain −0.135 not held; structure transversal EEGMMIDB gain −0.009 not held; external-reader consolidation |
| v2.13.0 | Three gates + PTB-XL confirmation + opt-in apport-structure route | EmoDB gain +0.221 (4 held-out actors); lateralization +0.065; synthetic weak-amplitude held (too easy); PTB-XL gain +0.0336 > 0.03 held narrowly, 1,031 held-out patients, no clinical claim |
| v2.14.0 | Mandatory confounder guard + WISDM, PTB-XL age, BNCI lateralization, Parkinsons, multi-sensor | WISDM gain +0.083 held (CI includes 0); PTB-XL age-adjusted gain +0.009; BNCI lateralization pooled +0.039, weak per subject; with-confounder gains Parkinsons +0.010 and multi-sensor +0.0005 not held; no clinical claim |
| v2.14.1 | 29-estimator reaction atlas + opposite pairs on new real data + calibrated order | Synthetic atlas: opposite pairs 32/48 held, signs 35/51, order Spearman 0.096 not held; real MHEALTH (5 held-out subjects): pairs 73/240 = 0.304 not held, calibrated order Spearman 1.0 but degenerate (onsets almost all at walking); no integration, monolith 2.14.0 unchanged |
| v2.14.2 | Conditions→sign, fine axis, conditioned mixes + real mixes, multivariate | Synthetic mixes 0.664 held; conditions→sign 0.487 and fine axis 76.9% same level not held; real PAMAP2 mixes 0.581 not held (1 eligible subject/9); multivariate coverage 0.293, accuracy 0.577 not held; no integration, monolith 2.14.0 unchanged |
| v2.14.3 | Eligibility, local mix calibration MotionSense + second domain USC-HAD | MotionSense: eligibility 12/12 and 12/12, local calibration 0.829 held on new subjects, frozen mixes 0.539 and abstention gain +0.024 not held; USC-HAD: eligibility calibration 0/7, reserved 6/7, no mix computed; no integration, monolith 2.14.0 unchanged |
| v2.14.4 | Local mix calibration, WISDM 25/26 confirmation | Eligibility held 23/25 and 26/26; proportion 0.837 on new subjects, gain vs unstratified +0.019 below frozen +0.03 gate, confirmation not held; no integration, monolith 2.14.0 unchanged |
| v2.15.0 | Local mixes other nature + reproduction + w options, mixes-locaux opt-in route | Electricity 0.868 gain +0.065 full gate held (40 held-out clients); Beijing air eligibility 0/6 and 0/6 not evaluable; speech 0.873 reproduction held (40 held-out speakers), descriptive gain +0.071; w weightings and T_log(w) not held, w_i invariance exact but real ambiguity 0, no w integration; monolith 2.15.0, selftest 27/27 |
| v2.15.1 | New-domain confirmation + d(w) observability | WA hydrology 33/40 and 30/40 not evaluable; d(w) gate A 2–3/5 not held, abstention 4/4, fBm not observable; Minnesota weather 0/40 and 0/40 not evaluable; Binance crypto reproduction 0.902351, gain +0.004107 below +0.03 gate not held; no integration, monolith 2.15.0 unchanged |
| v2.15.2 | Local calibration review + low-ceiling Capital Bikeshare terrain | Local reproduction strong and repeated, gain held only on MotionSense and electricity; bikeshare 2019→2020 reproduction 0.848120 and gain +0.034497 held, 19 selections against ≥ 20, full gate not held; no integration, monolith 2.15.0 unchanged |
| v2.15.3 | BTS airports periodicity terrain 2019→2020 | Periodicity L/M hubs median 0.32–0.34 against nonhubs 0.10–0.12; eligibility 34/40 and 37/40, reproduction 0.867616 and gain +0.045357 held, 15 selections against ≥ 20, full gate not held; no integration, monolith 2.15.0 unchanged |
| v2.15.4 | Selections question: why so few pairs pass in calibration | Count = opposed-proportion tail + differing frozen N_min (20/40/60) + dead strata + count noise, not reproduction quality (0.83–0.90 everywhere); MotionSense 111 → 20 at common N_min 60; q95 bikeshare 0.688, airports 0.681 against WISDM 0.944; no gate moved, no terrain recycled, no integration, monolith 2.15.0 unchanged |
| v2.15.5 | Future selection rule, new terrains NDBC wind and NYC 311 complaints | Frozen rule common N_min 60, selections ≥ 3% of candidates and ≥ 10, reproduction ≥ 0.60, gain ≥ +0.03; NDBC eligibility 23/40 and 16/40 not evaluable; NYC 311 21/344 = 6.10%, reproduction 0.854167, off-stratum 0.808045, gain +0.046122, held, old ≥ 20 rule also held descriptively, terrain does not separate the gates; candidate only, no integration, no retroactivity, monolith 2.15.0 unchanged |
| v2.16.2 | TLog theorem opt-in + no-ceiling prediction + bounded flow observable | Guarded route selftest 28/28; prediction gain +0.0022 not held; saturation a CI95 [0.429;2.097], R2_B 0.890, permutation p=0.167 not held by design; R≠4 |
| v2.16.3 | Two remaining tracks: attainable D permutation + coupling prediction | Permutation p=0.002 held, u saturation not identifiable gates 4/5, descriptive v 5/5 candidate only; prediction gain +0.3998 formal but carried by cross-correlation alone 0.9257, tension without crosscorr 0.4386; no integration, monolith 2.16.2 unchanged |
| v2.16.4 | Three follow-ups: primary v constant L + strong-baseline prediction | Primary v gates 5/5 held simulated Ising L=12: R2_B 0.941, p=0.002, a CI95 [0.217;0.881], learned R 2.362≠4; prediction baseline sees coupling AUC 0.870208, +tension 0.869883 gain −0.000325 not held; no integration, monolith 2.16.2 unchanged |

Each addendum contains README, PROVENANCE, reports, frozen protocols, runners, results/checkpoints and `MANIFEST_SHA256.txt` where applicable. GitHub Releases carry the complete zip and its SHA-256.

## Theory on one page
C1 confinement · C2 saturation-roughness · C3 criticality-transition · C4 criticality-slowing · C5 dynamics-complexity · C6 chaos · C7 simple nulls · C8 IAAFT only (restricted to C5/C6, working definition not demonstrated at the frozen criterion). Metrological qualification before classes. Stream families: one vote, never averaged into a verdict. Axis/control/target/stream rotation: each column takes a turn as control, control never analysed in its own run, no imposed consensus — several thresholds may follow in a causal chain. `T_log(n,d)=(d−4)·ln(n)` is the historical form; under declared conditions or external calibration the reference is learned, never imposed at 4.

## Contribute, critique, report
See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md). Critique is welcome when it names file, version/SHA, command, obtained output and expected output. Never attach personal or identifiable medical data, secrets or keys.

## Licence and citation
Code and original texts: MIT ([LICENSE](LICENSE)). Third-party data: their own licences, see [PROVENANCE.md](PROVENANCE.md). Cite via [CITATION.cff](CITATION.cff) — Zackary Drasse-Ménard, ORCID [0009-0001-0166-6264](https://orcid.org/0009-0001-0166-6264).
