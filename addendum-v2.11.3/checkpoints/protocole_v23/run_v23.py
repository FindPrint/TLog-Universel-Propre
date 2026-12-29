#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runner protocole v2.3 (gelé avant runs, voir PROTOCOLE_GELE_V23.md).
Réutilise pilote_tlog_v22.py et le monolithe V1.3.0 tels quels (hashes au protocole).
Extensions déclarées au gel : sinus période paramétrable, cube5, modes sans
bootstrap pour bras C/D (point seulement), bootstrap cube optimisé exact
(comptes pondérés par multiplicité, concordance vérifiée contre l'original).
Reprenable : un checkpoint JSON par cellule, saute si présent et valide.
"""
import argparse, hashlib, json, math, os, sys, time
from pathlib import Path
import numpy as np

BASE = Path("/home/hatch/workspace/tlog-prive-niveau-superieur/checkpoints/protocole_v23")
PILOTE_DIR = Path("/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/hidden_files/pilote-v22")
MONOLITH = Path("/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/staging-pub/pilote-tlog-v22/code/TLog_V1_3_0_Monolith.py")
sys.path.insert(0, str(PILOTE_DIR))
import pilote_tlog_v22 as P  # noqa: E402

CFG = {"B": 200, "B_sens_L": 100, "sens_B": 50, "B_sub": 19, "B_cube": 100, "B_sub_boot": 100}

def gen_sinus_period(n, seed, period, noise_sigma=0.0):
    rng = np.random.default_rng(seed)
    phase = float(rng.uniform(0, 2 * np.pi))
    t = np.arange(n)
    x = np.sin(2 * np.pi * t / float(period) + phase)
    if noise_sigma > 0:
        x = x + noise_sigma * rng.standard_normal(n)
    return x, {"phase": phase, "period": period, "noise_sigma": noise_sigma}

# ---- bootstrap cube optimisé exact -------------------------------------
def cube_bootstrap_fast(points, B, seed):
    """Identique en distribution et en comptes à P.cube_bootstrap pour le même
    flux rng : les comptes N_eps du rééchantillon sont calculés par pondération
    des paires originales par c_i*c_j (multiplicités), zéro-paires = sum C(c_i,2).
    Vérifié par concordance (mode --concordance) contre l'original."""
    from scipy.spatial.distance import pdist
    rng = np.random.default_rng(seed)
    n = len(points)
    dists = pdist(points, metric="euclidean")
    iu = np.triu_indices(n, k=1)
    # bin index: number of eps edges <= dist  (histogram bins [0, eps0^2, ...])
    edges = P.EPS_GRID ** 2
    bin_idx = np.searchsorted(edges, dists ** 2, side="right")  # 0..24
    # noyau C exact (cube_hist.c, concordance vérifiée) ; repli numpy si absent
    lib = None
    so = BASE / "cube_hist.so"
    if so.exists():
        import ctypes
        lib = ctypes.CDLL(str(so))
        lib.cube_hist.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                                  ctypes.c_void_p, ctypes.c_int64, ctypes.c_void_p]
    bin_u8 = bin_idx.astype(np.uint8)
    iu0 = iu[0].astype(np.int32); iu1 = iu[1].astype(np.int32)
    dvals, n_no = [], 0
    for _ in range(B):
        idx = rng.integers(0, n, size=n)
        c_int = np.bincount(idx, minlength=n).astype(np.int32)
        if lib is not None:
            hist = np.zeros(25, dtype=np.int64)
            lib.cube_hist(bin_u8.ctypes.data, iu0.ctypes.data, iu1.ctypes.data,
                          c_int.ctypes.data, len(bin_u8), hist.ctypes.data)
            hist = hist.astype(float)
        else:
            c = c_int.astype(float)
            w = c[iu[0]] * c[iu[1]]
            hist = np.bincount(bin_idx, weights=w, minlength=25)
        cum = np.cumsum(hist)
        c = c_int.astype(float)
        n_zero = float(np.sum(c * (c - 1) / 2.0))
        n_pos = float(np.sum(hist))
        n_all = n_pos + n_zero
        rows = []
        for k, eps in enumerate(P.EPS_GRID):
            n_eps = int(round(cum[k]))
            cval = n_eps / n_pos if n_pos else float("nan")
            adm = (n_eps >= 10) and (cval <= 0.8)
            rows.append({"k": k, "eps": float(eps), "N_eps": n_eps, "C": float(cval),
                         "C_all_pairs": float((n_eps + n_zero) / n_all) if n_all else float("nan"),
                         "admissible": bool(adm)})
        for k in range(24):
            if 0 < k < 23 and rows[k-1]["admissible"] and rows[k]["admissible"] and rows[k+1]["admissible"]:
                rows[k]["d_eff"] = float((math.log(rows[k+1]["C"]) - math.log(rows[k-1]["C"])) /
                                         (math.log(P.EPS_GRID[k+1]) - math.log(P.EPS_GRID[k-1])))
            else:
                rows[k]["d_eff"] = None
        k0, _, dpl = P.cube_plateau(rows)
        if k0 is None:
            n_no += 1
        else:
            dvals.append(dpl)
    return {"d_plateau_values": dvals, "n_no_plateau": n_no, "B": B,
            "freq_plateau": (B - n_no) / B if B else 0.0}

