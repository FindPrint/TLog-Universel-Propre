#!/usr/bin/env python3
"""Question selections: descriptive, protocole gele 102e6216.
Relit cellules.csv des 7 terrains evalues. Aucune porte deplacee."""
import csv, json, itertools, math, os, random
from collections import defaultdict, Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.dirname(os.path.abspath(__file__))
TERRAINS = [
    ("MotionSense", "eligibilite_calibration_locale_abstention", 20),
    ("WISDM", "calibration_locale_wisdm", 40),
    ("Electricite", "calibration_locale_autre_nature_electricite", 60),
    ("Parole", "calibration_locale_reproduction_parole", 60),
    ("Crypto", "calibration_locale_crypto_binance", 60),
    ("Velo", "calibration_locale_velo_capital", 60),
    ("Aeroports", "calibration_locale_aeroports_bts", 60),
]
STRATES = ["bruit0_perbas", "bruit0_perhaut", "bruitpos_perbas", "bruitpos_perhaut"]

def load_cells(path):
    """cellules.csv long -> {(partage,sujet,cellule): {strate,periodicite,signes{est:(signe,reactif)}}}"""
    cells = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            key = (r["groupe_partage"], r["sujet"], int(r["cellule"]))
            c = cells.get(key)
            if c is None:
                c = cells[key] = {"strate": r["strate"], "periodicite": float(r["periodicite"]),
                                  "bruit_mesure": float(r["bruit_mesure"]), "signes": {}}
            c["signes"][r["estimateur"]] = (int(r["signe"]), r["reactif"] == "True")
    return cells

def candidates(cal_cells, estimators):
    """Pour chaque paire x strate: n_cal, opposees, par sujet (n,opp)."""
    by_strate = defaultdict(list)
    for (part, sujet, ci), c in cal_cells.items():
        by_strate[c["strate"]].append((sujet, c))
    out = []
    for a, b in itertools.combinations(estimators, 2):
        for st in STRATES:
            n = opp = 0
            per_sujet = defaultdict(lambda: [0, 0])
            for sujet, c in by_strate[st]:
                sa, ra = c["signes"].get(a, (0, False))
                sb, rb = c["signes"].get(b, (0, False))
                if ra and rb and sa != 0 and sb != 0:
                    n += 1
                    o = int(sa == -sb)
                    opp += o
                    per_sujet[sujet][0] += 1
                    per_sujet[sujet][1] += o
            out.append({"a": a, "b": b, "strate": st, "n_cal": n, "opp": opp,
                        "prop": opp / n if n else None,
                        "per_sujet": {k: tuple(v) for k, v in per_sujet.items()}})
    return out

def count_sel(cands, n_min, seuil=0.75):
    return sum(1 for c in cands if c["n_cal"] >= n_min and c["prop"] is not None and c["prop"] >= seuil)

def binom_pass(n, p, seuil=0.75):
    k_min = math.ceil(seuil * n - 1e-9)
    return sum(math.comb(n, k) * p**k * (1 - p)**(n - k) for k in range(k_min, n + 1))

results = {"protocole_sha256": open(os.path.join(OUT, "PROTOCOLE_GELE.sha256")).read().split()[0],
           "terrains": {}, "synthetique_binomial": {}}
rows_csv = []
rng = random.Random(20261230)

