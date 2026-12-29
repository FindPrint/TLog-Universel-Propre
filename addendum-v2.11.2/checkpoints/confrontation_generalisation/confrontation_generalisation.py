#!/usr/bin/env python3
"""Confrontation, généralisation réservée — protocole gelé 29 déc. 2026.

Protocole : PROTOCOLE_GELE.md (même dossier), SHA-256 asserté ci-dessous,
gelé avant génération. Estimateurs V8.37 et perturbations V8.40-A importés
sans copie. Modèle/sélection/bootstrap hérités Bonn/V8.40-B.
Aucun d_null, d_ref, résultante ni T_log. Aucune intégration monolithe.
Lanceur reprenable : checkpoint CSV par cellule, jamais d'écrasement.
"""
from __future__ import annotations
import csv, hashlib, json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent
BASE = Path("/home/hatch/workspace/tlog-prive-niveau-superieur")
MONOLITH = BASE / "monolith/TLog_Universel_Propre.py"
MONOLITH_SHA = "364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138"
PROTO_SHA = "497ec7c640e1c9d248b22a2d30cae83c335d8c597142bdb7758e3e88a32f8642"
ERRATUM_SHA = "485cebc9e24f648f547ad7fdf23a00787fb2771e82eef3e903fb1b10c5dd6627"
ERRATUM2_SHA = "77809e394d4c75e262b683bf38236cfe4c01395a227ea050f73d286f48fc490f"
sys.path.insert(0, "/home/hatch/workspace/projet-tlog-chatgpt/refonte/campagne-v837/scripts")
sys.path.insert(0, "/home/hatch/workspace/projet-tlog-chatgpt/refonte/v840-niveau-a/code")
from campagne_v837 import Estimators  # noqa: E402
import v840a  # noqa: E402

N, REPS, TRAIN_MAX = 1024, 120, 60
PAIRS = ["chaos_periodique", "confinement_bistable",
         "intermittence_oscillation", "memoire_longue_courte"]
ESTS = ["beta", "delta_alpha", "higuchi", "d1_m3", "d1_m5", "lb_m3", "lb_m5"]
ANCH = {"reference_null": ["beta", "delta_alpha"], "saturation": ["higuchi"],
        "criticite": ["d1_m3", "d1_m5"], "divergence": ["lb_m3", "lb_m5"]}
PERTS = v840a.PERTURBATIONS
REPS_REP = ["natives", "deltas_bruts", "reponses_calibrees"]

def sha_file(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed_for(*parts):
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:4], "little")
def traj_seed(pair, y, rep):
    return seed_for("confrontation-generalisation-20261229", pair, f"y{y}", f"rep{rep}")

