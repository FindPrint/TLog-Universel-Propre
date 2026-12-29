#!/usr/bin/env python3
"""Analyse Bonn selon le protocole gelé du 22 déc. 2026 (SHA d7cd5acf...).

Chaîne héritée V8.40-B (v840b.py, SHA 7e85567a...) reprise telle quelle :
représentations, architectures, logistique L2 lambda=1, standardisation et
imputation train, sélection CV5 train, seuil delta_min=0,02 nat, bootstrap
apparié 2000 tirages, Holm sur 16 comparaisons primaires.
Adaptations Bonn imposées par le gel du 22 déc. (rien d'autre) :
- cibles : intra-famille poolée (C vs E, D vs E ; répliques 0-49 train,
  50-99 test par paire) et transfert proche poolé (train C vs E -> test
  D vs E, et inverse) ; évaluation par paire/direction et poolée
  (poolée = concaténation des pertes test des deux sous-évaluations,
  E test réutilisé dans les deux, nommé comme limite) ;
- graine bootstrap unique 20261222, un seul flux default_rng, ordre
  d'itération hérité (cible, représentation, architecture, référence) ;
- secondaire hors Holm : vs meilleure_ancre (hérité) et transfert lointain
  confondu A/B vs E (même découpage répliques 0-49/50-99, colonne split
  des checkpoints), rapporté séparément, aucun verdict primaire.
- bras calibration locale k=10 : NON exécuté, règle de tirage absente du
  gel (voir rapport, élément manquant nommé, non remplacé).
Aucun d_null, d_ref, résultante ni T_log. Aucune conclusion clinique.
"""
import csv, json, math, hashlib
from pathlib import Path
import numpy as np

SRC = Path("/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/hidden_files/bonn-v840-2026-12-22")
OUT = Path(__file__).resolve().parent
PERTS = ["scale_x10","affine","asinh","noise10","noise25","drop10","drop25","permutation","reversal","trend","rupture"]
ESTS = ["beta","delta_alpha","higuchi","d1_m3","d1_m5","lb_m3","lb_m5"]
ANCH = {"reference_null":["beta","delta_alpha"],"saturation":["higuchi"],"criticite":["d1_m3","d1_m5"],"divergence":["lb_m3","lb_m5"]}
REPS = ["natives","deltas_bruts","deltas_relatifs","reponses_calibrees"]
ARCHS = ["confrontation_non_collapsante","superviseur_adaptatif"]

def fn(s):
    try:
        v = float(s); return v if math.isfinite(v) else np.nan
    except Exception:
        return np.nan

trajs = {}
for ens in "ABCDE":
    with open(SRC/"checkpoints"/f"ensemble_{ens}.csv") as f:
        for r in csv.DictReader(f):
            t = trajs.setdefault(r["trajectory_id"], {"family":r["family"],"split":r["split"],
                                 "y":int(r["y"]),"rep":int(r["replicate"]),"vals":{}})
            t["vals"][(r["estimator"],r["condition"])] = (fn(r["value"]), r["status"])
assert len(trajs) == 500, len(trajs)
for t in trajs.values():
    assert len(t["vals"]) == 84, len(t["vals"])  # 7 estimateurs x 12 conditions

def delta(t,e,p):
    b,_ = trajs[t]["vals"][(e,"propre")]; v,_ = trajs[t]["vals"][(e,p)]
    return v-b if math.isfinite(b) and math.isfinite(v) else np.nan

def sigmoid(z): return 1/(1+np.exp(-np.clip(z,-35,35)))
def fit(X,y,lam=1.0):
    mu = np.nanmedian(X,axis=0); mu = np.where(np.isfinite(mu),mu,0)
    Xf = np.where(np.isfinite(X),X,mu); sd = Xf.std(0); sd = np.where(sd>1e-12,sd,1)
    Z = (Xf-mu)/sd; Z = np.column_stack([np.ones(len(Z)),Z]); w = np.zeros(Z.shape[1])
    for _ in range(200):
        p = sigmoid(Z@w); g = Z.T@(p-y)/len(y); g[1:] += lam*w[1:]/len(y)
        W = p*(1-p); H = (Z.T*W)@Z/len(y); H[1:,1:] += lam*np.eye(len(w)-1)/len(y)
        try: step = np.linalg.solve(H+1e-9*np.eye(len(w)),g)
        except np.linalg.LinAlgError: break
        w -= step
        if np.max(np.abs(step)) < 1e-8: break
    return (mu,sd,w)
