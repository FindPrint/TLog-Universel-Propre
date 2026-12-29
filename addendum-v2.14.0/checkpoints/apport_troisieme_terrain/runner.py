#!/usr/bin/env python3
"""Apport troisieme terrain WISDM selon PROTOCOLE_GELE.md (gele avant download).

Rejouable : retélécharge wisdm-dataset.zip depuis UCI (id 507), extrait
l'accéléromètre téléphone, fenêtres marche (A=0) contre escaliers (C=1),
construction amplitude + résidu identique à EmoDB/PTB-XL, évaluation
primaire via la route --apport-structure du monolithe 2.13.0, rotation
calibration complète. Archive brute non conservée (hashes conservés).
"""
import argparse, csv, hashlib, io, json, math, os, pathlib, subprocess, sys
import urllib.request, zipfile
from collections import Counter, defaultdict
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MONO = ROOT / "monolith" / "TLog_Universel_Propre.py"
MONO_SHA_ATTENDU = ("5bf2c5033cc38e98f9c324c3fd3c585f808ca9c"
                    "554a5ab958b524691fc9d7c56")
URLS = [
    "https://archive.ics.uci.edu/ml/machine-learning-databases/00507/wisdm-dataset.zip",
    "https://archive.ics.uci.edu/static/public/507/wisdm%2Bsmartphone%2Band%2Bsmartwatch%2Bactivity%2Band%2Bbiometrics%2Bdataset.zip",
]
TRAITS = ["log_rms", "log_spectral_centroid", "spectral_entropy",
          "band_ratio_gait", "hjorth_mobility", "zero_cross_rate",
          "log_mean_abs_diff"]
SCORE_TRAITS = TRAITS[1:]
FAMILIES = [["log_rms"],
            ["log_spectral_centroid", "spectral_entropy", "band_ratio_gait"],
            ["hjorth_mobility", "zero_cross_rate", "log_mean_abs_diff"]]
SEED = "20261229"
SR = 20.0
WIN = 200
GUARD = 200
CAP = 10
LABELS = {"A": 0, "C": 1}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def download():
    erreurs = []
    for url in URLS:
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "TLog-research/2.13"})
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
            if len(data) < 1_000_000:
                erreurs.append("%s: %d octets seulement" % (url, len(data)))
                continue
            return url, data
        except Exception as e:  # noqa: BLE001 - nommé dans resultats
            erreurs.append("%s: %r" % (url, e))
    raise RuntimeError("téléchargement UCI impossible: " + " | ".join(erreurs))


def auc(s, y):
    s = np.asarray(s, float); y = np.asarray(y, int)
    n1 = int((y == 1).sum()); n0 = int((y == 0).sum())
    if n1 == 0 or n0 == 0:
        return None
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
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def traits_fenetre(m):
    mc = m - m.mean()
    rms = float(np.sqrt(np.mean(mc * mc)))
    if not np.isfinite(rms) or rms <= 0:
        return None
    y = mc / rms; yc = y - y.mean()
    spec = np.abs(np.fft.rfft(yc * np.hanning(len(yc)))) ** 2
    freqs = np.fft.rfftfreq(len(yc), d=1.0 / SR)
    mask = freqs >= 0.3; f = freqs[mask]; p_pow = spec[mask]
    total = p_pow.sum()
    if total <= 0 or not np.isfinite(total):
        return None
    centroid = float((f * p_pow).sum() / total)
    p = p_pow / total
    entropy = float(-(p * np.log(p + 1e-12)).sum() / math.log(len(p)))
    den = p_pow[(f >= 0.3) & (f <= 9.0)].sum()
    band = float(p_pow[(f >= 1.0) & (f <= 3.0)].sum() / den) if den > 0 else None
    d = np.diff(y)
    vals = [math.log(rms), math.log(centroid), entropy, band,
            float(np.sqrt(np.var(d) / np.var(y))),
            float(np.mean(np.diff(np.sign(yc)) != 0)),
            float(math.log(np.mean(np.abs(d))))]
    if band is None or not all(np.isfinite(vals)):
        return None
    return vals