def analyse_cube_fast(points, dim, boot_seed):
    rows, n_zero = P.cube_deff(points)
    k0, windows, dpl = P.cube_plateau(rows)
    out = {"deff_rows": rows, "n_zero_pairs": n_zero,
           "plateau": {"k0": k0, "windows": windows, "d_plateau": dpl}}
    if k0 is None:
        out.update({"verdict": "pas_de_plateau", "regime": None})
        return out
    boot = cube_bootstrap_fast(points, CFG["B_cube"], boot_seed)
    regime, ic90, ic95 = P.regime_from_bootstrap(boot)
    out.update({"bootstrap": {k: v for k, v in boot.items() if k != "d_plateau_values"},
                "bootstrap_d_plateau": boot["d_plateau_values"],
                "ic90": ic90, "ic95": ic95, "regime": regime, "verdict": regime,
                "recovered": bool(abs(dpl - dim) <= 0.5)})
    return out

def d_null_from_refs(refs):
    """d_null v2.3 : médiane des références C4 disponibles. Aucune constante
    de bande, aucune référence 4 dans ce chemin (test 4 du bras C)."""
    vals = [v for v in refs.values() if v is not None and math.isfinite(v)]
    return float(np.median(vals)) if vals else None

def run_cell(v1, mono, classes, cell):
    t0 = time.time()
    kind, system, n, seed = cell["kind"], cell["system"], cell["n"], cell["seed"]
    boot_seed = 700000 + seed
    if kind == "cube":
        dim = int(system[-1])
        pts = P.gen_cube(dim, n, seed)
        res = {**cell, "sha256": P.canon_sha(pts), "analysis": analyse_cube_fast(pts, dim, boot_seed)}
    elif kind == "cube_perm":
        dim = int(system[-1])
        pts = P.gen_cube(dim, n, seed)
        rng = np.random.default_rng(900000 + seed)
        regimes = []
        for b in range(CFG["B_sub"]):
            p2 = pts.copy()
            for c in range(dim):
                p2[:, c] = rng.permutation(p2[:, c])
            rows, _ = P.cube_deff(p2)
            k0, _, _ = P.cube_plateau(rows)
            if k0 is None:
                regimes.append("pas_de_plateau")
            else:
                boot = cube_bootstrap_fast(p2, CFG["B_sub_boot"], 800000 + seed * 1000 + b)
                regimes.append(P.regime_from_bootstrap(boot)[0])
        res = {**cell, "sha256": P.canon_sha(pts), "families": {"permutation_coordonnees": regimes}}
    elif kind == "iaaft_lorenz":
        x, meta = P.gen_series("lorenz", n, seed)
        rng = np.random.default_rng(900000 + seed)
        regimes = []
        for b in range(CFG["B_sub"]):
            xs = P.iaaft(x, rng)
            curve, _ = P.d2_curve(v1, xs)
            m0, _, _ = P.select_plateau({r["m"]: r["D2"] for r in curve})
            if m0 is None:
                regimes.append("pas_de_plateau")
            else:
                L, _ = P.block_L(xs, base_tau=v1.estimate_tau_acf(v1._clean_1d(xs)))
                boot = P.bootstrap_plateau(v1, xs, L, CFG["B_sub_boot"], 810000 + seed * 1000 + b,
                                           sens_B=0, base_tau=v1.estimate_tau_acf(v1._clean_1d(xs)))
                regimes.append(P.regime_from_bootstrap(boot)[0])
        res = {**cell, "sha256": P.canon_sha(x), "generation": meta, "families": {"iaaft": regimes}}
    elif kind == "sinus_point":
        x, meta = gen_sinus_period(n, seed, cell["period"], cell.get("noise_sigma", 0.0))
        curve, base_tau = P.d2_curve(v1, x)
        vals = {r["m"]: r["D2"] for r in curve}
        m0, windows, dpl = P.select_plateau(vals)
        res = {**cell, "sha256": P.canon_sha(x), "generation": meta,
               "analysis": {"base_tau": base_tau, "d2_curve": [{k: v for k, v in r.items() if not k.startswith("_")} for r in curve],
                            "plateau": {"m0": m0, "windows": windows, "d_plateau": dpl}}}
    elif kind == "c4_only":
        x, meta = P.gen_series(system, n, seed)
        sig = mono.signature(x, engine="v1")
        arm = P.c4_arm(sig.get("methods", {}), classes)
        res = {**cell, "sha256": P.canon_sha(x), "generation": meta,
               "c4_arm": arm, "d_null": d_null_from_refs(arm["references"]),
               "methods_raw": sig.get("methods", {}), "methods_errors": sig.get("errors")}
    else:  # series complet bras A
        res = P.run_trajectory(v1, mono, classes, system, n, seed, CFG)
        res.update(cell)
    res["elapsed_s"] = time.time() - t0
    return P.jsonable(res)

