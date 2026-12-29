#!/usr/bin/env python3
"""Analyse protocole v2.3 selon PROTOCOLE_GELE_V23.md. Lit les checkpoints."""
import json, math
from pathlib import Path
import numpy as np

BASE = Path(__file__).parent
CK = BASE / "checkpoints"

def load():
    cells = []
    for p in sorted(CK.glob("*.json")):
        cells.append(json.loads(p.read_text()))
    return cells

def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return None
    wins = sum((p > neg).sum() + 0.5 * (p == neg).sum() for p in pos)
    return float(wins / (len(pos) * len(neg)))

def main():
    cells = load()
    out = {"n_checkpoints": len(cells)}
    # Bras A
    lor = {(c["n"], c["seed"]): c for c in cells if c.get("arm") == "A" and c.get("system") == "lorenz" and c.get("kind") == "series"}
    a = {}
    for n in (8000, 20000):
        rows = [lor[(n, s)] for s in range(1000, 1020) if (n, s) in lor]
        ok = 0; freqs = []; dpls = []; verdicts = {}
        for c in rows:
            an = c["analysis"]; verdicts[an.get("verdict")] = verdicts.get(an.get("verdict"), 0) + 1
            f = an.get("bootstrap", {}).get("freq_plateau"); d = an["plateau"].get("d_plateau")
            if f is not None: freqs.append(f)
            if d is not None: dpls.append(d)
            if f is not None and f >= 0.80 and d is not None and 1.3 <= d <= 2.8: ok += 1
        a[str(n)] = {"n_graines": len(rows), "succes_graines": ok, "verdicts": verdicts,
                     "freq_mediane": float(np.median(freqs)) if freqs else None,
                     "d_plateau_median": float(np.median(dpls)) if dpls else None,
                     "par_graine": [{"seed": c["seed"], "verdict": c["analysis"].get("verdict"),
                                     "d_plateau": c["analysis"]["plateau"].get("d_plateau"),
                                     "freq": c["analysis"].get("bootstrap", {}).get("freq_plateau")} for c in rows]}
    nulls = [c for c in cells if c.get("arm") == "A" and c.get("system") in ("bruit_blanc", "ar1_phi05", "ar1_phi09")]
    false_reg = [c for c in nulls if c["analysis"].get("verdict") in ("saturation", "criticite", "divergence")]
    iaaft = [c for c in cells if c.get("kind") == "iaaft_lorenz"]
    iaaft_props = {}
    for c in iaaft:
        regs = c["families"]["iaaft"]
        iaaft_props[f"n{c['n']}_s{c['seed']}"] = {r: regs.count(r) / len(regs) for r in sorted(set(regs))}
    a["nulls"] = {"k_faux_regimes": len(false_reg), "n": len(nulls),
                  "detail": [{"system": c["system"], "n": c["n"], "seed": c["seed"],
                              "verdict": c["analysis"].get("verdict")} for c in false_reg]}
    a["iaaft"] = iaaft_props
    a["succes"] = bool(a["20000"]["succes_graines"] >= 16 and len(false_reg) == 0 and len(nulls) == 120)
    out["bras_A"] = a
    # Bras B
    b = {}
    for dim in (3, 4, 5):
        rows = [c for c in cells if c.get("arm") == "B" and c.get("system") == f"cube{dim}" and c.get("kind") == "cube"]
        verdicts = {}
        for c in rows: verdicts[c["analysis"].get("verdict")] = verdicts.get(c["analysis"].get("verdict"), 0) + 1
        b[f"cube{dim}"] = {"n_graines": len(rows), "verdicts": verdicts,
                           "par_graine": [{"seed": c["seed"], "verdict": c["analysis"].get("verdict"),
                                           "d_plateau": c["analysis"]["plateau"].get("d_plateau"),
                                           "freq": c["analysis"].get("bootstrap", {}).get("freq_plateau")} for c in sorted(rows, key=lambda z: z["seed"])]}
    perm = [c for c in cells if c.get("kind") == "cube_perm"]
    b["permutation_cube4"] = {f"s{c['seed']}": {r: c["families"]["permutation_coordonnees"].count(r) / len(c["families"]["permutation_coordonnees"])
                                                for r in sorted(set(c["families"]["permutation_coordonnees"]))} for c in perm}
    b["succes"] = bool(b["cube4"]["verdicts"].get("criticite", 0) >= 16
                       and b["cube3"]["verdicts"].get("criticite", 0) == 0
                       and b["cube5"]["verdicts"].get("criticite", 0) == 0)
    out["bras_B"] = b
    # Bras C
    cc = [c for c in cells if c.get("arm") == "C"]
    def dn(system, n):
        return [c["d_null"] for c in cc if c["system"] == system and c["n"] == n and c.get("d_null") is not None]
    sig2000 = dn("sinus", 2000) + dn("lorenz", 2000)
    nul2000 = dn("bruit_blanc", 2000) + dn("ar1_phi05", 2000) + dn("ar1_phi09", 2000)
    A = auc(sig2000, nul2000)
    test1 = {"auc": A, "auc_bilaterale": max(A, 1 - A) if A is not None else None,
             "direction": "signaux_plus_hauts" if A is not None and A >= 0.5 else "signaux_plus_bas",
             "n_signaux": len(sig2000), "n_nuls": len(nul2000)}
    test1["passe"] = bool(test1["auc_bilaterale"] is not None and test1["auc_bilaterale"] >= 0.80)
    # invariance: paired by system+seed slope per doubling
    slopes = []
    for system in ("bruit_blanc", "ar1_phi05", "ar1_phi09"):
        for seed in range(2000, 2020):
            v = {c["n"]: c["d_null"] for c in cc if c["system"] == system and c["seed"] == seed and c.get("d_null") is not None}
            if 800 in v and 2000 in v:
                slopes.append((v[2000] - v[800]) / math.log2(2000 / 800))
    rng = np.random.default_rng(20261229)
    slopes = np.array(slopes)
    boot = [float(np.mean(rng.choice(slopes, size=len(slopes), replace=True))) for _ in range(2000)] if len(slopes) else []
    test2 = {"pente_moyenne_par_doublement": float(np.mean(slopes)) if len(slopes) else None,
             "ic95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))] if boot else None,
             "n_paires": len(slopes)}
    test2["passe"] = bool(test2["pente_moyenne_par_doublement"] is not None
                          and abs(test2["pente_moyenne_par_doublement"]) <= 0.10
                          and test2["ic95"][0] <= 0 <= test2["ic95"][1])
    # calibration
    truth = {"sinus": 1.0, "lorenz": 2.05}
    diffs = []; err_w = []; err_m = []
    for c in cc:
        if c["system"] not in truth or c["n"] != 2000: continue
        agg = c["c4_arm"]["agregateurs"]["C1C2C3"]
        w, m = agg.get("moyenne_ponderee_coherence"), agg.get("mediane")
        if w is None or m is None: continue
        ew, em = abs(w - truth[c["system"]]), abs(m - truth[c["system"]])
        err_w.append(ew); err_m.append(em); diffs.append(ew - em)
    diffs = np.array(diffs)
    boot = [float(np.mean(rng.choice(diffs, size=len(diffs), replace=True))) for _ in range(2000)] if len(diffs) else []
    test3 = {"mae_ponderee": float(np.mean(err_w)) if err_w else None,
             "mae_mediane": float(np.mean(err_m)) if err_m else None,
             "amelioration_relative": float(1 - np.mean(err_w) / np.mean(err_m)) if err_m and np.mean(err_m) > 0 else None,
             "ic95_diff": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))] if boot else None,
             "n": len(diffs)}
    test3["passe"] = bool(test3["amelioration_relative"] is not None and test3["amelioration_relative"] >= 0.10
                          and test3["ic95_diff"][1] < 0)
    # non-circularité: audit statique + invariance bande
    src = (BASE / "run_v23.py").read_text()
    fn = src.split("def d_null_from_refs")[1].split("def run_cell")[0]
    test4 = {"audit_statique_sans_bande": ("BAND" not in fn and "4.0" not in fn and "d_ref" not in fn),
             "note": "d_null = médiane des références C4; bande absente du chemin"}
    test4["passe"] = bool(test4["audit_statique_sans_bande"])
    out["bras_C"] = {"test1_separation": test1, "test2_invariance": test2,
                     "test3_calibration": test3, "test4_non_circularite": test4,
                     "succes": bool(test1["passe"] and test2["passe"] and test3["passe"] and test4["passe"])}
    # Bras D
    d = {}
    for period in (37, 50, 61):
        d[str(period)] = {}
        for n in (800, 2000, 8000):
            rows = [c for c in cells if c.get("arm") == "D" and c.get("period") == period and c["n"] == n and not c.get("noise_sigma")]
            biases = [c["analysis"]["plateau"]["d_plateau"] - 1.0 for c in rows
                      if c["analysis"]["plateau"].get("d_plateau") is not None]
            d[str(period)][str(n)] = {"n_graines": len(rows), "n_plateau": len(biases),
                                      "biais_moyen": float(np.mean(biases)) if biases else None,
                                      "biais_median": float(np.median(biases)) if biases else None}
    bruit = {}
    for period in (37, 61):
        rows = [c for c in cells if c.get("arm") == "D" and c.get("period") == period and c.get("noise_sigma")]
        biases = [c["analysis"]["plateau"]["d_plateau"] - 1.0 for c in rows
                  if c["analysis"]["plateau"].get("d_plateau") is not None]
        bruit[str(period)] = {"n_graines": len(rows), "n_plateau": len(biases),
                              "biais_moyen": float(np.mean(biases)) if biases else None}
    b50 = d["50"]["8000"]["biais_moyen"]; b37 = d["37"]["8000"]["biais_moyen"]; b61 = d["61"]["8000"]["biais_moyen"]
    artefact = None
    if None not in (b50, b37, b61):
        artefact = bool((abs(b37) <= abs(b50) - 0.10 and abs(b61) <= abs(b50) - 0.10)
                        or (np.sign(b37) != np.sign(b50) and np.sign(b61) != np.sign(b50)))
    slopes_d = {}
    for period in (37, 50, 61):
        xs = [math.log2(n) for n in (800, 2000, 8000)]
        ys = [d[str(period)][str(n)]["biais_moyen"] for n in (800, 2000, 8000)]
        slopes_d[str(period)] = float(np.polyfit(xs, ys, 1)[0]) if None not in ys else None
    biais_est = bool(all(v is not None and v > 0.05 for v in slopes_d.values()))
    d["bruit_sigma01_n2000"] = bruit
    d["pentes_par_doublement"] = slopes_d
    d["verdict"] = "artefact_commensurabilite" if artefact else ("biais_estimateur" if biais_est else "non_concluant")
    out["bras_D"] = d
    (BASE / "resultats.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: (v.get("succes") if isinstance(v, dict) else v) for k, v in out.items()}, indent=1))
    print("bras_D verdict:", d["verdict"])

if __name__ == "__main__":
    main()
