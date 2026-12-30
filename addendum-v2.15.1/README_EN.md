# Addendum v2.15.1 — new-domain confirmation, d(w) observability

[Français](README.md)

**Verdict first.** No new full gate passed, no integration,
monolith **2.15.0 unchanged** (17,526 lines, SHA-256
`4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be`,
selftest 27/27), theory C1–C8 unchanged, shipped together.
Reference 4, T_log as a law, regime, prediction, causality and
clinical claims are not demonstrated.

## In plain terms
Four honest verdicts. Washington hydrology was not evaluable
(33/40 and 30/40 stations, gate 34/40, no mixes computed).
d(w) reads deterministic attractors and abstains correctly with
no attractor (4/4), but fails on fBm: gate A 2–3/5 against the
required 4/5, no new T_log(w) justified. Minnesota weather was
not evaluable (0/40 and 0/40: an hourly half-year grid is too
short for the frozen window rule, a sizing flaw caught before any
battery). Binance crypto reproduces very strongly on new symbols
(0.902351) but the conditioning gain +0.004107 is below the
+0.03 gate: full gate not passed, out-of-stratum ceiling 0.898244.

## Numbers
- USGS WA hydrology: eligibility 33/40, 30/40, gate ≥ 34/40 not
  met, 0 batteries, no mixes. Neither confirmation nor refutation.
- d(w) observability: gate A w256 2/5, w512 3/5, w1024 3/5,
  w2048 3/5 (required ≥ 4/5); gate B abstention 4/4 at every
  scale; gate C scale 3/5 = static 3/5. fBm not observable.
- Minnesota ASOS weather: eligibility 0/40, 0/40, 0 batteries,
  no mixes, no sign read.
- Binance spot USDT, hourly log returns 2021→2023: eligibility
  40/40, 40/40; 3,840 batteries; 26 selections from calibration
  only; new held-out symbols 3,262/3,615 = 0.902351;
  out-of-stratum 0.898244; gain +0.004107 < +0.03 not passed.

## Contents
- Reports: hydrology, d(w) observability, Minnesota weather,
  Binance crypto (French).
- `checkpoints/`: frozen protocols, dated amendments and
  incidents, runners, metadata, derived records/cells where
  computed, results, logs, d(w) cache. Third-party raw data not
  redistributed, hashed and named in PROVENANCE.md.
- `monolith/`: unchanged 2.15.0 monolith and source modules.
- `theorie/TLog_theorie_C1_C8.txt` unchanged.
- `MANIFEST_SHA256.txt`: hashes of every addendum file except
  itself.

## Limits
Named domains only, no transfer without recalibration, no
universal pattern demonstrated, correlated units within each
domain. Third-party data with attribution, aggregated derivatives
only; MIT for original code and texts.