def logistic_fit(X, y, lam=1.0):
    X = np.asarray(X, float); y = np.asarray(y, float)
    Xd = np.column_stack([np.ones(len(X)), X]); w = np.zeros(Xd.shape[1])
    pen = np.ones(Xd.shape[1]); pen[0] = 0.0

    def obj(wv):
        z = Xd @ wv
        return float(np.sum(np.logaddexp(0, z) - y * z)
                     + 0.5 * lam * np.sum(pen * wv ** 2))

    o = obj(w); it_done = 0
    for it in range(100):
        it_done = it + 1; z = Xd @ w; p = 1.0 / (1.0 + np.exp(-z))
        grad = Xd.T @ (p - y) + lam * pen * w
        hess = (Xd.T * (p * (1.0 - p))) @ Xd + lam * np.diag(pen)
        try:
            step = np.linalg.solve(hess, grad)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(hess, grad, rcond=None)[0]
        t = 1.0
        while t > 1e-12:
            wn = w - t * step; on = obj(wn)
            if on <= o:
                break
            t /= 2.0
        delta = float(np.max(np.abs(wn - w))); w, o = wn, on
        if delta < 1e-10:
            break
    z = Xd @ w; p = 1.0 / (1.0 + np.exp(-z))
    grad = Xd.T @ (p - y) + lam * pen * w
    return w, {"iterations": it_done, "objectif": o,
               "norme_gradient_max": float(np.max(np.abs(grad)))}


def predict(X, w):
    X = np.asarray(X, float)
    return np.column_stack([np.ones(len(X)), X]) @ w


