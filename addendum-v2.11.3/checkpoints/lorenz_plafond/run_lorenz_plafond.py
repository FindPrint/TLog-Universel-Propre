#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lorenz plafond de plongement — protocole gelé avant runs
(PROTOCOLE_GELE_LORENZ_PLAFOND.md). Seul changement vs bras A v2.3 :
plongement à nombre de vecteurs déclaré (1968) et pas fixe (stride 10),
au lieu du plafond 260 vecteurs / stride ~77. Critère plateau inchangé.
Reprenable : un checkpoint JSON par cellule, jamais écrasé."""
import argparse, ctypes, hashlib, json, math, sys, time
from pathlib import Path
import numpy as np

BASE = Path("/home/hatch/workspace/tlog-prive-niveau-superieur/checkpoints/lorenz_plafond")
PILOTE_DIR = Path("/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/hidden_files/pilote-v22")
MONOLITH = Path("/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/staging-pub/pilote-tlog-v22/code/TLog_V1_3_0_Monolith.py")
sys.path.insert(0, str(PILOTE_DIR))
import pilote_tlog_v22 as P  # noqa: E402

N_VECTORS = 1968
STRIDE = 10
CFG = {"B": 200, "B_sens_L": 100, "sens_B": 50, "B_sub": 19, "B_sub_boot": 100}

_lib = ctypes.CDLL(str(BASE / "slope_fast.so"))
_lib.slope_fast.argtypes = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_int64,
                            ctypes.c_int64, ctypes.c_void_p]
_lib.slope_fast.restype = ctypes.c_double

def slope_fast(emb, theiler):
    emb = np.ascontiguousarray(emb, dtype=np.float64)
    out = np.zeros(4)
    val = _lib.slope_fast(emb.ctypes.data, emb.shape[0], emb.shape[1],
                          int(theiler), out.ctypes.data)
    return float(val), out

def embed_declared(xf, m, tau, starts=None):
    """Vecteurs de Takens : starts 0,10,...,19670 (1968 vecteurs), série
    standardisée globalement comme delay_embed. starts optionnel pour le
    bootstrap (vecteurs conservés après exclusion des raccords)."""
    sd = float(np.std(xf))
    if not math.isfinite(sd) or sd <= 1e-14:
        return None, None
    xs = (xf - float(np.mean(xf))) / sd
    if starts is None:
        starts = np.arange(N_VECTORS) * STRIDE
    idx = starts[:, None] + np.arange(m)[None, :] * tau
    if idx.max() >= xf.size:
        return None, None
    return xs[idx], starts

def d2_curve_declared(v1, x):
    xf = v1._clean_1d(np.asarray(x, dtype=float))
    base_tau = v1.estimate_tau_acf(xf)
    rows = []
    for m in P.MS:
        tau = v1._adaptive_tau_for_dim(xf.size, m, base_tau)
        emb, starts = embed_declared(xf, m, int(tau))
        theiler = max(1, int(math.ceil(tau / STRIDE)))
        if emb is None:
            rows.append({"m": m, "tau": int(tau), "D2": None})
            continue
        d2, out = slope_fast(emb, theiler)
        rows.append({"m": m, "tau": int(tau), "stride": STRIDE,
                     "n_vectors": int(emb.shape[0]), "theiler_idx": int(theiler),
                     "D2": (None if not math.isfinite(d2) else d2),
                     "n_pairs_admissible": int(out[2]), "q_lo": float(out[0]),
                     "q_hi": float(out[1]), "n_radii_ok": int(out[3]),
                     "_emb": emb, "_starts": starts, "_xf": xf})
    return rows, int(base_tau)

def bootstrap_declared(v1, x, L, B, seed, sens_B=50, base_tau=1):
    """Même procédure que P.bootstrap_plateau, plongement déclaré."""
    rng = np.random.default_rng(seed)
    dvals, window_freq, n_no = [], {}, 0
    joins_total = 0
    crossing_by_m = {m: 0 for m in P.MS}
    used_by_m = {m: [] for m in P.MS}
    kept_crossing = 0
    sens = {"n": 0, "plateau_changed": 0}
    for b in range(B):
        xb, joins = P.circular_block_series(x, L, rng)
        joins_total += len(joins)
        curve, _ = d2_curve_declared(v1, xb)
        ja = np.array(joins) if joins else None
        vals = {}
        for r in curve:
            if "_emb" not in r:
                vals[r["m"]] = None
                continue
            starts = r["_starts"]
            crossing_by_m[r["m"]] += P.crossing_count(starts, r["m"], r["tau"], joins)
            if ja is not None:
                keep = np.array([not np.any((ja > p) & (ja <= p + (r["m"] - 1) * r["tau"]))
                                 for p in starts])
            else:
                keep = np.ones(len(starts), dtype=bool)
            used_by_m[r["m"]].append(int(keep.sum()))
            kept_crossing += P.crossing_count(starts[keep], r["m"], r["tau"], joins)
            if keep.sum() >= 24:
                d2p, _ = slope_fast(r["_emb"][keep], r["theiler_idx"])
                vals[r["m"]] = d2p if math.isfinite(d2p) else None
            else:
                vals[r["m"]] = None
        m0, _, dpl = P.select_plateau(vals)
        if m0 is None:
            n_no += 1
        else:
            window_freq[m0] = window_freq.get(m0, 0) + 1
            dvals.append(dpl)
        if b < sens_B:
            sens["n"] += 1
            m0s, _, _ = P.select_plateau({r["m"]: r["D2"] for r in curve})
            if m0s != m0:
                sens["plateau_changed"] += 1
    return {"d_plateau_values": dvals, "window_freq": window_freq,
            "n_no_plateau": n_no, "B": B,
            "freq_plateau": (B - n_no) / B if B else 0.0,
            "joins_total": joins_total, "crossing_by_m": crossing_by_m,
            "vecteurs_utilises_par_m": {str(m): {"min": int(min(v)) if v else None,
                                                 "median": float(np.median(v)) if v else None,
                                                 "max": int(max(v)) if v else None}
                                        for m, v in used_by_m.items()},
            "vecteurs_conserves_traversants": int(kept_crossing),
            "sensitivity_incl_crossing": sens}

def analyse_declared(v1, x, boot_seed):
    curve, base_tau = d2_curve_declared(v1, x)
    vals = {r["m"]: r["D2"] for r in curve}
    m0, windows, dpl = P.select_plateau(vals)
    out = {"d2_curve": [{k: v for k, v in r.items() if not k.startswith("_")} for r in curve],
           "base_tau": base_tau, "n_vectors_declared": N_VECTORS, "stride_declared": STRIDE,
           "plateau": {"m0": m0, "windows": windows, "d_plateau": dpl,
                       "longest": P.longest_window(vals)}}
    if m0 is None:
        out["verdict"] = "pas_de_plateau"
        out["regime"] = None
        return out
    L, tau_e = P.block_L(x, base_tau=base_tau)
    L_bas = max(10, round(L / 2))
    L_haut = min(round(2 * L), len(x) // 4)
    boot = bootstrap_declared(v1, x, L, CFG["B"], boot_seed, sens_B=CFG["sens_B"], base_tau=base_tau)
    regime, ic90, ic95 = P.regime_from_bootstrap(boot)
    regimes_L = {"L": regime}
    for name, LL in (("L_bas", L_bas), ("L_haut", L_haut)):
        b2 = bootstrap_declared(v1, x, LL, CFG["B_sens_L"], boot_seed + 7, sens_B=0, base_tau=base_tau)
        regimes_L[name] = P.regime_from_bootstrap(b2)[0]
    robust = len(set(regimes_L.values())) == 1
    out.update({"L": L, "tau_e": tau_e, "L_bas": L_bas, "L_haut": L_haut,
                "bootstrap": {k: v for k, v in boot.items() if k != "d_plateau_values"},
                "bootstrap_d_plateau": boot["d_plateau_values"],
                "ic90": ic90, "ic95": ic95, "regime": regime,
                "regimes_par_L": regimes_L, "robuste_L": robust,
                "verdict": regime if robust else "indetermine"})
    return out

def run_cell(v1, cell):
    t0 = time.time()
    kind, system, n, seed = cell["kind"], cell["system"], cell["n"], cell["seed"]
    boot_seed = 700000 + seed
    if kind == "iaaft_lorenz":
        x, meta = P.gen_series("lorenz", n, seed)
        rng = np.random.default_rng(900000 + seed)
        regimes, freqs = [], []
        for b in range(CFG["B_sub"]):
            xs = P.iaaft(x, rng)
            curve, _ = d2_curve_declared(v1, xs)
            m0, _, _ = P.select_plateau({r["m"]: r["D2"] for r in curve})
            if m0 is None:
                regimes.append("pas_de_plateau"); freqs.append(None)
            else:
                bt = v1.estimate_tau_acf(v1._clean_1d(xs))
                L, _ = P.block_L(xs, base_tau=bt)
                boot = bootstrap_declared(v1, xs, L, CFG["B_sub_boot"],
                                          810000 + seed * 1000 + b, sens_B=0, base_tau=bt)
                regimes.append(P.regime_from_bootstrap(boot)[0])
                freqs.append(boot["freq_plateau"])
        res = {**cell, "sha256": P.canon_sha(x), "generation": meta,
               "families": {"iaaft": regimes}, "iaaft_freq_plateau": freqs}
    else:
        x, meta = P.gen_series(system, n, seed)
        analysis = analyse_declared(v1, x, boot_seed)
        if system == "lorenz":
            pl = analysis["plateau"]
            freq = analysis.get("bootstrap", {}).get("freq_plateau")
            analysis["succes_seed"] = bool(
                pl["m0"] is not None and pl["d_plateau"] is not None
                and 1.3 <= pl["d_plateau"] <= 2.8
                and freq is not None and freq >= 0.80)
            analysis["recovered"] = bool(pl["m0"] is not None and pl["d_plateau"] is not None
                                         and 1.3 <= pl["d_plateau"] <= 2.8)
        res = {**cell, "sha256": P.canon_sha(x), "generation": meta, "analysis": analysis}
    res["elapsed_s"] = time.time() - t0
    return P.jsonable(res)

def cells():
    out = []
    for seed in range(3000, 3020):
        out.append({"kind": "series", "system": "lorenz", "n": 20000, "seed": seed})
        for sysname in ("bruit_blanc", "ar1_phi05", "ar1_phi09"):
            out.append({"kind": "series", "system": sysname, "n": 20000, "seed": seed})
    for seed in range(3000, 3005):
        out.append({"kind": "iaaft_lorenz", "system": "lorenz", "n": 20000, "seed": seed})
    return out

def cell_name(cell):
    return f"{cell['kind']}_{cell['system']}_n{cell['n']}_s{cell['seed']}.json"

def concordance(v1):
    """Smoke hors protocole, graine 9999 : slope_fast vs _correlation_slope
    original sur plongements déclarés, et courbe complète."""
    x, _ = P.gen_series("lorenz", 20000, 9999)
    curve, base_tau = d2_curve_declared(v1, x)
    diffs = []
    for r in curve:
        orig = float(v1._correlation_slope(r["_emb"], theiler_idx=r["theiler_idx"]))
        diffs.append(abs(orig - r["D2"]))
    print(json.dumps({"concordance_slope_fast_max_diff": max(diffs),
                      "base_tau": base_tau,
                      "d2_curve": {r["m"]: r["D2"] for r in curve}}))
    return 0 if max(diffs) <= 1e-9 else 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--concordance", action="store_true")
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    args = ap.parse_args()
    mono = P.load_monolith(str(MONOLITH))
    v1 = mono.load_engine("v1")
    if args.concordance:
        return concordance(v1)
    ck = BASE / "checkpoints"
    ck.mkdir(parents=True, exist_ok=True)
    all_cells = cells()
    mine = [c for i, c in enumerate(all_cells) if i % args.nworkers == args.worker]
    print(f"worker {args.worker}/{args.nworkers}: {len(mine)} cellules", flush=True)
    for i, cell in enumerate(mine):
        path = ck / cell_name(cell)
        if path.exists():
            try:
                json.loads(path.read_text()); continue
            except Exception:
                pass
        print(f"[{i+1}/{len(mine)}] {path.name}", flush=True)
        res = run_cell(v1, cell)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        tmp.replace(path)
    print("TERMINE worker", args.worker, flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