def cells():
    out = []
    # Bras A
    for n in (8000, 20000):
        for seed in range(1000, 1020):
            out.append({"arm": "A", "kind": "series", "system": "lorenz", "n": n, "seed": seed})
            for sysname in ("bruit_blanc", "ar1_phi05", "ar1_phi09"):
                out.append({"arm": "A", "kind": "series", "system": sysname, "n": n, "seed": seed})
        for seed in range(1000, 1005):
            out.append({"arm": "A", "kind": "iaaft_lorenz", "system": "lorenz", "n": n, "seed": seed})
    # Bras B
    for dim in (3, 4, 5):
        for seed in range(1000, 1020):
            out.append({"arm": "B", "kind": "cube", "system": f"cube{dim}", "n": 8000, "seed": seed})
    for seed in range(1000, 1005):
        out.append({"arm": "B", "kind": "cube_perm", "system": "cube4", "n": 8000, "seed": seed})
    # Bras C
    for system in ("bruit_blanc", "ar1_phi05", "ar1_phi09", "sinus", "lorenz"):
        for n in (800, 2000):
            for seed in range(2000, 2020):
                out.append({"arm": "C", "kind": "c4_only", "system": system, "n": n, "seed": seed})
    # Bras D
    for period in (37, 50, 61):
        for n in (800, 2000, 8000):
            for seed in range(1000, 1020):
                out.append({"arm": "D", "kind": "sinus_point", "system": "sinus", "n": n, "seed": seed, "period": period})
    for period in (37, 61):
        for seed in range(1000, 1020):
            out.append({"arm": "D", "kind": "sinus_point", "system": "sinus_bruit", "n": 2000, "seed": seed,
                        "period": period, "noise_sigma": 0.1})
    return out

def cell_name(cell):
    extra = f"_p{cell['period']}" if "period" in cell else ""
    extra += "_bruit01" if cell.get("noise_sigma") else ""
    return f"{cell['arm']}_{cell['kind']}_{cell['system']}_n{cell['n']}_s{cell['seed']}{extra}.json"

def concordance():
    pts = P.gen_cube(4, 2000, 9999)
    orig = P.cube_bootstrap(pts, 20, 12345)
    fast = cube_bootstrap_fast(pts, 20, 12345)
    ok = (orig["n_no_plateau"] == fast["n_no_plateau"] and
          len(orig["d_plateau_values"]) == len(fast["d_plateau_values"]) and
          all(abs(a - b) < 1e-12 for a, b in zip(orig["d_plateau_values"], fast["d_plateau_values"])))
    print(json.dumps({"concordance_cube_bootstrap": ok, "orig_freq": orig["freq_plateau"],
                      "fast_freq": fast["freq_plateau"], "n_values": len(orig["d_plateau_values"])}))
    return 0 if ok else 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--concordance", action="store_true")
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    ap.add_argument("--arms", default="ABCD")
    args = ap.parse_args()
    if args.concordance:
        return concordance()
    ck = BASE / "checkpoints"
    ck.mkdir(parents=True, exist_ok=True)
    mono = P.load_monolith(str(MONOLITH))
    v1 = mono.load_engine("v1")
    classes = {s.name: s.tlog_class for s in v1.METHODS_V1}
    all_cells = [c for c in cells() if c["arm"] in args.arms]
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
        res = run_cell(v1, mono, classes, cell)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        tmp.replace(path)
    print("TERMINE worker", args.worker, flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