def pred(m,X):
    mu,sd,w = m; Xf = np.where(np.isfinite(X),X,mu)
    Z = np.column_stack([np.ones(len(X)),(Xf-mu)/sd]); return sigmoid(Z@w)
def ll(y,p):
    p = np.clip(p,1e-12,1-1e-12); return -(y*np.log(p)+(1-y)*np.log(1-p))

def features(ids,ests,rep,stats):
    out = []
    for t in ids:
        row = []
        for e in ests:
            bv,bs = trajs[t]["vals"][(e,"propre")]
            if rep == "natives":
                row += [bv, float(not math.isfinite(bv))]
            else:
                for p in PERTS:
                    d = delta(t,e,p); pv,ps = trajs[t]["vals"][(e,p)]
                    if rep == "deltas_bruts": v = d
                    elif rep == "deltas_relatifs":
                        v = np.clip(d/stats[("iqr",e)],-10,10) if math.isfinite(d) and stats[("iqr",e)]>0 else np.nan
                    else:
                        den = stats.get(("cal",e,p),np.nan)
                        v = np.clip(d/den,-10,10) if math.isfinite(d) and math.isfinite(den) else np.nan
                    row += [v, float(not math.isfinite(v)), float(bs!=ps)]
        out.append(row)
    return np.array(out,float)

def make_stats(train):
    st = {}; calib = []
    for e in ESTS:
        bv = np.array([trajs[t]["vals"][(e,"propre")][0] for t in train])
        q = np.nanpercentile(bv,[25,75]); st[("iqr",e)] = q[1]-q[0]
        for p in PERTS:
            d = np.array([delta(t,e,p) for t in train]); d = d[np.isfinite(d)]
            mad = np.median(np.abs(d-np.median(d))) if len(d) else np.nan
            den = 1.4826*mad if math.isfinite(mad) else np.nan
            ok = len(d)>=30 and math.isfinite(den) and den>=0.01*st[("iqr",e)] and den>0
            st[("cal",e,p)] = den if ok else np.nan
            calib.append({"estimator":e,"perturbation":p,"n_train_fini":int(len(d)),
                          "denominateur":float(den) if math.isfinite(den) else None,
                          "iqr":float(st[("iqr",e)]),"statut":"calibrable" if ok else "non_calibrable"})
    return st, calib

# cache features (mêmes valeurs, aucun changement numérique)
_fcache = {}
def feat(ids,ests,rep,st,tag):
    k = (tag,rep,tuple(ests))
    if k not in _fcache: _fcache[k] = features(ids,ests,rep,st)
    return _fcache[k]

def cv_ll(ids,ests,rep,st,tag):
    y = np.array([trajs[t]["y"] for t in ids],float); X = feat(ids,ests,rep,st,tag+"tr")
    losses = np.zeros(len(ids)); idx = np.arange(len(ids))
    for f in [idx[i::5] for i in range(5)]:
        tr = np.setdiff1d(idx,f); m = fit(X[tr],y[tr]); losses[f] = ll(y[f],pred(m,X[f]))
    return losses.mean(), losses

