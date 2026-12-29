#!/usr/bin/env python3
import json, os, glob
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
FAM = {"C2": ["Higuchi", "Katz", "Petrosian", "Sevcik", "BoxCounting", "DFA_Dim", "PermutationEntropy"],
       "C3": ["InformationD1", "TwoNN", "VisibilityGraph", "FisherInfo"],
       "C5": ["LevinaBickel", "PCAIntrinsic95", "LocalPCA", "GraphDimension", "MFA_Dim", "LZ76_Witness"],
       "C6": ["SpectralBeta", "SpectralR2", "SpectralDimensionBruteInfo", "Hurst", "HurstRS_Raw",
              "SampleEn", "MaxLyapunov", "MultifractalDeltaAlpha", "SingularityFmax"]}
FIELDS26 = [f for v in FAM.values() for f in v]
DYN = ["LINEAIRE", "NON_LINEAIRE", "MIXTE"]

def load(split):
    return [json.load(open(p)) for p in sorted(glob.glob(os.path.join(BASE, "records", split + "_*.json")))]

def feats(rec, fields):
    d = rec["fields_micro"]
    return np.array([d.get(f) if isinstance(d.get(f), (int, float)) else np.nan for f in fields], float)

class Centroid:
    def fit(self, X, y, labels):
        self.labels = labels; self.med = np.nanmedian(X, axis=0)
        q = np.nanpercentile(X, [25, 75], axis=0)
        self.iqr = np.where(q[1] - q[0] > 1e-9, q[1] - q[0], 1.0)
        Z = self.tr(X); self.cent = {l: Z[y == l].mean(axis=0) for l in labels}; return self
    def tr(self, X):
        X = np.where(np.isfinite(X), X, self.med); return np.clip((X - self.med) / self.iqr, -8, 8)
    def pred(self, X):
        Z = self.tr(X)
        ds = np.column_stack([np.sqrt(np.mean((Z - self.cent[l]) ** 2, axis=1)) for l in self.labels])
        return np.array([self.labels[i] for i in np.argmin(ds, axis=1)])

def bal_acc(y, pred, labels=DYN):
    return float(np.mean([np.mean(pred[y == l] == l) if np.sum(y == l) else 0.0 for l in labels]))

