#!/usr/bin/env python3
"""Confirmation apport PTB-XL selon PROTOCOLE_GELE.md (gele avant download)."""
import ast, csv, hashlib, io, json, math, os, pathlib, re, subprocess, sys, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MONO = ROOT / "monolith" / "TLog_Universel_Propre.py"
BASE = "https://physionet.org/files/ptb-xl/1.0.3/"
TRAITS = ["log_rms", "log_spectral_centroid", "spectral_entropy",
          "band_ratio_ecg", "hjorth_mobility", "zero_cross_rate",
          "log_mean_abs_diff"]
SCORE_TRAITS = TRAITS[1:]
FAMILIES = [["log_rms"], ["log_spectral_centroid", "spectral_entropy",
            "band_ratio_ecg"], ["hjorth_mobility", "zero_cross_rate",
            "log_mean_abs_diff"]]
SEED = "20261229"

def sha(b): return hashlib.sha256(b).hexdigest()
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TLog-research/2.12"})
    last = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            last = e
    raise last

def auc(s, y):
    s = np.asarray(s, float); y = np.asarray(y, int)
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s), float); ranks[order] = np.arange(1, len(s)+1)
    sv = s[order]; rs = ranks[order]; i = 0
    while i < len(sv):
        j = i
        while j+1 < len(sv) and sv[j+1] == sv[i]: j += 1
        if j > i: rs[i:j+1] = rs[i:j+1].mean()
        i = j+1
    ranks[order] = rs
    n1 = int((y == 1).sum()); n0 = int((y == 0).sum())
    return float((ranks[y == 1].sum() - n1*(n1+1)/2) / (n1*n0))

def traits(x, sr):
    xc = x - x.mean(); rms = float(np.sqrt(np.mean(xc*xc)))
    y = xc / rms; yc = y - y.mean()
    spec = np.abs(np.fft.rfft(yc * np.hanning(len(yc))))**2
    freqs = np.fft.rfftfreq(len(yc), d=1.0/sr)
    m = freqs >= 0.5; f = freqs[m]; p_pow = spec[m]; total = p_pow.sum()
    centroid = float((f*p_pow).sum()/total); p = p_pow/total
    entropy = float(-(p*np.log(p+1e-12)).sum()/math.log(len(p)))
    band = float(p_pow[(f >= 5) & (f <= 15)].sum() /
                 p_pow[(f >= 0.5) & (f <= 45)].sum())
    d = np.diff(y)
    return [math.log(rms), math.log(centroid), entropy, band,
            float(np.sqrt(np.var(d)/np.var(y))),
            float(np.mean(np.diff(np.sign(yc)) != 0)),
            float(math.log(np.mean(np.abs(d))))]

def logistic_fit(X, y, lam=1.0):
    X = np.asarray(X, float); y = np.asarray(y, float)
    Xd = np.column_stack([np.ones(len(X)), X]); w = np.zeros(Xd.shape[1])
    pen = np.ones(Xd.shape[1]); pen[0] = 0
    def obj(wv):
        z = Xd @ wv
        return float(np.sum(np.logaddexp(0, z)-y*z) + .5*lam*np.sum(pen*wv**2))
    o = obj(w); it_done = 0
    for it in range(100):
        it_done = it+1; z = Xd @ w; p = 1/(1+np.exp(-z))
        grad = Xd.T @ (p-y) + lam*pen*w
        hess = (Xd.T*(p*(1-p))) @ Xd + lam*np.diag(pen)
        step = np.linalg.solve(hess, grad); t = 1.0
        while t > 1e-12:
            wn = w-t*step; on = obj(wn)
            if on <= o: break
            t /= 2
        delta = float(np.max(np.abs(wn-w))); w, o = wn, on
        if delta < 1e-10: break
    z = Xd @ w; p = 1/(1+np.exp(-z)); grad = Xd.T @ (p-y)+lam*pen*w
    return w, {"iterations": it_done, "objectif": o,
               "norme_gradient_max": float(np.max(np.abs(grad)))}

def predict(X, w):
    X = np.asarray(X, float)
    return np.column_stack([np.ones(len(X)), X]) @ w

