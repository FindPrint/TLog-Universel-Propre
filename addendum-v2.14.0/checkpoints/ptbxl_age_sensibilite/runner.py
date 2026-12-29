#!/usr/bin/env python3
"""PTB-XL sensibilite age du gain B-A, selon PROTOCOLE_SENSIBILITE.md.

Sensibilite post-hoc declaree avant ce calcul : aucune porte, aucun
PASS/FAIL de confirmation, aucune conclusion clinique. Modeles logistiques
L2 lambda=1 appris en calibration seulement, gain AUC sur le bloc reserve,
bootstrap par patient a scores fixes (2000 tirages, graine 20261230).
"""
import csv, hashlib, json, math, pathlib, platform, sys
from collections import Counter
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC = ROOT / "checkpoints" / "apport_confirmation_ptbxl" / "fenetres.csv"
MONO = ROOT / "monolith" / "TLog_Universel_Propre.py"
MONO_SHA_ATTENDU = "5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56"
SRC_SHA_ATTENDU = "21fd9657c28c0fd1e817b4b8e8ee63c23b186f71f680baecf057c62aa1e4228e"
LAM = 1.0
SEED = 20261230
N_BOOT = 2000
GAIN_ORIGINAL = 0.0335801659889865

def sha_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def auc(s, y):
    s = np.asarray(s, float); y = np.asarray(y, int)
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s), float); ranks[order] = np.arange(1, len(s) + 1)
    sv = s[order]; rs = ranks[order]; i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        if j > i:
            rs[i:j + 1] = rs[i:j + 1].mean()
        i = j + 1
    ranks[order] = rs
    n1 = int((y == 1).sum()); n0 = int((y == 0).sum())
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))

def auc_ponderee(s, y, w):
    """Mann-Whitney pondere, egalites comptees 1/2."""
    s = np.asarray(s, float); y = np.asarray(y, int); w = np.asarray(w, float)
    order = np.argsort(s, kind="mergesort")
    sv, yv, wv = s[order], y[order], w[order]
    w_pos = wv[yv == 1].sum(); w_neg = wv[yv == 0].sum()
    cum_neg = 0.0; num = 0.0; i = 0
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        grp = slice(i, j + 1)
        pos_g = wv[grp][yv[grp] == 1].sum()
        neg_g = wv[grp][yv[grp] == 0].sum()
        num += pos_g * (cum_neg + 0.5 * neg_g)
        cum_neg += neg_g
        i = j + 1
    return float(num / (w_pos * w_neg))

def logistic_fit(X, y, lam=LAM):
    """Meme implementation que le runner d'origine (Newton, 1/2 lam ||beta||^2
    hors intercept)."""
    X = np.asarray(X, float); y = np.asarray(y, float)
    Xd = np.column_stack([np.ones(len(X)), X]); w = np.zeros(Xd.shape[1])
    pen = np.ones(Xd.shape[1]); pen[0] = 0
    def obj(wv):
        z = Xd @ wv
        return float(np.sum(np.logaddexp(0, z) - y * z) + .5 * lam * np.sum(pen * wv ** 2))
    o = obj(w); it_done = 0
    for it in range(100):
        it_done = it + 1; z = Xd @ w; p = 1 / (1 + np.exp(-z))
        grad = Xd.T @ (p - y) + lam * pen * w
        hess = (Xd.T * (p * (1 - p))) @ Xd + lam * np.diag(pen)
        step = np.linalg.solve(hess, grad); t = 1.0
        while t > 1e-12:
            wn = w - t * step; on = obj(wn)
            if on <= o:
                break
            t /= 2
        delta = float(np.max(np.abs(wn - w))); w, o = wn, on
        if delta < 1e-10:
            break
    z = Xd @ w; p = 1 / (1 + np.exp(-z)); grad = Xd.T @ (p - y) + lam * pen * w
    return w, {"iterations": it_done, "objectif": o,
               "norme_gradient_max": float(np.max(np.abs(grad)))}

def predict(X, w):
    X = np.asarray(X, float)
    return np.column_stack([np.ones(len(X)), X]) @ w

def strate(age):
    if not math.isfinite(age):
        return ""
    if age < 55:
        return "lt55"
    if age < 70:
        return "55_69"
    return "ge70"