def auc_ties(scores, y):
    scores = np.asarray(scores, float); y = np.asarray(y, bool)
    order = np.argsort(scores, kind="mergesort"); ranks = np.empty(len(scores), float)
    s = scores[order]; i = 0; r = np.arange(1, len(scores) + 1, dtype=float)
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]: j += 1
        if j > i: r[i:j + 1] = r[i:j + 1].mean()
        i = j + 1
    ranks[order] = r
    n1, n0 = y.sum(), (~y).sum()
    return float((ranks[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else None

def main():
    train = load("connu"); test_all = load("reserve")
    test = [r for r in test_all if r["scorable"]]
    abst_design = [r for r in test_all if not r["scorable"]]
    assert len(train) == 72 and len(test_all) == 54 and len(test) == 36 and len(abst_design) == 18, \
        (len(train), len(test_all), len(test), len(abst_design))
    ytr = np.array([r["dyn"] for r in train]); yte = np.array([r["dyn"] for r in test])
    out = {"n_connu": 72, "n_reserve_total": 54, "n_reserve_scorable": 36,
           "n_reserve_abstention_conception": 18, "champs26": FIELDS26, "familles": FAM,
           "echelle_primaire": "micro"}
    fam_pred = {}
    out["familles_dyn"] = {}
    for fam, fields in FAM.items():
        clf = Centroid().fit(np.array([feats(r, fields) for r in train]), ytr, DYN)
        pred = clf.pred(np.array([feats(r, fields) for r in test])); fam_pred[fam] = pred
        out["familles_dyn"][fam] = {"bal_acc": bal_acc(yte, pred),
            "confusion": {l: {p: int(np.sum((yte == l) & (pred == p))) for p in DYN} for l in DYN}}
    vote = []
    for i in range(len(test)):
        votes = [fam_pred[f][i] for f in FAM]
        counts = {l: votes.count(l) for l in set(votes)}
        top = max(counts.values()); winners = [l for l, c in counts.items() if c == top]
        vote.append(winners[0] if len(winners) == 1 else "ABSTENTION")
    vote = np.array(vote); mask = vote != "ABSTENTION"
    out["vote_familles"] = {
        "bal_acc_abstention_erreur": bal_acc(yte, vote),
        "bal_acc_non_abstention": bal_acc(yte[mask], vote[mask]) if mask.any() else 0.0,
        "abstention_scorable": float(np.mean(~mask)),
        "confusion": {l: {p: int(np.sum((yte == l) & (vote == p))) for p in DYN + ["ABSTENTION"]} for l in DYN},
        "predictions": [{"system": r["system"], "dyn": r["dyn"], "declaration": r["declaration"],
                         "obs_name": r["obs_name"], "seed": r["seed"], "pred": str(vote[i]),
                         "votes_familles": {f: str(fam_pred[f][i]) for f in FAM}}
                        for i, r in enumerate(test)]}
    # porte 1b : faux non-lineaire sur lineaire + reponse monotone
    cell = np.array([r["dyn"] == "LINEAIRE" and r["declaration"] == "MONOTONE" for r in test])
    cell_na = cell & mask
    faux = float(np.mean(vote[cell_na] != "LINEAIRE")) if cell_na.any() else 1.0
    out["cellule_lineaire_monotone"] = {"n": int(cell.sum()), "n_non_abstention": int(cell_na.sum()),
                                        "faux_nonlin_mixte": faux,
                                        "preds": vote[cell].tolist()}
    # invariance reponse
    out["invariance"] = {}
    for decl in ["LINEAIRE", "MONOTONE"]:
        m = np.array([r["declaration"] == decl for r in test])
        out["invariance"][decl] = {"n": int(m.sum()), "bal_acc_abstention_erreur": bal_acc(yte[m], vote[m]),
                                   "abstention": float(np.mean(vote[m] == "ABSTENTION"))}
    # estimateurs seuls + C1/C4
    seuls = {}
    for f in FIELDS26:
        clf = Centroid().fit(np.array([feats(r, [f]) for r in train]), ytr, DYN)
        seuls[f] = bal_acc(yte, clf.pred(np.array([feats(r, [f]) for r in test])))
    out["estimateurs_seuls_dyn"] = dict(sorted(seuls.items(), key=lambda kv: -kv[1]))
    for cls in ["c1", "c4"]:
        keys = list(train[0][cls].keys())
        Xtr = np.array([[r[cls].get(k) if isinstance(r[cls].get(k), (int, float)) else np.nan for k in keys] for r in train], float)
        Xte = np.array([[r[cls].get(k) if isinstance(r[cls].get(k), (int, float)) else np.nan for k in keys] for r in test], float)
        out[cls.upper() + "_direct_dyn"] = {"bal_acc": bal_acc(yte, Centroid().fit(Xtr, ytr, DYN).pred(Xte))}
    # baseline lineaire
    bf = ["lag1", "ar5_r2", "diff_ratio", "trend_slope", "skew"]
    Xtr = np.array([[r["baselines"][f] for f in bf] for r in train], float)
    Xte = np.array([[r["baselines"][f] for f in bf] for r in test], float)
    bpred = Centroid().fit(Xtr, ytr, DYN).pred(Xte)
    out["baseline_lineaire_dyn"] = {"bal_acc": bal_acc(yte, bpred),
        "confusion": {l: {p: int(np.sum((yte == l) & (bpred == p))) for p in DYN} for l in DYN}}
    # IAAFT meso gaussianise, score mediane des proportions de familles
    scores, fam_scores = [], {f: [] for f in FAM}
    for r in test:
        real = r["fields_meso"]; props = []
        for fam, fields in FAM.items():
            hits = tot = 0
            for f in fields:
                vals = [s.get(f) for s in r["iaaft_meso"] if isinstance(s.get(f), (int, float))]
                rv = real.get(f)
                if isinstance(rv, (int, float)) and len(vals) >= 2:
                    med = np.median(vals); mad = np.median(np.abs(np.array(vals) - med)) * 1.4826 + 1e-9
                    hits += abs(rv - med) / mad > 2; tot += 1
            prop = hits / tot if tot else 0.0; props.append(prop); fam_scores[fam].append(prop)
        scores.append(float(np.median(props)))
    scores = np.array(scores)
    out["iaaft"] = {"auc_dyn_nonlin_mixte_vs_lineaire_scorable": auc_ties(scores, yte != "LINEAIRE"),
        "score_median_par_dyn_declaration": {
            d + "|" + decl: float(np.median(scores[[i for i, r in enumerate(test)
                                                     if r["dyn"] == d and r["declaration"] == decl]]))
            for d in DYN for decl in ["LINEAIRE", "MONOTONE"]},
        "familles_score_median": {f: float(np.median(v)) for f, v in fam_scores.items()}}
    # manquants champs declares, records lus
    lus = train + test; miss = tot = 0; par_champ = {}
    for f in FIELDS26:
        m_ = sum(not isinstance(r["fields_micro"].get(f), (int, float)) for r in lus)
        par_champ[f] = m_; miss += m_; tot += len(lus)
    out["manquants"] = {"manquants": miss, "total": tot, "fraction": miss / tot, "par_champ": par_champ}
    abst_rate_design = float(np.mean([r["fields_micro"] is None for r in abst_design]))
    inv = out["invariance"]
    portes = {
        "1a_abstention_non_declaree_non_monotone_100pct": abst_rate_design == 1.0,
        "1b_faux_nonlin_lineaire_monotone<=0.25": faux <= 0.25,
        "2_dyn_vote_bal_acc>=0.60": out["vote_familles"]["bal_acc_abstention_erreur"] >= 0.60,
        "3_vote>=baseline+0.05": out["vote_familles"]["bal_acc_abstention_erreur"] >= out["baseline_lineaire_dyn"]["bal_acc"] + 0.05,
        "4_abstention_scorable<=0.40": out["vote_familles"]["abstention_scorable"] <= 0.40,
        "5_invariance_reponse": (inv["LINEAIRE"]["bal_acc_abstention_erreur"] >= 0.55 and
                                 inv["MONOTONE"]["bal_acc_abstention_erreur"] >= 0.55 and
                                 abs(inv["LINEAIRE"]["bal_acc_abstention_erreur"] -
                                     inv["MONOTONE"]["bal_acc_abstention_erreur"]) <= 0.20),
        "6_iaaft_auc>=0.70": (out["iaaft"]["auc_dyn_nonlin_mixte_vs_lineaire_scorable"] or 0) >= 0.70,
        "7_manquants<=0.05": out["manquants"]["fraction"] <= 0.05,
    }
    out["portes"] = {"valeurs": {
        "abstention_conception": abst_rate_design, "faux_nonlin_lineaire_monotone": faux,
        "dyn_vote_bal_acc": out["vote_familles"]["bal_acc_abstention_erreur"],
        "dyn_vote_bal_acc_non_abstention": out["vote_familles"]["bal_acc_non_abstention"],
        "baseline_dyn": out["baseline_lineaire_dyn"]["bal_acc"],
        "abstention_scorable": out["vote_familles"]["abstention_scorable"],
        "invariance_lineaire": inv["LINEAIRE"]["bal_acc_abstention_erreur"],
        "invariance_monotone": inv["MONOTONE"]["bal_acc_abstention_erreur"],
        "iaaft_auc": out["iaaft"]["auc_dyn_nonlin_mixte_vs_lineaire_scorable"],
        "manquants_fraction": out["manquants"]["fraction"]},
        "tenues": portes, "toutes_tenues": bool(all(portes.values()))}
    with open(os.path.join(BASE, "resultats.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(json.dumps(out["portes"], indent=1, ensure_ascii=False))
    print("familles", {f: round(out["familles_dyn"][f]["bal_acc"], 3) for f in FAM})
    print("confusion", out["vote_familles"]["confusion"])
    print("meilleurs seuls", list(out["estimateurs_seuls_dyn"].items())[:5])
    print("C1/C4", out["C1_direct_dyn"], out["C4_direct_dyn"], "manquants", out["manquants"]["fraction"])

if __name__ == "__main__": main()