# ------------------------------------------------------------ générateurs gelés
def generate(pair, y, rep):
    rng = np.random.default_rng(traj_seed(pair, y, rep)); par = {}
    if pair == "chaos_periodique" and y == 0:
        P = rng.uniform(34, 44); ph, ph2 = rng.uniform(0, 2*np.pi, 2)
        sg = rng.uniform(0.35, 0.55); t = np.arange(N)
        x = np.sin(2*np.pi*t/P + ph) + 0.45*np.sin(2*np.pi*t/(P/2.7) + ph2) \
            + rng.normal(0, sg, N)
        par = {"P": P, "phi": ph, "phi2": ph2, "sigma": sg}
    elif pair == "chaos_periodique":
        a, b = rng.uniform(1.30, 1.38), rng.uniform(0.27, 0.33)  # a : erratum 2 gelé
        sg = rng.uniform(0.25, 0.40)
        # Erratum gelé avant résultat : Hénon borné, retirage de la condition
        # initiale (même flux rng) si échappement, 100 tentatives max.
        for attempt in range(1, 101):
            s = np.array([0.1, 0.1]) + rng.normal(0, 0.05, 2); x = np.empty(N)
            bounded = True
            for i in range(500 + N):
                s = np.array([1 - a*s[0]**2 + s[1], b*s[0]])
                if not np.all(np.isfinite(s)) or abs(s[0]) > 10:
                    bounded = False; break
                if i >= 500: x[i-500] = s[0]
            if bounded: break
        assert bounded, "Hénon non borné après 100 tentatives"
        x = x + rng.normal(0, sg, N)
        par = {"a": a, "b": b, "sigma": sg, "attempts": attempt}
    elif pair == "confinement_bistable" and y == 0:
        k = rng.uniform(0.08, 0.15); sg_m = rng.uniform(0.15, 0.30)
        x = np.empty(N); v = 0.0
        for i in range(1000 + N):
            v = v - k*v + math.sqrt(2*k)*rng.normal()
            if i >= 1000: x[i-1000] = v
        x = x + rng.normal(0, sg_m, N); par = {"k": k, "sigma_mesure": sg_m}
    elif pair == "confinement_bistable":
        a = rng.uniform(0.06, 0.10); sg = rng.uniform(0.35, 0.50)
        sg_m = rng.uniform(0.15, 0.30); x = np.empty(N)
        v = float(rng.choice([-1.0, 1.0]))
        for i in range(1000 + N):
            v = v + (a*v - a*v**3) + sg*rng.normal()
            if i >= 1000: x[i-1000] = v
        x = x + rng.normal(0, sg_m, N)
        par = {"a": a, "sigma": sg, "sigma_mesure": sg_m}
    elif pair == "intermittence_oscillation" and y == 0:
        stay = rng.uniform(0.97, 0.99); x = np.empty(N); v = 0.0
        state = int(rng.integers(0, 2))
        for i in range(500 + N):
            if rng.random() > stay: state = 1 - state
            vol = 0.45 if state == 0 else 1.9
            v = 0.35*v + vol*rng.normal()
            if i >= 500: x[i-500] = v
        par = {"stay": stay}
    elif pair == "intermittence_oscillation":
        r = rng.uniform(0.82, 0.92); P = rng.uniform(18, 30)
        c1 = 2*r*math.cos(2*np.pi/P); c2 = -r**2; x = np.empty(N)
        v1 = v2 = 0.0
        for i in range(500 + N):
            v = c1*v1 + c2*v2 + rng.normal(); v2, v1 = v1, v
            if i >= 500: x[i-500] = v
        par = {"r": r, "P": P}
    elif pair == "memoire_longue_courte" and y == 0:
        d = rng.uniform(0.18, 0.32); sg_m = rng.uniform(0.25, 0.45)
        k = np.arange(N//2 + 1); amp = np.zeros_like(k, float)
        amp[1:] = k[1:]**(-d)
        spec = amp * (rng.normal(size=len(k)) + 1j*rng.normal(size=len(k)))
        spec[0] = 0; x = np.fft.irfft(spec, N)
        x = x + rng.normal(0, sg_m*np.std(x), N)
        par = {"d": d, "sigma_mesure_rel": sg_m}
    elif pair == "memoire_longue_courte":
        phi = rng.uniform(0.55, 0.75); th = rng.uniform(-0.35, -0.10)
        sg_m = rng.uniform(0.25, 0.45); x = np.empty(N); v = 0.0; e_prev = 0.0
        for i in range(500 + N):
            e = rng.normal(); v = phi*v + e + th*e_prev; e_prev = e
            if i >= 500: x[i-500] = v
        x = x + rng.normal(0, sg_m*np.std(x), N)
        par = {"phi": phi, "theta": th, "sigma_mesure_rel": sg_m}
    else:
        raise ValueError(pair)
    assert np.all(np.isfinite(x)) and x.std() > 0, (pair, y, rep)
    x = (x - x.mean()) / x.std()
    return x, {k: float(v) for k, v in par.items()}

def baselines(x):
    d = np.diff(x)
    acf1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
    return acf1, float(np.std(d)), float(np.mean(np.abs(d)))

def write_csv(path, rows):
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    os.replace(tmp, path)

def run_cell(args):
    pair, y = args
    path = OUT / f"cellule_{pair}_y{y}.csv"; mpath = OUT / f"meta_{pair}_y{y}.csv"
    if path.exists() and mpath.exists():
        return (pair, y, "déjà fait (checkpoint, non écrasé)", 0.0)
    t0 = time.time(); est = Estimators(); rows, metas = [], []
    for rep in range(REPS):
        x, par = generate(pair, y, rep)
        tid = f"{pair}|y{y}|rep{rep}"
        meta = {"trajectory_id": tid, "pair": pair, "y": y, "replicate": rep,
                "split": "train" if rep < TRAIN_MAX else "test",
                "seed": traj_seed(pair, y, rep), "params": json.dumps(par),
                "series_sha256": hashlib.sha256(np.asarray(x, dtype="<f8").tobytes()).hexdigest()}
        acf1, sd_d, mad_d = baselines(x)
        metas.append({**meta, "acf1": acf1, "sd_diff": sd_d, "mean_abs_diff": mad_d})
        rows += v840a.rows_for_series(est, x, meta, "propre")
        for name in PERTS:
            rng = np.random.default_rng(seed_for(
                "confrontation-generalisation-20261229", "pert", pair, f"y{y}",
                f"rep{rep}", name))
            rows += v840a.rows_for_series(est, v840a.perturb(x, name, rng), meta, name)
    write_csv(mpath, metas); write_csv(path, rows)
    return (pair, y, f"{REPS} trajectoires, {len(rows)} lignes", time.time() - t0)

# ------------------------------------------------------------ modèle hérité Bonn
def sigmoid(z): return 1/(1+np.exp(-np.clip(z, -35, 35)))
def fit(X, y, lam=1.0):
    mu = np.nanmedian(X, axis=0); mu = np.where(np.isfinite(mu), mu, 0)
    Xf = np.where(np.isfinite(X), X, mu); sd = Xf.std(0); sd = np.where(sd > 1e-12, sd, 1)
    Z = np.column_stack([np.ones(len(Z_ := (Xf-mu)/sd)), Z_]); w = np.zeros(Z.shape[1])
    for _ in range(200):
        p = sigmoid(Z@w); g = Z.T@(p-y)/len(y); g[1:] += lam*w[1:]/len(y)
        W = p*(1-p); H = (Z.T*W)@Z/len(y); H[1:, 1:] += lam*np.eye(len(w)-1)/len(y)
        try: step = np.linalg.solve(H + 1e-9*np.eye(len(w)), g)
        except np.linalg.LinAlgError: break
        w -= step
        if np.max(np.abs(step)) < 1e-8: break
    return (mu, sd, w)
def pred(m, X):
    mu, sd, w = m; Xf = np.where(np.isfinite(X), X, mu)
    return sigmoid(np.column_stack([np.ones(len(X)), (Xf-mu)/sd])@w)
def ll(y, p):
    p = np.clip(p, 1e-12, 1-1e-12); return -(y*np.log(p) + (1-y)*np.log(1-p))

def analyse():
    trajs = {}
    for pair in PAIRS:
        for y in (0, 1):
            with open(OUT/f"meta_{pair}_y{y}.csv") as f:
                for r in csv.DictReader(f):
                    trajs[r["trajectory_id"]] = {
                        "pair": pair, "y": int(r["y"]), "rep": int(r["replicate"]),
                        "split": r["split"], "series_sha256": r["series_sha256"],
                        "base": [float(r["acf1"]), float(r["sd_diff"]), float(r["mean_abs_diff"])],
                        "vals": {}}
            with open(OUT/f"cellule_{pair}_y{y}.csv") as f:
                for r in csv.DictReader(f):
                    try: v = float(r["value"]); v = v if math.isfinite(v) else np.nan
                    except Exception: v = np.nan
                    trajs[r["trajectory_id"]]["vals"][(r["estimator"], r["condition"])] = (v, r["status"])
    assert len(trajs) == 960, len(trajs)
    for t in trajs.values(): assert len(t["vals"]) == 84
    hashes = [t["series_sha256"] for t in trajs.values()]
    assert len(set(hashes)) == 960, "séries non distinctes"
    train_all = {t for t, v in trajs.items() if v["split"] == "train"}
    test_all = {t for t, v in trajs.items() if v["split"] == "test"}
    assert not (train_all & test_all) and len(train_all) == len(test_all) == 480

    def delta(t, e, p):
        b, _ = trajs[t]["vals"][(e, "propre")]; v, _ = trajs[t]["vals"][(e, p)]
        return v-b if math.isfinite(b) and math.isfinite(v) else np.nan
    def make_stats(train):
        st, calib = {}, []
        for e in ESTS:
            bv = np.array([trajs[t]["vals"][(e, "propre")][0] for t in train])
            q = np.nanpercentile(bv, [25, 75]); st[("iqr", e)] = q[1]-q[0]
            for p in PERTS:
                d = np.array([delta(t, e, p) for t in train]); d = d[np.isfinite(d)]
                mad = np.median(np.abs(d-np.median(d))) if len(d) else np.nan
                den = 1.4826*mad if math.isfinite(mad) else np.nan
                ok = len(d) >= 30 and math.isfinite(den) and den >= 0.01*st[("iqr", e)] and den > 0
                st[("cal", e, p)] = den if ok else np.nan
                calib.append({"estimator": e, "perturbation": p, "n_train_fini": int(len(d)),
                              "statut": "calibrable" if ok else "non_calibrable"})
        return st, calib
    def features(ids, ests, rep, st):
        out = []
        for t in ids:
            row = []
            for e in ests:
                bv, bs = trajs[t]["vals"][(e, "propre")]
                if rep == "natives":
                    row += [bv, float(not math.isfinite(bv))]
                else:
                    for p in PERTS:
                        d = delta(t, e, p); pv, ps = trajs[t]["vals"][(e, p)]
                        if rep == "deltas_bruts": v = d
                        else:
                            den = st.get(("cal", e, p), np.nan)
                            v = np.clip(d/den, -10, 10) if math.isfinite(d) and math.isfinite(den) else np.nan
                        row += [v, float(not math.isfinite(v)), float(bs != ps)]
            out.append(row)
        return np.array(out, float)
    def folds(n): return [np.array([i for i in range(n) if i % 5 == f]) for f in range(5)]
    def cv_ll(ids, ests, rep, st):
        y = np.array([trajs[t]["y"] for t in ids], float); X = features(ids, ests, rep, st)
        losses = np.zeros(len(ids))
        for f in folds(len(ids)):
            tr = np.setdiff1d(np.arange(len(ids)), f)
            losses[f] = ll(y[f], pred(fit(X[tr], y[tr]), X[f]))
        return float(losses.mean())

    modeles, per_pair_losses, calib_all = [], {}, {}
    for pair in PAIRS:
        ids = lambda split: sorted((t for t, v in trajs.items()
                                    if v["pair"] == pair and v["split"] == split),
                                   key=lambda t: (trajs[t]["y"], trajs[t]["rep"]))
        train, test = ids("train"), ids("test")
        assert len(train) == len(test) == 120 and not (set(train) & set(test))
        ytr = np.array([trajs[t]["y"] for t in train], float)
        yte = np.array([trajs[t]["y"] for t in test], float)
        # baselines simples (secondaires)
        prev = float(np.clip(ytr.mean(), 1e-12, 1-1e-12))
        Xb_tr = np.array([trajs[t]["base"] for t in train]); Xb_te = np.array([trajs[t]["base"] for t in test])
        for arch, p in [("constante", np.full(len(test), prev)),
                        ("simple_acf", pred(fit(Xb_tr, ytr), Xb_te))]:
            modeles.append({"pair": pair, "representation": "simple", "architecture": arch,
                            "selection_train": "-", "n_train": 120, "n_test": 120,
                            "logloss_test": float(ll(yte, p).mean()),
                            "exactitude": float(((p >= .5) == (yte == 1)).mean())})
        for rep in REPS_REP:
            st, calib = make_stats(train); calib_all[f"{pair}|{rep}"] = calib
            cand = {e: cv_ll(train, [e], rep, st) for e in ESTS}
            cand_anch = {a: cv_ll(train, es, rep, st) for a, es in ANCH.items()}
            best = min(ESTS, key=lambda e: cand[e]); best_anch = min(ANCH, key=lambda a: cand_anch[a])
            def get(ests):
                return pred(fit(features(train, ests, rep, st), ytr),
                            features(test, ests, rep, st))
            models = {"meilleur_individuel": (best, get([best])),
                      "meilleure_ancre": (best_anch, get(ANCH[best_anch])),
                      "confrontation_non_collapsante": ("7_estimateurs", get(ESTS))}
            for e in ESTS: models[f"estimateur_seul:{e}"] = (e, get([e]))
            oof = np.zeros((len(train), 4)); test_logits = []
            for j, (a, es) in enumerate(ANCH.items()):
                Xtr = features(train, es, rep, st); Xte = features(test, es, rep, st)
                for f in folds(len(train)):
                    tr = np.setdiff1d(np.arange(len(train)), f)
                    p = np.clip(pred(fit(Xtr[tr], ytr[tr]), Xtr[f]), 1e-9, 1-1e-9)
                    oof[f, j] = np.log(p/(1-p))
                pte = np.clip(pred(fit(Xtr, ytr), Xte), 1e-9, 1-1e-9)
                test_logits.append(np.log(pte/(1-pte)))
            models["superviseur_adaptatif"] = ("empilement_ancres",
                pred(fit(oof, ytr), np.column_stack(test_logits)))
            per_pair_losses[(pair, rep)] = {a: ll(yte, p) for a, (_, p) in models.items()}
            for arch, (sel, p) in models.items():
                modeles.append({"pair": pair, "representation": rep, "architecture": arch,
                                "selection_train": sel, "n_train": 120, "n_test": 120,
                                "logloss_test": float(ll(yte, p).mean()),
                                "exactitude": float(((p >= .5) == (yte == 1)).mean()),
                                "cv5_train_candidats": json.dumps(
                                    {**{f"ind:{k}": v for k, v in cand.items()},
                                     **{f"anch:{k}": v for k, v in cand_anch.items()}})})
        print(pair, "analysée", flush=True)

    rng = np.random.default_rng(20261229); comps = []
    def compare(scope, rep, arch, ref, losses_arch, losses_ref, famille):
        d = losses_arch - losses_ref
        boots = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)])
        lo, hi = np.percentile(boots, [2.5, 97.5])
        verdict = "apport" if hi < -0.02 else ("insuffisant" if lo > -0.02 else "non_concluant")
        comps.append({"scope": scope, "representation": rep, "architecture": arch,
                      "reference": ref, "n_test": int(len(d)),
                      "delta_logloss": float(d.mean()), "ic95_bas": float(lo),
                      "ic95_haut": float(hi),
                      "p_bootstrap_delta_ge_moins_delta_min": float((boots >= -0.02).mean()),
                      "verdict": verdict, "famille": famille, "p_holm": None})
    pooled = {(rep, arch): np.concatenate([per_pair_losses[(pair, rep)][arch] for pair in PAIRS])
              for rep in REPS_REP for arch in
              ["meilleur_individuel", "meilleure_ancre", "confrontation_non_collapsante",
               "superviseur_adaptatif"]}
    for pair in PAIRS:  # primaires par paire
        for rep in REPS_REP:
            L = per_pair_losses[(pair, rep)]
            compare(pair, rep, "confrontation_non_collapsante", "meilleur_individuel",
                    L["confrontation_non_collapsante"], L["meilleur_individuel"], "primaire")
    for rep in REPS_REP:  # primaires poolées
        compare("POOLED", rep, "confrontation_non_collapsante", "meilleur_individuel",
                pooled[(rep, "confrontation_non_collapsante")],
                pooled[(rep, "meilleur_individuel")], "primaire")
    for pair in PAIRS:  # secondaires superviseur
        for rep in REPS_REP:
            L = per_pair_losses[(pair, rep)]
            compare(pair, rep, "superviseur_adaptatif", "meilleur_individuel",
                    L["superviseur_adaptatif"], L["meilleur_individuel"], "secondaire")
    for rep in REPS_REP:
        compare("POOLED", rep, "superviseur_adaptatif", "meilleur_individuel",
                pooled[(rep, "superviseur_adaptatif")], pooled[(rep, "meilleur_individuel")],
                "secondaire")
    for pair in PAIRS:  # secondaires meilleure ancre
        for rep in REPS_REP:
            L = per_pair_losses[(pair, rep)]
            compare(pair, rep, "confrontation_non_collapsante", "meilleure_ancre",
                    L["confrontation_non_collapsante"], L["meilleure_ancre"], "secondaire")

    prim = [c for c in comps if c["famille"] == "primaire"]; assert len(prim) == 15
    order = sorted(prim, key=lambda c: c["p_bootstrap_delta_ge_moins_delta_min"])
    prev = 0
    for i, c in enumerate(order):
        prev = max(prev, min(1, (15-i)*c["p_bootstrap_delta_ge_moins_delta_min"]))
        c["p_holm"] = prev
    par_paire = [c for c in prim if c["scope"] != "POOLED"]
    pool = [c for c in prim if c["scope"] == "POOLED"]
    tenue = (sum(c["verdict"] == "apport" for c in par_paire) >= 8
             and sum(c["verdict"] == "apport" for c in pool) >= 2
             and not any(c["verdict"] == "insuffisant" for c in pool))
    # manquants par estimateur (propre)
    manquants = {e: int(sum(not math.isfinite(t["vals"][(e, "propre")][0])
                            for t in trajs.values())) for e in ESTS}
    resultats = {
        "protocole_sha256": PROTO_SHA, "monolithe_sha256_avant_apres": MONOLITH_SHA,
        "graines": "base 20261229, sha256 par trajectoire/perturbation (voir protocole)",
        "graine_bootstrap": 20261229, "tirages_bootstrap": 2000, "delta_min_nat": 0.02,
        "n_trajectoires": 960, "n_points": N, "lignes_estimateurs": 960*84,
        "paires": PAIRS, "representations": REPS_REP,
        "checkpoints_sha256": {f"{pair}_y{y}": sha_file(OUT/f"cellule_{pair}_y{y}.csv")
                               for pair in PAIRS for y in (0, 1)},
        "meta_sha256": {f"{pair}_y{y}": sha_file(OUT/f"meta_{pair}_y{y}.csv")
                        for pair in PAIRS for y in (0, 1)},
        "manquants_propre_par_estimateur": manquants,
        "non_calibrables_par_paire_rep": {k: sum(c["statut"] == "non_calibrable" for c in v)
                                          for k, v in calib_all.items()},
        "comparaisons": comps, "modeles": modeles,
        "verdicts_primaires_par_paire": {v: sum(c["verdict"] == v for c in par_paire)
                                        for v in ["apport", "insuffisant", "non_concluant"]},
        "verdicts_primaires_poolees": {v: sum(c["verdict"] == v for c in pool)
                                      for v in ["apport", "insuffisant", "non_concluant"]},
        "tenue_globale_gelee": bool(tenue),
        "critere_tenue": ">=8/12 apports par paire ET >=2/3 apports poolés ET 0 insuffisant poolé",
    }
    (OUT/"resultats.json").write_text(json.dumps(resultats, indent=1, ensure_ascii=False))
    with open(OUT/"comparaisons.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(comps[0].keys())); w.writeheader(); w.writerows(comps)
    with open(OUT/"modeles.csv", "w", newline="") as f:
        keys = ["pair", "representation", "architecture", "selection_train", "n_train",
                "n_test", "logloss_test", "exactitude"]
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore"); w.writeheader(); w.writerows(modeles)
    print(json.dumps({"par_paire": resultats["verdicts_primaires_par_paire"],
                      "poolees": resultats["verdicts_primaires_poolees"],
                      "tenue": tenue, "manquants": manquants}))
    for c in comps:
        print(c["famille"][:4], c["scope"], c["representation"], c["architecture"],
              "vs", c["reference"], round(c["delta_logloss"], 4),
              round(c["ic95_bas"], 4), round(c["ic95_haut"], 4), c["verdict"],
              "p", c["p_bootstrap_delta_ge_moins_delta_min"], "holm", c["p_holm"])

if __name__ == "__main__":
    assert sha_file(OUT/"PROTOCOLE_GELE.md") == PROTO_SHA, "protocole modifié après gel"
    assert sha_file(OUT/"ERRATUM_GELE.md") == ERRATUM_SHA, "erratum modifié après gel"
    assert sha_file(OUT/"ERRATUM2_GELE.md") == ERRATUM2_SHA, "erratum 2 modifié après gel"
    assert sha_file(MONOLITH) == MONOLITH_SHA, "monolithe différent avant calcul"
    t0 = time.time()
    cells = [(pair, y) for pair in PAIRS for y in (0, 1)]
    with ProcessPoolExecutor(max_workers=2) as ex:
        for pair, y, msg, dt in ex.map(run_cell, cells):
            print(f"[{time.strftime('%H:%M:%S')}] {pair} y{y} : {msg} ({dt:.1f} s)", flush=True)
    print(f"estimateurs terminés en {time.time()-t0:.1f} s", flush=True)
    analyse()
    assert sha_file(MONOLITH) == MONOLITH_SHA, "monolithe modifié pendant le lot"
    print("monolithe intact après calcul", MONOLITH_SHA)