def eval_arch(train,test,rep,tag):
    st,calib = make_stats(train)
    ytr = np.array([trajs[t]["y"] for t in train],float)
    yte = np.array([trajs[t]["y"] for t in test],float)
    cand = {}
    for e in ESTS: cand[("ind",e)] = cv_ll(train,[e],rep,st,tag)[0]
    for a,es in ANCH.items(): cand[("anch",a)] = cv_ll(train,es,rep,st,tag)[0]
    best_ind = min(ESTS,key=lambda e:cand[("ind",e)])
    best_anch = min(ANCH,key=lambda a:cand[("anch",a)])
    models = {}
    def get(ests):
        Xtr = feat(train,ests,rep,st,tag+"tr"); Xte = feat(test,ests,rep,st,tag+"te")
        return pred(fit(Xtr,ytr),Xte)
    models["meilleur_individuel"] = (best_ind, get([best_ind]))
    models["meilleure_ancre"] = (best_anch, get(ANCH[best_anch]))
    models["confrontation_non_collapsante"] = ("7_estimateurs", get(ESTS))
    oof = np.zeros((len(train),4)); test_logits = []
    for j,(a,es) in enumerate(ANCH.items()):
        Xtr = feat(train,es,rep,st,tag+"tr"); Xte = feat(test,es,rep,st,tag+"te")
        idx = np.arange(len(train))
        for f in [idx[i::5] for i in range(5)]:
            tr = np.setdiff1d(idx,f)
            p = np.clip(pred(fit(Xtr[tr],ytr[tr]),Xtr[f]),1e-9,1-1e-9)
            oof[f,j] = np.log(p/(1-p))
        pte = np.clip(pred(fit(Xtr,ytr),Xte),1e-9,1-1e-9)
        test_logits.append(np.log(pte/(1-pte)))
    sm = fit(oof,ytr,lam=1.0)
    models["superviseur_adaptatif"] = ("empilement_ancres", pred(sm,np.column_stack(test_logits)))
    return models, yte, {f"{k[0]}:{k[1]}":float(v) for k,v in cand.items()}, calib

def ids(fams, reps):
    return sorted(t for t in trajs if trajs[t]["family"] in fams and trajs[t]["rep"] in reps)

TR, TE = range(0,50), range(50,100)
CIBLES = {
 "intra_famille_pooled": [("C_vs_E", ids("CE",TR), ids("CE",TE)),
                          ("D_vs_E", ids("DE",TR), ids("DE",TE))],
 "transfert_proche_pooled": [("train_CvsE_test_DvsE", ids("CE",TR), ids("DE",TE)),
                             ("train_DvsE_test_CvsE", ids("DE",TR), ids("CE",TE))],
 "transfert_lointain_confondu_secondaire": [("A_vs_E", ids("AE",TR), ids("AE",TE)),
                                            ("B_vs_E", ids("BE",TR), ids("BE",TE))],
}

rng = np.random.default_rng(20261222)
modeles, comps, calib_all = [], [], {}
for cible, subs in CIBLES.items():
    for rep in REPS:
        pooled_losses, pooled_p, pooled_y, selections = {}, {}, [], {}
        for nom, train, test in subs:
            models, yte, cand, calib = eval_arch(train, test, rep, f"{cible}|{nom}|")
            calib_all[f"{cible}|{nom}|{rep}"] = calib
            selections[nom] = {a: models[a][0] for a in models}
            pooled_y.append(yte)
            for arch,(sel,p) in models.items():
                pooled_losses.setdefault(arch,[]).append(ll(yte,p))
                pooled_p.setdefault(arch,[]).append(p)
                modeles.append({"cible":cible,"sous_evaluation":nom,"representation":rep,
                    "architecture":arch,"selection_train":sel,"n_train":len(train),"n_test":len(test),
                    "logloss_test":float(ll(yte,p).mean()),
                    "exactitude":float(((p>=.5)==(yte==1)).mean()),
                    "cv5_train_candidats":cand})
        ypool = np.concatenate(pooled_y)
        losses = {a: np.concatenate(v) for a,v in pooled_losses.items()}
        for arch in losses:
            p = np.concatenate(pooled_p[arch])
            modeles.append({"cible":cible,"sous_evaluation":"POOLED","representation":rep,
                "architecture":arch,"selection_train":json.dumps({n:selections[n][arch] for n,_tr,_te in subs}),
                "n_train":None,"n_test":int(len(ypool)),
                "logloss_test":float(losses[arch].mean()),
                "exactitude":float(((p>=.5)==(ypool==1)).mean())})
        for arch in ARCHS:
            for ref in ["meilleur_individuel","meilleure_ancre"]:
                d = losses[arch]-losses[ref]
                boots = np.array([d[rng.integers(0,len(d),len(d))].mean() for _ in range(2000)])
                lo,hi = np.percentile(boots,[2.5,97.5])
                pval = float((boots>=-0.02).mean())
                verdict = "apport" if hi<-0.02 else ("insuffisant" if lo>-0.02 else "non_concluant")
                primaire = (cible in ("intra_famille_pooled","transfert_proche_pooled")
                            and ref=="meilleur_individuel")
                comps.append({"cible":cible,"representation":rep,"architecture":arch,"reference":ref,
                    "n_test_pooled":int(len(d)),"delta_logloss":float(d.mean()),
                    "ic95_bas":float(lo),"ic95_haut":float(hi),
                    "p_bootstrap_delta_ge_moins_delta_min":pval,"verdict":verdict,
                    "famille":"primaire" if primaire else "secondaire","p_holm":None})
        print(cible, rep, {a:round(float(losses[a].mean()),4) for a in losses}, flush=True)