def parse_entry(data):
    """Retourne liste de lignes (sujet, code, ts, magnitude) ou None."""
    rows = []
    text = data.decode("utf-8", errors="replace")
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [p.strip().rstrip(";") for p in line.split(",")]
        if len(parts) != 6:
            rows.append(None); continue
        try:
            sujet = int(float(parts[0])); code = parts[1]
            ts = float(parts[2])
            x, y, z = float(parts[3]), float(parts[4]), float(parts[5])
        except ValueError:
            rows.append(None); continue
        if not code or not all(np.isfinite([ts, x, y, z])):
            rows.append(None); continue
        rows.append((sujet, code, ts, math.sqrt(x * x + y * y + z * z)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-rotation", action="store_true",
                    help="debug seulement; le run de référence ne l'utilise pas")
    args = ap.parse_args()

    mono_sha_avant = sha(MONO.read_bytes())
    url, archive = download()
    archive_info = {"url_effective": url, "octets": len(archive),
                    "sha256": sha(archive)}
    print("archive", archive_info, flush=True)

    zf = zipfile.ZipFile(io.BytesIO(archive))
    noms = zf.namelist()
    # Archive UCI parfois emboîtée : wisdm-dataset.zip dans le zip livré.
    interieures = [n for n in noms if n.lower().endswith("wisdm-dataset.zip")]
    niveau = 1
    if interieures and not any(
            "phone" in n.lower() and "accel" in n.lower()
            and n.lower().endswith(".txt") for n in noms):
        inner = zf.read(interieures[0])
        archive_info["archive_interieure"] = {
            "nom": interieures[0], "octets": len(inner), "sha256": sha(inner)}
        zf = zipfile.ZipFile(io.BytesIO(inner)); noms = zf.namelist()
        niveau = 2
    entrees = sorted(n for n in noms
                     if n.lower().endswith(".txt")
                     and "phone" in n.lower() and "accel" in n.lower())
    archive_info["niveau_archive"] = niveau
    archive_info["n_entrees_archive"] = len(noms)
    archive_info["entrees_phone_accel"] = entrees
    if not entrees:
        raise RuntimeError("ARRET NOMME: aucune entrée phone/accel .txt "
                           "dans l'archive; entrées: %s" % noms[:50])
    print("entrees phone accel:", len(entrees), entrees[:3], flush=True)

    exclus = Counter()
    codes_exclus = Counter()
    fichiers = {}
    candidates = []  # fenêtres avant plafond
    for nom in entrees:
        data = zf.read(nom)
        fichiers[nom] = {"octets": len(data), "sha256": sha(data)}
        rows = parse_entry(data)
        fichiers[nom]["lignes"] = len(rows)
        fichiers[nom]["lignes_illisibles"] = sum(1 for r in rows if r is None)
        exclus["lignes_illisibles"] += fichiers[nom]["lignes_illisibles"]
        ts_ok = [r[2] for r in rows if r is not None]
        diffs = np.diff(ts_ok)
        pos = diffs[diffs > 0]
        med = float(np.median(pos)) if len(pos) else None
        fichiers[nom]["ecart_timestamp_median_positif"] = med
        seuil_gap = 10.0 * med if med else None

        segment = []       # magnitudes du segment courant
        seg_sujet = seg_code = None
        seg_index = -1
        last_ts = None

        def fermer_segment():
            if seg_code not in LABELS or not segment:
                return
            exclus["segments_retenus_codes"] += 1
            if len(segment) <= 2 * GUARD:
                exclus["segments_trop_courts_apres_garde"] += 1
                return
            trimmed = segment[GUARD:len(segment) - GUARD]
            n_win = len(trimmed) // WIN
            exclus["echantillons_queue_incomplete"] += len(trimmed) - n_win * WIN
            if n_win == 0:
                exclus["segments_sans_fenetre"] += 1
                return
            run_id = "%s#%d" % (pathlib.PurePosixPath(nom).name, seg_index)
            for k in range(n_win):
                start = k * WIN
                candidates.append({
                    "sujet": seg_sujet, "code": seg_code,
                    "label": LABELS[seg_code], "fichier": nom,
                    "sha256_fichier": fichiers[nom]["sha256"],
                    "run_id": run_id, "start": start,
                    "m": np.asarray(trimmed[start:start + WIN], float)})

        for r in rows:
            if r is None:
                fermer_segment(); segment = []; seg_sujet = seg_code = None
                last_ts = None; continue
            sujet, code, ts, mag = r
            if code not in LABELS:
                codes_exclus[code] += 1
                fermer_segment(); segment = []; seg_sujet = seg_code = None
                last_ts = None; continue
            rupture = (seg_code is not None and last_ts is not None and
                       (ts <= last_ts or
                        (seuil_gap is not None and ts - last_ts > seuil_gap)))
            if seg_code is None or sujet != seg_sujet or code != seg_code or rupture:
                fermer_segment()
                if rupture:
                    exclus["ruptures_temporelles"] += 1
                segment = []; seg_sujet, seg_code = sujet, code
                seg_index += 1
            segment.append(mag); last_ts = ts
        fermer_segment()
    del archive, zf
    print("fenetres candidates avant plafond:", len(candidates), flush=True)

    # Plafond 10 par sujet x étiquette, hash gelé.
    par_cellule = defaultdict(list)
    for c in candidates:
        h = sha(("%s|wisdm507|window|%d|%d|%s|%d"
                 % (SEED, c["sujet"], c["label"], c["run_id"], c["start"])
                 ).encode())
        c["selection_hash"] = h
        par_cellule[(c["sujet"], c["label"])].append(c)
    retenues = []
    for cle, lst in sorted(par_cellule.items()):
        lst.sort(key=lambda c: c["selection_hash"])
        retenues.extend(lst[:CAP])
        exclus["fenetres_ecartees_plafond"] += max(0, len(lst) - CAP)
    retenues.sort(key=lambda c: (c["sujet"], c["label"], c["run_id"], c["start"]))

    # Découpage sujets gelé sur id déclarés 1600-1650.
    ids = list(range(1600, 1651))
    ids_tries = sorted(ids, key=lambda i: sha(
        ("%s|wisdm507|subject=%d" % (SEED, i)).encode()))
    cal_sujets = set(ids_tries[:34]); res_sujets = set(ids_tries[34:])
    assert not (cal_sujets & res_sujets)

    rows = []
    for c in retenues:
        vals = traits_fenetre(c["m"])
        if vals is None:
            exclus["fenetres_traits_non_finis_ou_rms_nul"] += 1
            continue
        if c["sujet"] in cal_sujets:
            bloc = 0
        elif c["sujet"] in res_sujets:
            bloc = 1
        else:
            exclus["fenetres_sujet_hors_1600_1650"] += 1
            continue
        r = {k: c[k] for k in ("sujet", "code", "label", "fichier",
                               "sha256_fichier", "run_id", "start",
                               "selection_hash")}
        r["bloc"] = bloc; r["groupe"] = c["sujet"]
        r.update(dict(zip(TRAITS, vals)))
        rows.append(r)
    cal = [r for r in rows if r["bloc"] == 0]
    res = [r for r in rows if r["bloc"] == 1]
    assert not ({r["groupe"] for r in cal} & {r["groupe"] for r in res})
    print("cal", len(cal), len({r['groupe'] for r in cal}),
          "res", len(res), len({r['groupe'] for r in res}), flush=True)

    lab_cal = np.array([r["label"] for r in cal])
    dirs, mus, sds, auc_trait_cal = {}, {}, {}, {}
    for t in SCORE_TRAITS:
        v = np.array([r[t] for r in cal])
        a = auc(v, lab_cal); auc_trait_cal[t] = a
        dirs[t] = 1 if a >= 0.5 else -1
        mus[t] = float(v.mean()); sds[t] = float(v.std())
    for r in rows:
        r["score_structure"] = float(np.mean(
            [dirs[t] * (r[t] - mus[t]) / sds[t] for t in SCORE_TRAITS]))
    base_cal = np.array([r["log_rms"] for r in cal])
    coef, *_ = np.linalg.lstsq(
        np.column_stack([np.ones(len(cal)), base_cal]),
        np.array([r["score_structure"] for r in cal]), rcond=None)
    a_ols, b_ols = float(coef[0]), float(coef[1])
    for r in rows:
        r["residu"] = r["score_structure"] - (a_ols + b_ols * r["log_rms"])

    def zcal(k):
        v = np.array([r[k] for r in cal]); return float(v.mean()), float(v.std())
    mu_b, sd_b = zcal("log_rms"); mu_r, sd_r = zcal("residu")
    for r in rows:
        r["z_baseline"] = (r["log_rms"] - mu_b) / sd_b
        r["z_residu"] = (r["residu"] - mu_r) / sd_r
        for t in SCORE_TRAITS:
            r["z_" + t] = (r[t] - mus[t]) / sds[t]

    def design(sub, cols):
        return np.array([[r[c] for c in cols] for r in sub], float)
    models = {}
    for nom, cols in (("A", ["z_baseline"]),
                      ("B", ["z_baseline", "z_residu"]),
                      ("C", ["z_baseline"] + ["z_" + t for t in SCORE_TRAITS])):
        w, info = logistic_fit(design(cal, cols), lab_cal, lam=1.0)
        scores = predict(design(rows, cols), w)
        for r, s in zip(rows, scores):
            r["score_" + nom] = float(s)
        models[nom] = {"colonnes": cols,
                       "coefficients": [float(v) for v in w], **info}

    dir_base = 1 if auc(base_cal, lab_cal) >= 0.5 else -1

    def aucs(sub):
        y = np.array([r["label"] for r in sub]); out = {}
        for nom in "ABC":
            out["auc_" + nom] = auc([r["score_" + nom] for r in sub], y)
        out["auc_baseline_dirigee"] = auc(
            [dir_base * r["log_rms"] for r in sub], y)
        out["auc_structure"] = auc([r["score_structure"] for r in sub], y)
        out["auc_residu"] = auc([r["residu"] for r in sub], y)
        out["gain_B_moins_A"] = out["auc_B"] - out["auc_A"]
        out["gain_C_moins_A"] = out["auc_C"] - out["auc_A"]
        return out

    auc_cal = aucs(cal); auc_res = aucs(res)
    porte = bool(auc_res["gain_B_moins_A"] > 0.03)

    # Bootstrap par sujet réservé, scores fixés.
    rng = np.random.default_rng(20261229)
    by_suj = defaultdict(list)
    for r in res:
        by_suj[r["groupe"]].append(r)
    sujets_res = sorted(by_suj); gains = []
    for _ in range(2000):
        draw = rng.choice(sujets_res, size=len(sujets_res), replace=True)
        sub = [r for s in draw for r in by_suj[int(s)]]
        y = np.array([r["label"] for r in sub])
        if y.sum() in (0, len(y)):
            continue
        gains.append(auc([r["score_B"] for r in sub], y)
                     - auc([r["score_A"] for r in sub], y))
    gains = np.array(gains)
    boot = {"n_tirages_valides": int(len(gains)),
            "ic95_percentile": [float(np.percentile(gains, 2.5)),
                                float(np.percentile(gains, 97.5))],
            "mediane": float(np.median(gains)),
            "fraction_gain_positif": float(np.mean(gains > 0)),
            "fraction_gain_sup_003": float(np.mean(gains > 0.03))}

    def effectif(sub):
        return {"fenetres": len(sub),
                "sujets": len({r["groupe"] for r in sub}),
                "label1_escaliers": int(sum(r["label"] for r in sub)),
                "label0_marche": int(len(sub) - sum(r["label"] for r in sub))}
    effectifs = {}
    for nom, sub in (("calibration", cal), ("reserve", res)):
        effectifs[nom] = {
            "total": effectif(sub),
            "label1_escaliers": effectif([r for r in sub if r["label"] == 1]),
            "label0_marche": effectif([r for r in sub if r["label"] == 0]),
            "fenetres_par_sujet": {str(s): sum(1 for r in sub if r["groupe"] == s)
                                   for s in sorted({r["groupe"] for r in sub})}}
    par_sujet_res = {}
    for s in sujets_res:
        sub = by_suj[s]
        if len({r["label"] for r in sub}) == 2:
            par_sujet_res[str(s)] = aucs(sub)
    gains_sujet = [v["gain_B_moins_A"] for v in par_sujet_res.values()]
    resume_sujet = {
        "sujets_reserve_avec_deux_etiquettes": len(par_sujet_res),
        "gain_par_sujet_mediane": float(np.median(gains_sujet)) if gains_sujet else None,
        "gain_par_sujet_q1_q3": ([float(np.percentile(gains_sujet, 25)),
                                  float(np.percentile(gains_sujet, 75))]
                                 if gains_sujet else None),
        "fraction_sujets_gain_positif": (float(np.mean(np.array(gains_sujet) > 0))
                                         if gains_sujet else None)}

    def corr(sub, a, b):
        return float(np.corrcoef([r[a] for r in sub], [r[b] for r in sub])[0, 1])

    fields = (["bloc", "groupe", "sujet", "code", "label", "fichier",
               "sha256_fichier", "run_id", "start", "selection_hash",
               "score_structure", "residu", "z_baseline", "z_residu",
               "score_A", "score_B", "score_C"] + TRAITS)
    with open(HERE / "fenetres.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader()
        w.writerows({k: r[k] for k in fields} for r in rows)
    with open(HERE / "evaluation.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["bloc", "groupe", "label", "log_rms", "score_structure",
                    "residu", "score_A", "score_B", "score_C"])
        for r in rows:
            w.writerow([r["bloc"], r["groupe"], r["label"], r["log_rms"],
                        r["score_structure"], r["residu"], r["score_A"],
                        r["score_B"], r["score_C"]])
    with open(HERE / "evaluation_apport.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(TRAITS + ["label", "groupe", "bloc"])
        for r in rows:
            w.writerow([r[t] for t in TRAITS] + [r["label"], r["groupe"], r["bloc"]])
    snap = sorted(cal, key=lambda r: r["selection_hash"])
    with open(HERE / "snapshots_calibration.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(TRAITS)
        for r in snap:
            w.writerow([r[t] for t in TRAITS])
    dico = [("bloc", "0 calibration 34 sujets hash; 1 reserve 17 sujets hash"),
            ("groupe/sujet", "sujet WISDM 1600-1650, disjoint par bloc"),
            ("code/label", "A marche label 0; C escaliers label 1"),
            ("fichier/sha256_fichier", "entree phone accel source, hash, brut non conserve"),
            ("run_id/start", "segment contigu dans le fichier; debut fenetre apres garde 200/200"),
            ("selection_hash", "hash plafond 10 fenetres par sujet x etiquette"),
            ("score_structure", "moyenne z diriges 6 traits forme, calibration seulement"),
            ("residu", "structure residualisee OLS sur log_rms calibration"),
            ("score_A/B/C", "logits logistiques L2 lambda1 calibration seulement"),
            ("log_rms", "baseline log RMS centre de la norme acceleration telephone m/s2"),
            ("log_spectral_centroid", "forme RMS1 log centroide f>=0.3Hz Hann sr nominal 20Hz"),
            ("spectral_entropy", "forme entropie spectrale normalisee f>=0.3Hz"),
            ("band_ratio_gait", "forme puissance 1-3 / 0.3-9 Hz"),
            ("hjorth_mobility", "forme sqrt(var diff/var)"),
            ("zero_cross_rate", "forme fraction changements signe"),
            ("log_mean_abs_diff", "forme log mean abs diff")]
    with open(HERE / "dictionnaire_colonnes.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["colonne", "definition"]); w.writerows(dico)

    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1")

    def run(cmd, out):
        p = subprocess.run(cmd, capture_output=True, text=True, env=env)
        pathlib.Path(str(out) + ".stdout").write_text(p.stdout)
        pathlib.Path(str(out) + ".stderr").write_text(p.stderr)
        return p.returncode

    # Évaluation primaire : route --apport-structure du monolithe.
    out_apport = HERE / "apport_structure_monolithe.json"
    rc_apport = run([sys.executable, str(MONO), "--apport-structure",
                     "--enable-apport-structure",
                     "--input", str(HERE / "evaluation_apport.csv"),
                     "--baseline", "log_rms",
                     "--traits", ",".join(SCORE_TRAITS),
                     "--label", "label", "--groupe", "groupe",
                     "--bloc", "bloc", "--gain-min", "0.03", "--l2", "1.0",
                     "--output", str(out_apport)], out_apport)
    apport = json.loads(out_apport.read_text()) if out_apport.exists() else {}
    gain_route = (apport.get("hors_echantillon") or {}).get("gain_auc_B_moins_A")
    ecart_route = (abs(gain_route - auc_res["gain_B_moins_A"])
                   if gain_route is not None else None)
    print("route apport rc", rc_apport, apport.get("statut"),
          "gain", gain_route, "ecart runner", ecart_route, flush=True)

    rotations = {}
    if not args.skip_rotation:
        for t in TRAITS:
            out = HERE / ("rotation_%s.json" % t)
            rc = run([sys.executable, str(MONO), "--rotation", "--input",
                      str(HERE / "snapshots_calibration.csv"),
                      "--control", t, "--seed", SEED, "--n-null", "0",
                      "--n-boot", "50", "--families-json", json.dumps(FAMILIES),
                      "--politique-primaire", "abstention",
                      "--output", str(out)], out)
            d = json.loads(out.read_text()) if out.exists() else {}
            sp = d.get("selection_primaire") or {}
            rotations[t] = {"rc": rc, "statut_rotation": d.get("statut"),
                            "selection_primaire": sp}
            print("rotation", t, rc, sp.get("statut"), sp.get("primaire"),
                  flush=True)

    mono_sha_apres = sha(MONO.read_bytes())
    resultats = {
        "protocole_sha256": sha((HERE / "PROTOCOLE_GELE.md").read_bytes()),
        "monolithe_sha256_avant": mono_sha_avant,
        "monolithe_sha256_apres": mono_sha_apres,
        "monolithe_sha256_attendu": MONO_SHA_ATTENDU,
        "monolithe_inchange": mono_sha_avant == mono_sha_apres == MONO_SHA_ATTENDU,
        "archive": archive_info,
        "fichiers_source": fichiers,
        "codes_exclus_lignes": dict(sorted(codes_exclus.items())),
        "exclusions": dict(sorted(exclus.items())),
        "fenetres_candidates_avant_plafond": len(candidates),
        "sujets_calibration_declares": sorted(cal_sujets),
        "sujets_reserve_declares": sorted(res_sujets),
        "effectifs": effectifs,
        "directions_score": dirs,
        "auc_calibration_traits": auc_trait_cal,
        "auc_reserve_traits": {t: auc([r[t] for r in res],
                                      [r["label"] for r in res])
                               for t in TRAITS},
        "moyennes_calibration": mus, "ecarts_types_calibration": sds,
        "residualisation_ols": {"a": a_ols, "b": b_ols},
        "direction_baseline": dir_base, "modeles": models,
        "auc_calibration": auc_cal, "auc_reserve": auc_res,
        "par_sujet_reserve": par_sujet_res,
        "resume_gain_par_sujet_reserve": resume_sujet,
        "bootstrap_sujet_reserve": boot,
        "correlations": {
            "structure_log_rms_cal": corr(cal, "score_structure", "log_rms"),
            "structure_log_rms_res": corr(res, "score_structure", "log_rms"),
            "residu_log_rms_res": corr(res, "residu", "log_rms")},
        "porte_primaire": {"regle": "AUC reservee B-A > 0,03 strict",
                           "gain": auc_res["gain_B_moins_A"], "tenue": porte},
        "route_apport_structure": {"rc": rc_apport,
                                   "statut": apport.get("statut"),
                                   "gain": gain_route,
                                   "ecart_absolu_runner_route": ecart_route,
                                   "fichier": "apport_structure_monolithe.json"},
        "rotations": rotations}
    (HERE / "resultats.json").write_text(
        json.dumps(resultats, indent=1, ensure_ascii=False))
    (HERE / "PROVENANCE.md").write_text(
        "# Provenance — apport troisième terrain (WISDM)\n\n"
        "Verdict d'abord : voir `resultats.json` (porte primaire) et le "
        "rapport `RAPPORT_APPORT_TROISIEME_TERRAIN.md`. Rien publié, lot privé.\n\n"
        "- Source complète : Weiss, G. (2019). WISDM Smartphone and "
        "Smartwatch Activity and Biometrics Dataset [Dataset]. UCI "
        "Machine Learning Repository. DOI 10.24432/C5HK59. Page : "
        "https://archive.ics.uci.edu/dataset/507/wisdm+smartphone+and+"
        "smartwatch+activity+and+biometrics+dataset\n"
        "- Licence : Creative Commons Attribution 4.0 International "
        "(CC BY 4.0), déclarée sur la page UCI. Attribution : Gary M. "
        "Weiss / WISDM Lab, Fordham University, via UCI.\n"
        "- Nature des lignes : mesures instrumentales réelles "
        "d'accéléromètre de smartphone en poche (m/s²), 51 sujets "
        "(1600–1650), activités scriptées de 3 minutes, fréquence "
        "nominale 20 Hz. Étiquettes = codes d'activité du protocole "
        "(A marche, C escaliers), pas des mots humains, pas des "
        "échantillons hypothétiques, aucune donnée clinique.\n"
        "- Production des valeurs : fenêtres de 200 échantillons de la "
        "norme d'accélération, garde 200/200, plafond 10 par sujet × "
        "étiquette par hash, baseline log_rms et 6 traits de forme sur "
        "signal normalisé RMS=1 selon `PROTOCOLE_GELE.md` (gelé avant "
        "téléchargement, SHA-256 dans `PROTOCOLE_GELE.sha256`). "
        "Directions/standardisation/résidualisation/modèles : "
        "calibration seulement (34 sujets), réservé 17 sujets disjoints.\n"
        "- Archive téléchargée : %s\n"
        "- Fichiers source phone/accel utilisés (octets, SHA-256, "
        "lignes) : voir `resultats.json` clé `fichiers_source` ; "
        "SHA-256 par fenêtre dans `fenetres.csv`. Archive brute non "
        "conservée dans le checkpoint, retéléchargeable à la source "
        "par `runner.py`.\n"
        "- Ce qui manque : démographie des sujets, distinction "
        "montée/descente dans le code C, taux d'échantillonnage réel "
        "exact par fenêtre (nominal 20 Hz), orientation du téléphone, "
        "flux montre/gyroscope non utilisés par protocole.\n"
        % json.dumps(archive_info, ensure_ascii=False))
    print(json.dumps({"n_cal": len(cal), "n_res": len(res),
                      "sujets_cal": len({r["groupe"] for r in cal}),
                      "sujets_res": len({r["groupe"] for r in res}),
                      "auc_cal": auc_cal, "auc_res": auc_res,
                      "porte": porte, "boot": boot,
                      "route": apport.get("statut"),
                      "monolithe_inchange": resultats["monolithe_inchange"]},
                     indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
