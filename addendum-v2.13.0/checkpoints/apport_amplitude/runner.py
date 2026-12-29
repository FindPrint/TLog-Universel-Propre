#!/usr/bin/env python3
"""Apport structure au-dela amplitude - runner selon PROTOCOLE_GELE.md.

EmoDB (terrain neuf) : calibration acteurs 03,08,09,10,11,12 ;
reserves 13,14,15,16 disjoints. Label 1 = W (colere) + A (peur),
label 0 = L (ennui) + T (tristesse). Baseline log_rms. Score
structure = moyenne z diriges des 6 traits de forme (signal
normalise RMS=1, definitions du runner RAVDESS), residu =
structure residualisee lineairement sur baseline en calibration.
Modele A logistique baseline seule, B [z_baseline, z_residu],
C secondaire baseline + 6 traits. Porte primaire : AUC reservee
B - A > 0,03. Rotation calibration complete + evaluation gardee
du monolithe 2.12.0 (score=B, baseline=log_rms, groupe=acteur,
gain-min 0,03). Aucun reglage apres resultats, aucune integration.
Le zip source est supprime apres extraction (hashes conserves) ;
relancer ce runner le retelecharge s'il est absent.
"""
import csv
import hashlib
import io
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import urllib.request
import wave
import zipfile
from collections import Counter

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MONO = ROOT / "monolith" / "TLog_Universel_Propre.py"
ZIP = HERE / "download.zip"
ZIP_URL = "http://emodb.bilderbar.info/download/download.zip"
TRAITS = ["log_rms", "log_spectral_centroid", "spectral_entropy",
          "band_ratio_voice", "hjorth_mobility", "zero_cross_rate",
          "log_mean_abs_diff"]
SCORE_TRAITS = TRAITS[1:]
FAMILIES = [["log_rms"],
            ["log_spectral_centroid", "spectral_entropy",
             "band_ratio_voice"],
            ["hjorth_mobility", "zero_cross_rate",
             "log_mean_abs_diff"]]
EMO_LABEL = {"W": 1, "A": 1, "L": 0, "T": 0}
CAL_ACTORS = {3, 8, 9, 10, 11, 12}
RES_ACTORS = {13, 14, 15, 16}
LAMBDA_L2 = 1.0
SEED = "20261229"
NAME_RE = re.compile(r"^(\d{2})([a-z]\d{2})([WLEAFTN])([a-z])\.wav$")


def auc(s, y):
    s = np.asarray(s, dtype=float)
    y = np.asarray(y, dtype=int)
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s), dtype=float)
    ranks[order] = np.arange(1, len(s) + 1)
    sv = s[order]
    i = 0
    r_sorted = ranks[order]
    while i < len(sv):
        j = i
        while j + 1 < len(sv) and sv[j + 1] == sv[i]:
            j += 1
        if j > i:
            r_sorted[i:j + 1] = r_sorted[i:j + 1].mean()
        i = j + 1
    ranks[order] = r_sorted
    n1 = int((y == 1).sum())
    n0 = int((y == 0).sum())
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def traits(x, sr):
    """Definitions exactes du runner RAVDESS (reel_difficile)."""
    rms = float(np.sqrt(np.mean(x * x)))
    log_rms = math.log(rms)
    y = x / rms
    yc = y - y.mean()
    win = np.hanning(len(yc))
    spec = np.abs(np.fft.rfft(yc * win)) ** 2
    freqs = np.fft.rfftfreq(len(yc), d=1.0 / sr)
    m = freqs >= 20.0
    f = freqs[m]
    p_pow = spec[m]
    total = p_pow.sum()
    centroid = float((f * p_pow).sum() / total)
    p = p_pow / total
    entropy = float(-(p * np.log(p + 1e-12)).sum() / math.log(len(p)))
    band = float(p_pow[(f >= 300) & (f <= 3400)].sum()
                 / p_pow[(f >= 20) & (f <= 12000)].sum())
    d = np.diff(y)
    mobility = float(np.sqrt(np.var(d) / np.var(y)))
    zc = float(np.mean(np.diff(np.sign(yc)) != 0))
    log_mad = float(np.log(np.mean(np.abs(d))))
    return [log_rms, math.log(centroid), entropy, band, mobility,
            zc, log_mad]