prim = [c for c in comps if c["famille"]=="primaire"]
assert len(prim) == 16, len(prim)
order = sorted(prim, key=lambda c:c["p_bootstrap_delta_ge_moins_delta_min"])
m = len(order); prev = 0
for i,c in enumerate(order):
    adj = min(1,(m-i)*c["p_bootstrap_delta_ge_moins_delta_min"]); prev = max(prev,adj); c["p_holm"] = prev

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
resultats = {
 "protocole": {"fichier":"PROTOCOLE_GELE_BONN_2026-12-22.md",
   "sha256": sha(SRC/"PROTOCOLE_GELE_BONN_2026-12-22.md"),
   "chaine_heritee":"v840b.py","sha256_v840b":"7e85567a165d7b907f64219d1380fa547a5374a9c1e13613ff924477a69558bb"},
 "checkpoints_sha256": {e: sha(SRC/"checkpoints"/f"ensemble_{e}.csv") for e in "ABCDE"},
 "audit_fenetres": json.loads((SRC/"resultats"/"audit_fenetres.json").read_text()),
 "graine_bootstrap": 20261222, "tirages_bootstrap": 2000, "delta_min_nat": 0.02,
 "n_trajectoires": 500, "lignes_estimateurs": 42000,
 "comparaisons": comps, "modeles": modeles,
 "calibrabilite": calib_all,
 "non_calibrables_par_sous_evaluation": {k: sum(c["statut"]=="non_calibrable" for c in v)
                                        for k,v in calib_all.items()},
 "verdicts_primaires": {v: sum(c["verdict"]==v for c in prim)
                       for v in ["apport","insuffisant","non_concluant"]},
 "bras_k10": "non exécuté : règle de tirage absente du gel (manquant nommé)",
}
(OUT/"resultats.json").write_text(json.dumps(resultats,indent=1,ensure_ascii=False))
with open(OUT/"comparaisons.csv","w",newline="") as f:
    w = csv.DictWriter(f,fieldnames=list(comps[0].keys())); w.writeheader(); w.writerows(comps)
print(json.dumps(resultats["verdicts_primaires"]))
for c in prim:
    print("PRIM",c["cible"],c["representation"],c["architecture"],
          round(c["delta_logloss"],4),round(c["ic95_bas"],4),round(c["ic95_haut"],4),
          c["verdict"],"p",c["p_bootstrap_delta_ge_moins_delta_min"],"holm",c["p_holm"])
for c in comps:
    if c["famille"]=="secondaire":
        print("SEC",c["cible"],c["representation"],c["architecture"],"vs",c["reference"],
              round(c["delta_logloss"],4),round(c["ic95_bas"],4),round(c["ic95_haut"],4),c["verdict"])