def parse_header(text):
    lines = [l for l in text.splitlines() if l and not l.startswith("#")]
    first = lines[0].split(); n_sig = int(first[1]); sr = float(first[2])
    sig = []
    for line in lines[1:1+n_sig]:
        parts = line.split()
        gain_part = parts[2]
        m = re.match(r"([0-9.eE+-]+)(?:\((-?[0-9.eE+-]+)\))?", gain_part)
        gain = float(m.group(1)); baseline = float(m.group(2) or 0)
        sig.append({"file": parts[0], "format": parts[1], "gain": gain,
                    "baseline": baseline, "lead": parts[-1]})
    return sr, sig

def main():
    meta = {}
    for name in ("ptbxl_database.csv", "scp_statements.csv"):
        b = fetch(BASE+name); meta[name] = {"octets": len(b), "sha256": sha(b)}
        (HERE/name).write_bytes(b)
        print(name, len(b), meta[name]["sha256"], flush=True)
    scp_rows = list(csv.DictReader(io.StringIO((HERE/"scp_statements.csv").read_text())))
    code_key = list(scp_rows[0].keys())[0]
    diag_class = {}
    for r in scp_rows:
        try: is_diag = float(r.get("diagnostic") or 0) == 1
        except Exception: is_diag = str(r.get("diagnostic")).strip() == "1"
        if is_diag and r.get("diagnostic_class"):
            diag_class[r[code_key]] = r["diagnostic_class"]
    db = list(csv.DictReader(io.StringIO((HERE/"ptbxl_database.csv").read_text())))
    eligible = []; excluded_label = Counter()
    for r in db:
        try: codes = ast.literal_eval(r["scp_codes"])
        except Exception: codes = {}
        supers = {diag_class[c] for c in codes if c in diag_class}
        if supers == {"MI"}: label = 1
        elif supers == {"NORM"}: label = 0
        else:
            excluded_label["+".join(sorted(supers)) or "AUCUN"] += 1; continue
        fold = int(float(r["strat_fold"])); bloc = 0 if fold <= 8 else 1
        key = sha(f"20261229|{r['patient_id']}|{r['ecg_id']}".encode())
        eligible.append({**r, "label": label, "bloc": bloc, "fold": fold,
                         "superclasses": "+".join(sorted(supers)),
                         "selection_hash": key})
    selected = []
    for bloc in (0, 1):
        for label in (0, 1):
            cell = sorted([r for r in eligible if r["bloc"] == bloc and r["label"] == label],
                          key=lambda r: r["selection_hash"])
            cap = 1200 if bloc == 0 else 600
            selected.extend(cell[:cap])
            print("cell", bloc, label, "eligible", len(cell), "selected", min(cap, len(cell)), flush=True)
    cal_pat = {r["patient_id"] for r in selected if r["bloc"] == 0}
    res_pat = {r["patient_id"] for r in selected if r["bloc"] == 1}
    if cal_pat & res_pat:
        raise SystemExit(f"FUITE patient {sorted(cal_pat & res_pat)[:10]}")
    selected.sort(key=lambda r: (r["bloc"], r["label"], int(float(r["ecg_id"]))))

    def download(r):
        rel = r["filename_lr"]  # records100/xxxxx/yyyyy_lr
        hea = fetch(BASE+rel+".hea"); dat = fetch(BASE+rel+".dat")
        return r, hea, dat
    rows = []; exclus = []
    def job(r):
        try: return r, download(r), None
        except Exception as e: return r, None, f"{type(e).__name__}: {e}"
    with ThreadPoolExecutor(max_workers=12) as ex:
        results = list(ex.map(job, selected))
    for r, got, err in results:
        if err:
            exclus.append({"ecg_id": r["ecg_id"], "raison": err}); continue
        _, hea, dat = got
        try:
            sr, sig = parse_header(hea.decode("utf-8", "replace"))
            if len(sig) < 2 or sig[1]["format"] != "16":
                raise ValueError(f"format/lead {sig[:2]}")
            arr = np.frombuffer(dat, dtype="<i2")
            if len(arr) % len(sig): raise ValueError("dat non multiple canaux")
            arr = arr.reshape(-1, len(sig))[:, 1].astype(float)
            x = (arr - sig[1]["baseline"]) / sig[1]["gain"]
            if len(x) < 500 or not np.isfinite(x).all(): raise ValueError("signal")
            xc = x-x.mean()
            if float(np.sqrt(np.mean(xc*xc))) == 0: raise ValueError("rms nul")
            t = traits(x, sr)
            if not all(math.isfinite(v) for v in t): raise ValueError("trait non fini")
        except Exception as e:
            exclus.append({"ecg_id": r["ecg_id"], "raison": f"{type(e).__name__}: {e}"}); continue
        age = float(r["age"]) if r.get("age") not in ("", None) else math.nan
        if age >= 300: age = math.nan
        rows.append({"bloc": r["bloc"], "groupe": int(float(r["patient_id"])),
                     "patient_id": int(float(r["patient_id"])),
                     "ecg_id": int(float(r["ecg_id"])), "label": r["label"],
                     "fold": r["fold"], "superclasses": r["superclasses"],
                     "age": age, "sex": r.get("sex", ""), "sr": sr,
                     "n_samples": len(x), "filename_lr": r["filename_lr"],
                     "sha256_hea": sha(hea), "sha256_dat": sha(dat),
                     "selection_hash": r["selection_hash"],
                     **{TRAITS[j]: t[j] for j in range(len(TRAITS))}})
    rows.sort(key=lambda r: (r["bloc"], r["label"], r["ecg_id"]))
    cal = [r for r in rows if r["bloc"] == 0]; res = [r for r in rows if r["bloc"] == 1]
    lab_cal = np.array([r["label"] for r in cal]); lab_res = np.array([r["label"] for r in res])
    dirs = {}; mus = {}; sds = {}; auc_trait = {}
    for t in SCORE_TRAITS:
        v = np.array([r[t] for r in cal]); a = auc(v, lab_cal)
        auc_trait[t] = a; dirs[t] = 1 if a >= .5 else -1
        mus[t] = float(v.mean()); sds[t] = float(v.std())
    for r in rows:
        r["score_structure"] = float(np.mean([dirs[t]*(r[t]-mus[t])/sds[t] for t in SCORE_TRAITS]))
    base_cal = np.array([r["log_rms"] for r in cal])
    struct_cal = np.array([r["score_structure"] for r in cal])
    coef, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(cal)), base_cal]), struct_cal, rcond=None)
    a_ols, b_ols = float(coef[0]), float(coef[1])
    for r in rows: r["residu"] = r["score_structure"]-(a_ols+b_ols*r["log_rms"])
    def zcal(k):
        v = np.array([r[k] for r in cal]); return float(v.mean()), float(v.std())
    mu_b, sd_b = zcal("log_rms"); mu_r, sd_r = zcal("residu")
    for r in rows:
        r["z_baseline"] = (r["log_rms"]-mu_b)/sd_b
        r["z_residu"] = (r["residu"]-mu_r)/sd_r
        for t in SCORE_TRAITS: r["z_"+t] = (r[t]-mus[t])/sds[t]
    def design(sub, cols): return np.array([[r[c] for c in cols] for r in sub], float)
    models = {}
    for nom, cols in (("A", ["z_baseline"]), ("B", ["z_baseline", "z_residu"]),
                      ("C", ["z_baseline"]+["z_"+t for t in SCORE_TRAITS])):
        w, info = logistic_fit(design(cal, cols), lab_cal)
        scores = predict(design(rows, cols), w)
        for r, s in zip(rows, scores): r["score_"+nom] = float(s)
        models[nom] = {"colonnes": cols, "coefficients": [float(v) for v in w], **info}
    dir_base = 1 if auc(base_cal, lab_cal) >= .5 else -1
    def aucs(sub):
        y = np.array([r["label"] for r in sub]); out = {}
        for nom in "ABC": out["auc_"+nom] = auc([r["score_"+nom] for r in sub], y)
        out["auc_baseline_dirigee"] = auc([dir_base*r["log_rms"] for r in sub], y)
        out["auc_structure"] = auc([r["score_structure"] for r in sub], y)
        out["auc_residu"] = auc([r["residu"] for r in sub], y)
        out["gain_B_moins_A"] = out["auc_B"]-out["auc_A"]
        out["gain_C_moins_A"] = out["auc_C"]-out["auc_A"]
        return out
    auc_cal = aucs(cal); auc_res = aucs(res); porte = bool(auc_res["gain_B_moins_A"] > .03)
    # bootstrap patient reserve
    rng = np.random.default_rng(20261229)
    by_pat = {}
    for r in res: by_pat.setdefault(r["groupe"], []).append(r)
    pats = sorted(by_pat); gains = []
    for _ in range(2000):
        draw = rng.choice(pats, size=len(pats), replace=True)
        sub = [r for p in draw for r in by_pat[int(p)]]
        y = np.array([r["label"] for r in sub])
        if y.sum() in (0, len(y)): continue
        gains.append(auc([r["score_B"] for r in sub], y)-auc([r["score_A"] for r in sub], y))
    boot = {"n_tirages_valides": len(gains),
            "ic95_percentile": [float(np.percentile(gains, 2.5)), float(np.percentile(gains, 97.5))],
            "mediane": float(np.median(gains)),
            "fraction_gain_positif": float(np.mean(np.array(gains) > 0)),
            "fraction_gain_sup_003": float(np.mean(np.array(gains) > .03))}
    def descriptif(sub):
        ages = np.array([r["age"] for r in sub], float); ages = ages[np.isfinite(ages)]
        return {"n": len(sub), "patients": len({r["groupe"] for r in sub}),
                "positifs": int(sum(r["label"] for r in sub)),
                "age_mediane": float(np.median(ages)) if len(ages) else None,
                "age_q1_q3": [float(np.percentile(ages, 25)), float(np.percentile(ages, 75))] if len(ages) else None,
                "age_manquants": int(len(sub)-len(ages)),
                "sex_counts": dict(sorted(Counter(str(r["sex"]) for r in sub).items()))}
    effectifs = {}
    for bloc_nom, sub in (("calibration", cal), ("reserve", res)):
        effectifs[bloc_nom] = {"total": descriptif(sub),
            "label1_MI": descriptif([r for r in sub if r["label"] == 1]),
            "label0_NORM": descriptif([r for r in sub if r["label"] == 0]),
            "par_fold": {str(f): descriptif([r for r in sub if r["fold"] == f])
                         for f in sorted({r["fold"] for r in sub})}}
    par_fold_res = {str(f): aucs([r for r in res if r["fold"] == f]) for f in (9, 10)}
    def corr(sub, a, b): return float(np.corrcoef([r[a] for r in sub], [r[b] for r in sub])[0, 1])
    fields = (["bloc", "groupe", "patient_id", "ecg_id", "label", "fold",
               "superclasses", "age", "sex", "sr", "n_samples", "filename_lr",
               "sha256_hea", "sha256_dat", "selection_hash", "score_structure",
               "residu", "z_baseline", "z_residu", "score_A", "score_B",
               "score_C"] + TRAITS)
    with open(HERE/"fenetres.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader()
        w.writerows({k: r[k] for k in fields} for r in rows)
    with open(HERE/"evaluation.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["score_B", "log_rms", "label", "groupe", "bloc"])
        for r in rows: w.writerow([r["score_B"], r["log_rms"], r["label"], r["groupe"], r["bloc"]])
    with open(HERE/"snapshots_calibration.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(TRAITS)
        for r in cal: w.writerow([r[t] for t in TRAITS])
    dico = [("bloc", "0 calibration folds1-8; 1 reserve folds9-10"),
            ("groupe/patient_id", "patient PTB-XL anonymise, disjoint par bloc"),
            ("ecg_id", "identifiant enregistrement PTB-XL"),
            ("label", "1 superclass diagnostique exactement MI; 0 exactement NORM"),
            ("fold", "strat_fold officiel patient-wise"),
            ("age/sex", "descriptif seulement, age>=300 sentinelle traite manquant"),
            ("sha256_hea/dat", "hashes bruts WFDB non redistribues"),
            ("score_structure", "moyenne z diriges 6 traits forme, calibration seulement"),
            ("residu", "structure residualisee OLS sur log_rms calibration"),
            ("score_A/B/C", "logits logistiques L2 lambda1 calibration seulement"),
            ("log_rms", "baseline log RMS centre derivation II mV"),
            ("log_spectral_centroid", "forme RMS1 log centroide f>=0.5Hz Hann"),
            ("spectral_entropy", "forme entropie spectrale normalisee f>=0.5Hz"),
            ("band_ratio_ecg", "forme puissance 5-15 / 0.5-45 Hz"),
            ("hjorth_mobility", "forme sqrt(var diff/var)"),
            ("zero_cross_rate", "forme fraction changements signe"),
            ("log_mean_abs_diff", "forme log mean abs diff")]
    with open(HERE/"dictionnaire_colonnes.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["colonne", "definition"]); w.writerows(dico)
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    def run(cmd, out):
        p = subprocess.run(cmd, capture_output=True, text=True, env=env)
        pathlib.Path(str(out)+".stdout").write_text(p.stdout)
        pathlib.Path(str(out)+".stderr").write_text(p.stderr)
        return p.returncode
    rotations = {}
    for t in TRAITS:
        out = HERE/("rotation_%s.json" % t)
        rc = run([sys.executable, str(MONO), "--rotation", "--input",
                  str(HERE/"snapshots_calibration.csv"), "--control", t,
                  "--seed", SEED, "--n-null", "0", "--n-boot", "50",
                  "--families-json", json.dumps(FAMILIES),
                  "--politique-primaire", "abstention", "--output", str(out)], out)
        d = json.loads(out.read_text()) if out.exists() else {}
        sp = d.get("selection_primaire") or {}
        rotations[t] = {"rc": rc, "statut_rotation": d.get("statut"),
                        "selection_primaire": sp}
        print("rotation", t, rc, sp.get("statut"), sp.get("primaire"), flush=True)
    out = HERE/"evaluation_gardee.json"
    rc_ev = run([sys.executable, str(MONO), "--evaluation-gardee",
                 "--enable-evaluation-gardee", "--input", str(HERE/"evaluation.csv"),
                 "--score", "score_B", "--baseline", "log_rms", "--label", "label",
                 "--groupe", "groupe", "--bloc", "bloc", "--gain-min", "0.03",
                 "--n-null", "999", "--seed", SEED, "--output", str(out)], out)
    ev = json.loads(out.read_text()) if out.exists() else {}
    resultats = {"protocole_sha256": sha((HERE/"PROTOCOLE_GELE.md").read_bytes()),
        "monolithe_sha256": sha(MONO.read_bytes()), "metadonnees": meta,
        "n_base": len(db), "exclus_etiquette": dict(sorted(excluded_label.items())),
        "effectifs": effectifs, "exclus_extraction": exclus,
        "patients_calibration": len(cal_pat), "patients_reserve": len(res_pat),
        "directions_score": dirs, "auc_calibration_traits": auc_trait,
        "moyennes_calibration": mus, "ecarts_types_calibration": sds,
        "residualisation_ols": {"a": a_ols, "b": b_ols},
        "direction_baseline": dir_base, "modeles": models,
        "auc_calibration": auc_cal, "auc_reserve": auc_res,
        "par_fold_reserve": par_fold_res, "bootstrap_patient_reserve": boot,
        "correlations": {"structure_log_rms_cal": corr(cal, "score_structure", "log_rms"),
                         "structure_log_rms_res": corr(res, "score_structure", "log_rms"),
                         "residu_log_rms_res": corr(res, "residu", "log_rms")},
        "porte_primaire": {"regle": "AUC reservee B-A > 0,03",
                           "gain": auc_res["gain_B_moins_A"], "tenue": porte},
        "rotations": rotations, "evaluation_rc": rc_ev, "evaluation": ev}
    (HERE/"resultats.json").write_text(json.dumps(resultats, indent=1, ensure_ascii=False))
    (HERE/"PROVENANCE.md").write_text(
        "# Provenance — confirmation PTB-XL\n\n"
        "PTB-XL v1.0.3, Wagner et al., PhysioNet, DOI 10.13026/kfzx-aw45, "
        "licence CC BY 4.0. Source https://physionet.org/files/ptb-xl/1.0.3/ . "
        "ECG instrumentaux anonymises, derivation II records100. "
        f"Metadonnees: {json.dumps(meta)}. Bruts .hea/.dat telecharges, "
        "haches ligne a ligne dans fenetres.csv, non conserves ni redistribues "
        "dans l'addendum. Traits derives publies avec attribution CC BY 4.0. "
        "Etiquettes SCP du jeu, contraste pur MI vs NORM. Aucune clinique.\n")
    print(json.dumps({"n_cal": len(cal), "n_res": len(res),
                      "patients_cal": len(cal_pat), "patients_res": len(res_pat),
                      "auc_cal": auc_cal, "auc_res": auc_res, "porte": porte,
                      "boot": boot, "eval": ev.get("statut"),
                      "nul": ev.get("nul_transversal")}, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