def logistic_fit(X, y, lam=LAMBDA_L2):
    """Logistique propre, Newton amorti, L2 hors intercept (gele).

    Objectif : somme des pertes logistiques + (lam/2)||w[1:]||^2.
    X sans intercept (ajoute ici). Depart 0, 100 iterations max,
    tolerance 1e-10 sur le pas, pas divise par 2 si l'objectif
    augmente. Deterministe.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    Xd = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(Xd.shape[1])
    pen = np.ones(Xd.shape[1])
    pen[0] = 0.0

    def objective(wv):
        z = Xd @ wv
        # perte logistique stable : log(1+exp(z)) - y*z
        loss = np.sum(np.logaddexp(0.0, z) - y * z)
        return float(loss + 0.5 * lam * np.sum(pen * wv ** 2))

    obj = objective(w)
    n_iter = 0
    for it in range(100):
        n_iter = it + 1
        z = Xd @ w
        p = 1.0 / (1.0 + np.exp(-z))
        grad = Xd.T @ (p - y) + lam * pen * w
        wgt = p * (1.0 - p)
        hess = (Xd.T * wgt) @ Xd + lam * np.diag(pen)
        step = np.linalg.solve(hess, grad)
        t = 1.0
        while t > 1e-12:
            w_new = w - t * step
            obj_new = objective(w_new)
            if obj_new <= obj:
                break
            t /= 2.0
        delta = float(np.max(np.abs(w_new - w)))
        w, obj = w_new, obj_new
        if delta < 1e-10:
            break
    z = Xd @ w
    p = 1.0 / (1.0 + np.exp(-z))
    grad = Xd.T @ (p - y) + lam * pen * w
    return w, {"iterations": n_iter, "objectif": obj,
               "norme_gradient_max": float(np.max(np.abs(grad)))}


def logistic_predict(X, w):
    X = np.asarray(X, dtype=float)
    Xd = np.column_stack([np.ones(len(X)), X])
    return Xd @ w


def main():
    if not ZIP.exists():
        print("telechargement", ZIP_URL, flush=True)
        urllib.request.urlretrieve(ZIP_URL, ZIP)
    zip_bytes = ZIP.read_bytes()
    zip_sha = hashlib.sha256(zip_bytes).hexdigest()
    zip_size = len(zip_bytes)

    rows, exclus = [], []
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as z:
        names = sorted(n for n in z.namelist()
                       if n.lower().endswith(".wav"))
        n_zip_wav = len(names)
        docs_zip = sorted(n for n in z.namelist()
                          if not n.lower().endswith(
                              (".wav", ".lablaut", ".silb", ".labsilb"))
                          and not n.endswith("/"))
        parsed = []
        for name in names:
            base = pathlib.PurePosixPath(name).name
            m = NAME_RE.match(base)
            if not m:
                exclus.append({"fichier": name,
                               "raison": "nom illisible"})
                continue
            actor, texte, emo, version = (int(m.group(1)), m.group(2),
                                          m.group(3), m.group(4))
            if emo not in EMO_LABEL:
                continue
            if actor not in CAL_ACTORS | RES_ACTORS:
                exclus.append({"fichier": name,
                               "raison": "acteur hors protocole %d"
                                         % actor})
                continue
            parsed.append((actor, emo, texte, version, name))
        parsed.sort()
        for actor, emo, texte, version, name in parsed:
            try:
                raw = z.read(name)
                sha_wav = hashlib.sha256(raw).hexdigest()
                with wave.open(io.BytesIO(raw)) as w:
                    sr = w.getframerate()
                    nch = w.getnchannels()
                    sw = w.getsampwidth()
                    frames = w.readframes(w.getnframes())
                if sw != 2:
                    exclus.append({"fichier": name,
                                   "raison": "sampwidth %d" % sw})
                    continue
                x = np.frombuffer(frames, dtype=np.int16).astype(float)
                x = x / 32768.0
                if nch > 1:
                    x = x.reshape(-1, nch).mean(axis=1)
                if len(x) < 100 or not np.isfinite(x).all() \
                        or float(np.sqrt(np.mean(x * x))) == 0.0:
                    exclus.append({"fichier": name,
                                   "raison": "signal vide/nul/non fini"})
                    continue
                t = traits(x, sr)
                if not all(math.isfinite(v) for v in t):
                    exclus.append({"fichier": name,
                                   "raison": "trait non fini"})
                    continue
            except Exception as exc:  # nomme, jamais silencieux
                exclus.append({"fichier": name,
                               "raison": "%s: %s"
                                         % (type(exc).__name__, exc)})
                continue
            rows.append({
                "bloc": 0 if actor in CAL_ACTORS else 1,
                "groupe": actor,
                "label": EMO_LABEL[emo],
                "emotion": emo,
                "texte": texte,
                "version": version,
                "fichier": pathlib.PurePosixPath(name).name,
                "sr": sr,
                "duree_s": len(x) / sr,
                "sha256_wav": sha_wav,
                **{TRAITS[j]: t[j] for j in range(len(TRAITS))},
            })

    cal = [r for r in rows if r["bloc"] == 0]
    res = [r for r in rows if r["bloc"] == 1]
    lab_cal = np.array([r["label"] for r in cal])
    lab_res = np.array([r["label"] for r in res])

    # Score structure : moyenne z diriges, calibration seulement.
    dirs, mus, sds, auc_cal_trait = {}, {}, {}, {}
    for t in SCORE_TRAITS:
        v = np.array([r[t] for r in cal])
        a = auc(v, lab_cal)
        auc_cal_trait[t] = a
        dirs[t] = 1 if a >= 0.5 else -1
        mus[t] = float(v.mean())
        sds[t] = float(v.std())  # ddof=0, gele
    for r in rows:
        r["score_structure"] = float(np.mean(
            [dirs[t] * (r[t] - mus[t]) / sds[t] for t in SCORE_TRAITS]))

    # Residu : OLS structure ~ a + b*log_rms en calibration.
    base_cal = np.array([r["log_rms"] for r in cal])
    struct_cal = np.array([r["score_structure"] for r in cal])
    Xd = np.column_stack([np.ones(len(cal)), base_cal])
    coef_ols, *_ = np.linalg.lstsq(Xd, struct_cal, rcond=None)
    a_ols, b_ols = float(coef_ols[0]), float(coef_ols[1])
    for r in rows:
        r["residu"] = r["score_structure"] - (a_ols + b_ols * r["log_rms"])

    # Standardisations calibration (ddof=0).
    def zcal(key):
        v = np.array([r[key] for r in cal])
        return float(v.mean()), float(v.std())

    mu_base, sd_base = zcal("log_rms")
    mu_res, sd_res = zcal("residu")
    for r in rows:
        r["z_baseline"] = (r["log_rms"] - mu_base) / sd_base
        r["z_residu"] = (r["residu"] - mu_res) / sd_res
        for t in SCORE_TRAITS:
            r["z_" + t] = (r[t] - mus[t]) / sds[t]

    # Modeles A / B / C, entrainement calibration seulement.
    def design(sub, cols):
        return np.array([[r[c] for c in cols] for r in sub], dtype=float)

    cols_a = ["z_baseline"]
    cols_b = ["z_baseline", "z_residu"]
    cols_c = ["z_baseline"] + ["z_" + t for t in SCORE_TRAITS]
    modeles = {}
    for nom, cols in (("A", cols_a), ("B", cols_b), ("C", cols_c)):
        w, info = logistic_fit(design(cal, cols), lab_cal)
        for r in rows:
            r["score_" + nom] = float(
                logistic_predict(design([r], cols), w)[0])
        modeles[nom] = {"colonnes": cols,
                        "coefficients": [float(v) for v in w],
                        **info}

    dir_base = 1 if auc(base_cal, lab_cal) >= 0.5 else -1

    def aucs(sub, lab):
        out = {}
        for nom in ("A", "B", "C"):
            out["auc_" + nom] = auc([r["score_" + nom] for r in sub], lab)
        out["auc_baseline_dirigee"] = auc(
            [dir_base * r["log_rms"] for r in sub], lab)
        out["auc_structure"] = auc(
            [r["score_structure"] for r in sub], lab)
        out["auc_residu"] = auc([r["residu"] for r in sub], lab)
        out["gain_B_moins_A"] = out["auc_B"] - out["auc_A"]
        out["gain_C_moins_A"] = out["auc_C"] - out["auc_A"]
        return out

    auc_cal = aucs(cal, lab_cal)
    auc_res = aucs(res, lab_res)
    porte = bool(auc_res["gain_B_moins_A"] > 0.03)

    def corr(sub, k1, k2):
        return float(np.corrcoef([r[k1] for r in sub],
                                 [r[k2] for r in sub])[0, 1])

    par_acteur = {}
    for actor in sorted(set(r["groupe"] for r in res)):
        sub = [r for r in res if r["groupe"] == actor]
        y = np.array([r["label"] for r in sub])
        d = {"n": len(sub), "positifs": int(y.sum())}
        for nom in ("A", "B", "C"):
            d["auc_" + nom] = auc([r["score_" + nom] for r in sub], y)
        d["auc_baseline_dirigee"] = auc(
            [dir_base * r["log_rms"] for r in sub], y)
        d["gain_B_moins_A"] = d["auc_B"] - d["auc_A"]
        par_acteur[str(actor)] = d

    # CSV utilises.
    fields = (["bloc", "groupe", "label", "emotion", "texte", "version",
               "fichier", "sr", "duree_s", "sha256_wav",
               "score_structure", "residu", "z_baseline", "z_residu",
               "score_A", "score_B", "score_C"] + TRAITS)
    with open(HERE / "fenetres.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows({k: r[k] for k in fields} for r in rows)
    with open(HERE / "evaluation.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["score_B", "log_rms", "label", "groupe", "bloc"])
        for r in rows:
            w.writerow([r["score_B"], r["log_rms"], r["label"],
                        r["groupe"], r["bloc"]])
    with open(HERE / "snapshots_calibration.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(TRAITS)
        for r in cal:
            w.writerow([r[t] for t in TRAITS])
    dico = [
        ("bloc", "0 calibration acteurs 03,08,09,10,11,12 ; "
                 "1 reserve acteurs 13,14,15,16 (disjoints)"),
        ("groupe", "acteur EmoDB (groupe disjoint par bloc)"),
        ("label", "1 emotions actees W colere + A peur ; "
                  "0 L ennui + T tristesse"),
        ("emotion", "lettre emotion du jeu (W/A/L/T gardes)"),
        ("texte", "code texte lu du jeu (lettre + 2 chiffres)"),
        ("version", "lettre de version du jeu"),
        ("fichier", "nom .wav source dans le zip (non republie)"),
        ("sr", "frequence d'echantillonnage Hz lue dans le .wav"),
        ("duree_s", "duree du fichier en secondes"),
        ("sha256_wav", "SHA-256 du .wav source (brut non conserve)"),
        ("score_structure", "moyenne des z diriges des 6 traits de "
                            "forme, calibration seulement"),
        ("residu", "score_structure residualise lineairement sur "
                   "log_rms en calibration (OLS a + b*log_rms)"),
        ("z_baseline", "(log_rms - moyenne cal)/ecart-type cal ddof=0"),
        ("z_residu", "(residu - moyenne cal)/ecart-type cal ddof=0"),
        ("score_A", "logit modele A logistique baseline seule, "
                    "L2 lambda=1, calibration seulement"),
        ("score_B", "logit modele B logistique [z_baseline, "
                    "z_residu], L2 lambda=1, calibration seulement"),
        ("score_C", "logit modele C secondaire [z_baseline + 6 "
                    "z traits], L2 lambda=1, calibration seulement"),
        ("log_rms", "baseline declaree : log RMS amplitude globale"),
        ("log_spectral_centroid", "forme, signal normalise RMS=1, "
                                  "log centroide spectral f>=20 Hz Hann"),
        ("spectral_entropy", "forme, entropie spectrale normalisee "
                             "f>=20 Hz"),
        ("band_ratio_voice", "forme, puissance 300-3400 / "
                             "20-12000 Hz (Nyquist si sr=16000)"),
        ("hjorth_mobility", "forme, sqrt(var(diff y)/var y), "
                            "y normalise"),
        ("zero_cross_rate", "forme, fraction changements de signe "
                            "y-mean"),
        ("log_mean_abs_diff", "forme, log mean|diff y|, y normalise"),
    ]
    with open(HERE / "dictionnaire_colonnes.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["colonne", "definition"])
        w.writerows(dico)

    # Gardes du monolithe (non modifie).
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1")

    def run(cmd, out):
        p = subprocess.run(cmd, capture_output=True, text=True, env=env)
        pathlib.Path(str(out) + ".stdout").write_text(p.stdout)
        pathlib.Path(str(out) + ".stderr").write_text(p.stderr)
        return p.returncode

    rotations = {}
    for t in TRAITS:
        out = HERE / ("rotation_%s.json" % t)
        rc = run([sys.executable, str(MONO), "--rotation",
                  "--input", str(HERE / "snapshots_calibration.csv"),
                  "--control", t, "--seed", SEED, "--n-null", "0",
                  "--n-boot", "50", "--families-json", json.dumps(FAMILIES),
                  "--politique-primaire", "abstention",
                  "--output", str(out)], out)
        d = json.loads(out.read_text()) if out.exists() else {}
        sp = d.get("selection_primaire") or {}
        rotations[t] = {
            "rc": rc,
            "statut_rotation": d.get("statut"),
            "selection_primaire": sp,
            "primaire_est_bord": (
                sp.get("primaire") is not None
                and any(e.get("controle") == sp.get("primaire")
                        and not e.get("evaluable", True)
                        for e in sp.get("classement_maxsep", []))),
        }
        print("rotation", t, rc, sp.get("statut"), sp.get("primaire"),
              flush=True)

    out = HERE / "evaluation_gardee.json"
    rc_ev = run([sys.executable, str(MONO), "--evaluation-gardee",
                 "--enable-evaluation-gardee",
                 "--input", str(HERE / "evaluation.csv"),
                 "--score", "score_B", "--baseline", "log_rms",
                 "--label", "label", "--groupe", "groupe",
                 "--bloc", "bloc", "--gain-min", "0.03",
                 "--n-null", "999", "--seed", SEED,
                 "--output", str(out)], out)
    ev = json.loads(out.read_text()) if out.exists() else {}
    print("evaluation_gardee", rc_ev, ev.get("statut"), flush=True)

    effectifs = {}
    for bloc_nom, sub in (("calibration", cal), ("reserve", res)):
        effectifs[bloc_nom] = {
            "n": len(sub),
            "positifs": int(sum(r["label"] for r in sub)),
            "par_acteur": dict(sorted(Counter(
                r["groupe"] for r in sub).items())),
            "par_emotion": dict(sorted(Counter(
                r["emotion"] for r in sub).items())),
            "par_acteur_emotion": {
                "%d/%s" % k: v for k, v in sorted(Counter(
                    (r["groupe"], r["emotion"]) for r in sub).items())},
        }

    resultats = {
        "protocole_sha256": hashlib.sha256(
            (HERE / "PROTOCOLE_GELE.md").read_bytes()).hexdigest(),
        "monolithe_sha256": hashlib.sha256(MONO.read_bytes()).hexdigest(),
        "zip": {"url": ZIP_URL, "fichier": ZIP.name,
                "octets": zip_size, "sha256": zip_sha,
                "n_wav_dans_zip": n_zip_wav,
                "docs_hors_audio_annotations": docs_zip,
                "supprime_apres_extraction": True},
        "effectifs": effectifs,
        "acteurs_calibration": sorted(CAL_ACTORS),
        "acteurs_reserve": sorted(RES_ACTORS),
        "exclus": exclus,
        "sr_observes": sorted(set(r["sr"] for r in rows)),
        "directions_score": dirs,
        "auc_calibration_traits_score": auc_cal_trait,
        "moyennes_calibration": mus, "ecarts_types_calibration": sds,
        "residualisation_ols": {"a": a_ols, "b": b_ols},
        "standardisations": {
            "log_rms": {"moyenne_cal": mu_base, "sd_cal": sd_base},
            "residu": {"moyenne_cal": mu_res, "sd_cal": sd_res}},
        "direction_baseline_calibration": dir_base,
        "correlations": {
            "structure_log_rms_calibration": corr(cal, "score_structure",
                                                  "log_rms"),
            "structure_log_rms_reserve": corr(res, "score_structure",
                                              "log_rms"),
            "residu_log_rms_calibration": corr(cal, "residu", "log_rms"),
            "residu_log_rms_reserve": corr(res, "residu", "log_rms")},
        "lambda_l2": LAMBDA_L2,
        "modeles": modeles,
        "auc_calibration": auc_cal,
        "auc_reserve": auc_res,
        "porte_primaire": {
            "regle": "AUC reservee B - A > 0,03",
            "gain_B_moins_A_reserve": auc_res["gain_B_moins_A"],
            "tenue": porte},
        "par_acteur_reserve_descriptif": par_acteur,
        "rotations": rotations,
        "evaluation_rc": rc_ev, "evaluation": ev,
    }
    (HERE / "resultats.json").write_text(
        json.dumps(resultats, indent=1, ensure_ascii=False))
    print(json.dumps({
        "n_cal": len(cal), "n_res": len(res), "exclus": len(exclus),
        "auc_cal": auc_cal, "auc_res": auc_res,
        "porte_tenue": porte,
        "evaluation_statut": ev.get("statut"),
        "hors_echantillon": ev.get("hors_echantillon"),
        "nul": ev.get("nul_transversal"),
    }, indent=1, ensure_ascii=False))

    # Zip source supprime apres extraction (hashes conserves).
    ZIP.unlink()
    print("zip supprime, sha256 conserve:", zip_sha)


if __name__ == "__main__":
    main()