def poids_standardisation(labels, strates):
    """w = P(s) / P(s | classe), strates observees seulement."""
    n = len(labels)
    w = np.zeros(n)
    for s in ("lt55", "55_69", "ge70"):
        p_s = np.mean(strates == s)
        for c in (0, 1):
            m = (strates == s) & (labels == c)
            if m.sum() == 0:
                continue
            p_s_c = m.sum() / max((labels == c).sum(), 1)
            w[m] = p_s / p_s_c
    return w

def resume_boot(gains):
    g = np.asarray(gains, float)
    return {"n_tirages_valides": int(len(g)),
            "mediane": float(np.median(g)),
            "ic95_percentile": [float(np.percentile(g, 2.5)),
                                float(np.percentile(g, 97.5))],
            "fraction_gain_positif": float(np.mean(g > 0))}

def main():
    mono_avant = sha_file(MONO)
    src_sha = sha_file(SRC)
    assert mono_avant == MONO_SHA_ATTENDU, mono_avant
    assert src_sha == SRC_SHA_ATTENDU, src_sha
    proto_sha = sha_file(HERE / "PROTOCOLE_SENSIBILITE.md")

    # auto-controle AUC ponderee contre force brute (petit cas deterministe)
    s_t = np.array([0.1, 0.4, 0.4, 0.9, 0.2, 0.4])
    y_t = np.array([0, 1, 0, 1, 0, 1]); w_t = np.array([1., 2., .5, 1., 3., 1.5])
    brute = 0.0
    for i in range(len(s_t)):
        for j in range(len(s_t)):
            if y_t[i] == 1 and y_t[j] == 0:
                brute += w_t[i] * w_t[j] * (1.0 if s_t[i] > s_t[j]
                                             else 0.5 if s_t[i] == s_t[j] else 0.0)
    brute /= w_t[y_t == 1].sum() * w_t[y_t == 0].sum()
    ecart_ponderee = abs(auc_ponderee(s_t, y_t, w_t) - brute)
    assert ecart_ponderee < 1e-12, ecart_ponderee

    rows = list(csv.DictReader(open(SRC, newline="")))
    for r in rows:
        r["bloc"] = int(r["bloc"]); r["label"] = int(r["label"])
        r["patient_id"] = int(float(r["patient_id"]))
        r["groupe"] = int(float(r["groupe"])); r["ecg_id"] = int(float(r["ecg_id"]))
        r["fold"] = int(float(r["fold"])); r["sex"] = float(r["sex"])
        a = r["age"]
        age = float(a) if a not in ("", None) else math.nan
        if not math.isfinite(age) or age >= 300:
            age = math.nan
        r["age"] = age
        for k in ("log_rms", "residu", "z_baseline", "z_residu",
                  "score_A", "score_B", "score_C"):
            r[k] = float(r[k])
    cal = [r for r in rows if r["bloc"] == 0]
    res = [r for r in rows if r["bloc"] == 1]
    assert len(cal) == 2400 and len(res) == 1088
    assert not ({r["patient_id"] for r in cal} & {r["patient_id"] for r in res})

    # reproduction du resultat original (verification, pas un nouveau resultat)
    y_res = np.array([r["label"] for r in res])
    auc_a_orig = auc([r["score_A"] for r in res], y_res)
    auc_b_orig = auc([r["score_B"] for r in res], y_res)
    assert abs(auc_a_orig - 0.682344) < 1e-6, auc_a_orig
    assert abs(auc_b_orig - 0.715924) < 1e-6, auc_b_orig

    # age : mediane/moyenne/ecart-type calibration observee seulement
    ages_cal = np.array([r["age"] for r in cal], float)
    obs_cal = ages_cal[np.isfinite(ages_cal)]
    med_age = float(np.median(obs_cal)); mu_age = float(obs_cal.mean())
    sd_age = float(obs_cal.std())  # ddof=0, comme l'origine
    for r in rows:
        r["age_manquant"] = 0 if math.isfinite(r["age"]) else 1
        r["age_impute"] = r["age"] if math.isfinite(r["age"]) else med_age
        r["z_age"] = (r["age_impute"] - mu_age) / sd_age
        r["strate_age"] = strate(r["age"])

    def design(sub, cols):
        return np.array([[r[c] for c in cols] for r in sub], float)

    modeles_def = {
        "A_age": ["z_baseline", "z_age", "age_manquant"],
        "B_age": ["z_baseline", "z_age", "age_manquant", "z_residu"],
        "A_age_sexe": ["z_baseline", "z_age", "age_manquant", "sex"],
        "B_age_sexe": ["z_baseline", "z_age", "age_manquant", "sex", "z_residu"],
        "age_seul": ["z_age", "age_manquant"],
    }
    y_cal = np.array([r["label"] for r in cal])
    modeles = {}
    for nom, cols in modeles_def.items():
        w, info = logistic_fit(design(cal, cols), y_cal)
        scores = predict(design(rows, cols), w)
        for r, s in zip(rows, scores):
            r["score_" + nom] = float(s)
        modeles[nom] = {"colonnes": ["intercept"] + cols,
                        "coefficients": [float(v) for v in w], **info,
                        "auc_calibration": auc([r["score_" + nom] for r in cal], y_cal),
                        "auc_reserve": auc([r["score_" + nom] for r in res], y_res)}

    gain_ajuste = modeles["B_age"]["auc_reserve"] - modeles["A_age"]["auc_reserve"]
    gain_age_sexe = (modeles["B_age_sexe"]["auc_reserve"]
                     - modeles["A_age_sexe"]["auc_reserve"])

    # age brut, observes seulement (descriptif)
    res_obs = [r for r in res if math.isfinite(r["age"])]
    auc_age_brut = auc([r["age"] for r in res_obs],
                       np.array([r["label"] for r in res_obs]))

    # ponderation par strate d'age, scores originaux, reserve observe
    lab_obs = np.array([r["label"] for r in res_obs])
    str_obs = np.array([r["strate_age"] for r in res_obs])
    w_std = poids_standardisation(lab_obs, str_obs)
    auc_a_pond = auc_ponderee([r["score_A"] for r in res_obs], lab_obs, w_std)
    auc_b_pond = auc_ponderee([r["score_B"] for r in res_obs], lab_obs, w_std)
    gain_pond = auc_b_pond - auc_a_pond

    # bootstrap par patient reserve, scores fixes, memes tirages pour tout
    by_pat = {}
    for idx, r in enumerate(res):
        by_pat.setdefault(r["patient_id"], []).append(idx)
    pats = sorted(by_pat)
    sc = {nom: np.array([r["score_" + nom] for r in res])
          for nom in list(modeles_def) + ["A", "B"]}
    age_res = np.array([r["age"] for r in res], float)
    str_res = np.array([r["strate_age"] for r in res])
    rng = np.random.default_rng(SEED)
    gains = {k: [] for k in ("primaire_B_age_moins_A_age", "age_sexe",
                             "age_seul_auc", "pondere_original")}
    for _ in range(N_BOOT):
        draw = rng.choice(pats, size=len(pats), replace=True)
        idx = np.concatenate([by_pat[int(p)] for p in draw])
        y = y_res[idx]
        if y.sum() in (0, len(y)):
            continue
        gains["primaire_B_age_moins_A_age"].append(
            auc(sc["B_age"][idx], y) - auc(sc["A_age"][idx], y))
        gains["age_sexe"].append(
            auc(sc["B_age_sexe"][idx], y) - auc(sc["A_age_sexe"][idx], y))
        gains["age_seul_auc"].append(auc(sc["age_seul"][idx], y))
        m = np.isfinite(age_res[idx])
        idx_o, y_o, s_o = idx[m], y[m], str_res[idx][m]
        if y_o.sum() in (0, len(y_o)):
            continue
        w_b = poids_standardisation(y_o, s_o)
        gains["pondere_original"].append(
            auc_ponderee(sc["B"][idx_o], y_o, w_b)
            - auc_ponderee(sc["A"][idx_o], y_o, w_b))
    boot = {k: resume_boot(v) for k, v in gains.items()}

    # strates d'age reservees (ponctuel seulement)
    strates = {}
    for s in ("lt55", "55_69", "ge70"):
        sub = [r for r in res if r["strate_age"] == s]
        y = np.array([r["label"] for r in sub])
        strates[s] = {
            "n": len(sub), "patients": len({r["patient_id"] for r in sub}),
            "MI": int(y.sum()), "NORM": int(len(y) - y.sum()),
            "auc_A_original": auc([r["score_A"] for r in sub], y),
            "auc_B_original": auc([r["score_B"] for r in sub], y),
            "auc_A_age": auc([r["score_A_age"] for r in sub], y),
            "auc_B_age": auc([r["score_B_age"] for r in sub], y),
        }
        strates[s]["gain_original_B_moins_A"] = (
            strates[s]["auc_B_original"] - strates[s]["auc_A_original"])
        strates[s]["gain_ajuste_B_age_moins_A_age"] = (
            strates[s]["auc_B_age"] - strates[s]["auc_A_age"])

    def descriptif(sub):
        ages = np.array([r["age"] for r in sub], float)
        obs = ages[np.isfinite(ages)]
        return {"n": len(sub), "patients": len({r["patient_id"] for r in sub}),
                "MI": int(sum(r["label"] for r in sub)),
                "NORM": int(len(sub) - sum(r["label"] for r in sub)),
                "age_manquants": int(len(sub) - len(obs)),
                "age_mediane": float(np.median(obs)),
                "age_q1_q3": [float(np.percentile(obs, 25)),
                              float(np.percentile(obs, 75))],
                "sex_counts": dict(sorted(Counter(str(int(r["sex"]))
                                                  for r in sub).items()))}

    def corr_age(sub, col):
        pairs = [(r[col], r["age"]) for r in sub if math.isfinite(r["age"])]
        a = np.array([p[0] for p in pairs]); b = np.array([p[1] for p in pairs])
        return {"n_observes": len(pairs),
                "pearson": float(np.corrcoef(a, b)[0, 1])}

    mono_apres = sha_file(MONO)
    resultats = {
        "statut": ("sensibilite post-hoc declaree avant calcul ajuste ; "
                   "aucune porte recyclee, aucun PASS/FAIL de confirmation, "
                   "aucune conclusion clinique"),
        "protocole_sha256": proto_sha,
        "entree": {"fichier": "checkpoints/apport_confirmation_ptbxl/fenetres.csv",
                   "sha256": src_sha, "lignes": len(rows)},
        "monolithe": {"fichier": "monolith/TLog_Universel_Propre.py",
                      "sha256_avant": mono_avant, "sha256_apres": mono_apres,
                      "inchange": mono_avant == mono_apres == MONO_SHA_ATTENDU},
        "environnement": {"python": sys.version.split()[0],
                          "numpy": np.__version__,
                          "plateforme": platform.platform()},
        "reproduction_original": {
            "auc_A_reserve": auc_a_orig, "auc_B_reserve": auc_b_orig,
            "gain_B_moins_A": auc_b_orig - auc_a_orig,
            "attendu": [0.682344, 0.715924], "tolerance": 1e-6, "ok": True},
        "age_calibration_observe": {"n_observes": int(len(obs_cal)),
                                    "n_manquants": int(len(cal) - len(obs_cal)),
                                    "mediane_imputation": med_age,
                                    "moyenne": mu_age, "ecart_type_ddof0": sd_age},
        "effectifs": {
            "calibration": {"total": descriptif(cal),
                            "MI": descriptif([r for r in cal if r["label"] == 1]),
                            "NORM": descriptif([r for r in cal if r["label"] == 0])},
            "reserve": {"total": descriptif(res),
                        "MI": descriptif([r for r in res if r["label"] == 1]),
                        "NORM": descriptif([r for r in res if r["label"] == 0])}},
        "modeles_lambda1_calibration_seulement": modeles,
        "primaire_sensibilite": {
            "auc_A_age_reserve": modeles["A_age"]["auc_reserve"],
            "auc_B_age_reserve": modeles["B_age"]["auc_reserve"],
            "gain_ajuste_B_age_moins_A_age": gain_ajuste,
            "gain_original_B_moins_A": auc_b_orig - auc_a_orig,
            "ecart_absolu_ajuste_moins_original": gain_ajuste - GAIN_ORIGINAL,
            "part_retenue_gain_ajuste_sur_original": gain_ajuste / GAIN_ORIGINAL,
            "bootstrap_patient_scores_fixes": {
                "graine": SEED, "tirages_demandes": N_BOOT,
                **boot["primaire_B_age_moins_A_age"],
                "gains": [float(g) for g in gains["primaire_B_age_moins_A_age"]]}},
        "secondaires": {
            "age_sexe": {"auc_A_age_sexe_reserve": modeles["A_age_sexe"]["auc_reserve"],
                         "auc_B_age_sexe_reserve": modeles["B_age_sexe"]["auc_reserve"],
                         "gain": gain_age_sexe,
                         "bootstrap": boot["age_sexe"]},
            "age_seul": {"auc_modele_age_seul_reserve": modeles["age_seul"]["auc_reserve"],
                         "bootstrap_auc": boot["age_seul_auc"],
                         "auc_age_brut_observes_reserve": auc_age_brut,
                         "n_observes_reserve": len(res_obs)},
            "strates_age_reserve": {
                **strates,
                "age_manquant_reserve": int(sum(r["age_manquant"] for r in res))},
            "ponderation_strate_age_scores_originaux": {
                "n_observes_reserve": len(res_obs),
                "n_exclus_age_manquant": len(res) - len(res_obs),
                "auc_A_ponderee": auc_a_pond, "auc_B_ponderee": auc_b_pond,
                "gain_pondere": gain_pond, "bootstrap": boot["pondere_original"]},
            "correlations_age_pearson": {
                "residu_age_calibration": corr_age(cal, "residu"),
                "residu_age_reserve": corr_age(res, "residu"),
                "log_rms_age_calibration": corr_age(cal, "log_rms"),
                "log_rms_age_reserve": corr_age(res, "log_rms")}},
        "auto_controles": {"auc_ponderee_contre_force_brute_ecart": ecart_ponderee,
                           "patients_disjoints_calibration_reserve": True},
        "limites": [
            "sensibilite post-hoc sur les memes donnees que la confirmation",
            "residu non re-residualise sur l'age a la construction",
            "ajustement logistique lineaire en age, sans interaction",
            "baseline A_age plus forte que A : gains non decomposition causale",
            "bootstrap a scores fixes, modeles non re-appris",
            "contraste pur MI/NORM, derivation II, 100 Hz, etiquettes SCP"],
    }
    (HERE / "resultats.json").write_text(
        json.dumps(resultats, indent=1, ensure_ascii=False) + "\n")

    fields = ["bloc", "groupe", "patient_id", "ecg_id", "label", "fold",
              "age", "age_manquant", "age_impute", "z_age", "sex",
              "z_baseline", "z_residu", "log_rms", "residu",
              "score_A", "score_B", "score_A_age", "score_B_age",
              "score_A_age_sexe", "score_B_age_sexe", "score_age_seul",
              "strate_age"]
    with open(HERE / "evaluation_age.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader()
        for r in rows:
            w.writerow({k: ("" if k == "age" and not math.isfinite(r[k]) else r[k])
                        for k in fields})

    dico = [
        ("bloc", "0 calibration folds1-8; 1 reserve folds9-10"),
        ("groupe/patient_id", "patient PTB-XL anonymise, disjoint par bloc"),
        ("ecg_id", "identifiant enregistrement PTB-XL"),
        ("label", "1 superclass diagnostique exactement MI; 0 exactement NORM"),
        ("fold", "strat_fold officiel patient-wise"),
        ("age", "age PTB-XL; vide si manquant (sentinelle >=300 convertie)"),
        ("age_manquant", "1 si age manquant, 0 sinon; inclus dans tous les modeles ajustes"),
        ("age_impute", "age observe ou mediane calibration si manquant"),
        ("z_age", "(age_impute - moyenne calibration observee) / ecart-type calibration observe ddof0"),
        ("sex", "code 0/1 tel que dans fenetres.csv, non standardise, sans interpretation"),
        ("z_baseline/z_residu", "standardisations calibration d'origine, reprises telles quelles"),
        ("log_rms/residu", "baseline amplitude et residu de structure d'origine (residu non residualise sur l'age)"),
        ("score_A/score_B", "logits originaux (confirmation), repris de fenetres.csv"),
        ("score_A_age/score_B_age", "logits logistiques L2 lambda1 calibration: [z_baseline,z_age,age_manquant] et + z_residu"),
        ("score_A_age_sexe/score_B_age_sexe", "idem + sex brut des deux cotes"),
        ("score_age_seul", "logit logistique L2 lambda1 calibration: [z_age,age_manquant]"),
        ("strate_age", "lt55 (<55), 55_69 (55-69), ge70 (>=70); vide si age manquant"),
    ]
    with open(HERE / "dictionnaire_colonnes.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["colonne", "definition"]); w.writerows(dico)

    print(json.dumps({
        "gain_ajuste": gain_ajuste,
        "auc_A_age": modeles["A_age"]["auc_reserve"],
        "auc_B_age": modeles["B_age"]["auc_reserve"],
        "ic95": boot["primaire_B_age_moins_A_age"]["ic95_percentile"],
        "gain_age_sexe": gain_age_sexe,
        "auc_age_seul": modeles["age_seul"]["auc_reserve"],
        "gain_pondere": gain_pond,
        "monolithe_inchange": resultats["monolithe"]["inchange"]}, indent=1))

if __name__ == "__main__":
    main()