for name, dirname, n_min_hist in TERRAINS:
    cells = load_cells(os.path.join(BASE, dirname, "cellules.csv"))
    cal = {k: v for k, v in cells.items() if k[0] == "calibration"}
    res = {k: v for k, v in cells.items() if k[0] != "calibration"}
    estimators = sorted({e for c in cal.values() for e in c["signes"]})
    sujets_cal = sorted({k[1] for k in cal})
    cands = candidates(cal, estimators)
    # H3 strates
    strate_cells = Counter(c["strate"] for c in cal.values())
    # H4 reactivite
    react = {}
    for e in estimators:
        vals = [c["signes"][e][1] for c in cal.values() if e in c["signes"]]
        react[e] = sum(vals) / len(vals) if vals else None
    # H1/H2 comptes
    elig = {nm: sum(1 for c in cands if c["n_cal"] >= nm) for nm in (20, 40, 60)}
    sel_common = {nm: count_sel(cands, nm) for nm in (20, 40, 60)}
    sel_seuils = {str(s): count_sel(cands, n_min_hist, s) for s in (0.65, 0.70, 0.75, 0.80)}
    elig_hist = [c for c in cands if c["n_cal"] >= n_min_hist]
    masse = sum(1 for c in elig_hist if 0.70 <= c["prop"] < 0.75)
    masse_065 = sum(1 for c in elig_hist if 0.65 <= c["prop"] < 0.70)
    props = sorted(c["prop"] for c in elig_hist)
    def quantile(q):
        return props[min(len(props) - 1, int(q * len(props)))] if props else None
    par_strate = {}
    for st in STRATES:
        cs = [c for c in cands if c["strate"] == st]
        par_strate[st] = {"cellules_cal": strate_cells.get(st, 0),
                          "candidates_eligibles_hist": sum(1 for c in cs if c["n_cal"] >= n_min_hist),
                          "selections_hist": count_sel(cs, n_min_hist),
                          "selections_nmin20": count_sel(cs, 20)}
    # H5/H6 bootstrap sujets (calibration seulement, regle historique)
    boot = []
    cand_ps = [(c["per_sujet"],) for c in cands]
    for _ in range(1000):
        draw = Counter(rng.choice(sujets_cal) for _ in sujets_cal)
        cnt = 0
        for c in cands:
            n = opp = 0
            for s, w in draw.items():
                if s in c["per_sujet"]:
                    n += w * c["per_sujet"][s][0]
                    opp += w * c["per_sujet"][s][1]
            if n >= n_min_hist and n > 0 and opp / n >= 0.75:
                cnt += 1
        boot.append(cnt)
    boot.sort()
    mean_b = sum(boot) / len(boot)
    sd_b = math.sqrt(sum((x - mean_b) ** 2 for x in boot) / len(boot))
    # binomial naif: chaque candidate eligible passe avec prob binom_pass(n_cal, prop observee)
    ps = [binom_pass(c["n_cal"], c["prop"]) for c in elig_hist]
    var_naif = sum(p * (1 - p) for p in ps)
    # H5 dispersion entre sujets, candidates eligibles
    disps = []
    for c in elig_hist:
        ps_s = [o / n for n, o in c["per_sujet"].values() if n >= 3]
        if len(ps_s) >= 5:
            m = sum(ps_s) / len(ps_s)
            disps.append(math.sqrt(sum((x - m) ** 2 for x in ps_s) / len(ps_s)))
    per_vals = sorted(c["periodicite"] for c in cal.values())
    bruit_vals = sorted(c["bruit_mesure"] for c in cal.values())
    med = lambda v: v[len(v) // 2] if v else None
    t = {
        "n_min_historique": n_min_hist,
        "sujets_calibration": len(sujets_cal),
        "cellules_calibration": len(cal),
        "cellules_par_sujet": len(cal) / len(sujets_cal) if sujets_cal else None,
        "estimateurs": len(estimators),
        "candidates_total": len(cands),
        "candidates_eligibles_par_nmin": elig,
        "selections_regle_historique_recalculees": count_sel(cands, n_min_hist),
        "selections_nmin_commun": sel_common,
        "selections_par_seuil_descriptif": sel_seuils,
        "masse_070_075": masse, "masse_065_070": masse_065,
        "prop_cal_quantiles_eligibles": {str(q): quantile(q) for q in (0.5, 0.9, 0.95, 0.99)},
        "par_strate": par_strate,
        "reactivite_mediane": med(sorted(v for v in react.values() if v is not None)),
        "reactivite_min": min((v for v in react.values() if v is not None), default=None),
        "bootstrap_sujets": {"moyenne": mean_b, "ecart_type": sd_b,
                             "q05": boot[50], "q50": boot[500], "q95": boot[950],
                             "variance": sd_b ** 2},
        "variance_binomiale_naive": var_naif,
        "ratio_variance_bootstrap_sur_naive": (sd_b ** 2 / var_naif) if var_naif else None,
        "dispersion_sujets_mediane": med(sorted(disps)),
        "periodicite_mediane_cal": med(per_vals),
        "fraction_perhaut_cal": sum(1 for v in per_vals if v >= 0.10) / len(per_vals) if per_vals else None,
        "bruit_mesure_median_cal": med(bruit_vals),
    }
    results["terrains"][name] = t
    rows_csv.append({"terrain": name, **{k: v for k, v in t.items() if not isinstance(v, (dict, list))}})
    print(name, "sel_hist", t["selections_regle_historique_recalculees"],
          "sel20/40/60", sel_common, "elig", elig, "masse70-75", masse,
          "boot", round(mean_b, 1), "+-", round(sd_b, 1))

# H8 synthetique
for n in (20, 40, 60, 100, 150):
    results["synthetique_binomial"][str(n)] = {
        f"{p:.2f}": binom_pass(n, p) for p in [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90]}

json.dump(results, open(os.path.join(OUT, "resultats.json"), "w"), indent=1, ensure_ascii=False)
with open(os.path.join(OUT, "synthese_terrains.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_csv[0])); w.writeheader(); w.writerows(rows_csv)
print("OK")
