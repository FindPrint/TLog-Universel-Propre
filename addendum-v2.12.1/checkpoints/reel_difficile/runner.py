#!/usr/bin/env python3
"""Science 1 reel difficile groupe - runner selon PROTOCOLE_GELE.md.

Lit le zip RAVDESS speech (non modifie), calcule les traits geles,
construit le score sur calibration seulement, lance les gardes du
monolithe 2.12.0 (rotation anti-bord + evaluation gardee) et les
refus/abstentions geles. Aucun reglage apres resultats.
"""
import csv
import hashlib
import io
import json
import math
import os
import pathlib
import subprocess
import sys
import wave
import zipfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MONO = ROOT / "monolith" / "TLog_Universel_Propre.py"
ZIP = HERE / "Audio_Speech_Actors_01-24.zip"
TRAITS = ["log_rms", "log_spectral_centroid", "spectral_entropy",
          "band_ratio_voice", "hjorth_mobility", "zero_cross_rate",
          "log_mean_abs_diff"]
SCORE_TRAITS = TRAITS[1:]
FAMILIES = [["log_rms"],
            ["log_spectral_centroid", "spectral_entropy",
             "band_ratio_voice"],
            ["hjorth_mobility", "zero_cross_rate",
             "log_mean_abs_diff"]]
EMO_LABEL = {5: 1, 6: 1, 2: 0, 4: 0}
SEED = "20261229"


def auc(s, y):
    s = np.asarray(s, dtype=float)
    y = np.asarray(y, dtype=int)
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s), dtype=float)
    ranks[order] = np.arange(1, len(s) + 1)
    # rangs moyens pour les ex aequo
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


def main():
    rows = []
    exclus = []
    n_zip_wav = 0
    with zipfile.ZipFile(ZIP) as z:
        names = sorted(n for n in z.namelist()
                       if n.lower().endswith(".wav"))
        n_zip_wav = len(names)
        parsed = []
        for name in names:
            base = pathlib.PurePosixPath(name).name
            parts = base[:-4].split("-")
            if len(parts) != 7:
                exclus.append({"fichier": name, "raison": "nom illisible"})
                continue
            modality, vocal, emo, inten, stmt, rep, actor = (
                int(v) for v in parts)
            if emo not in EMO_LABEL:
                continue
            parsed.append((actor, emo, inten, stmt, rep, name))
        parsed.sort()
        for actor, emo, inten, stmt, rep, name in parsed:
            try:
                raw = z.read(name)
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
                               "raison": "%s: %s" % (type(exc).__name__, exc)})
                continue
            rows.append({
                "bloc": 0 if actor <= 16 else 1,
                "groupe": actor,
                "label": EMO_LABEL[emo],
                "emotion": emo,
                "intensite": inten,
                "enonce": stmt,
                "repetition": rep,
                "fichier": pathlib.PurePosixPath(name).name,
                "sr": sr,
                "duree_s": len(x) / sr,
                **{TRAITS[j]: t[j] for j in range(len(TRAITS))},
            })

    cal = [r for r in rows if r["bloc"] == 0]
    res = [r for r in rows if r["bloc"] == 1]
    dirs, mus, sds, auc_cal_trait = {}, {}, {}, {}
    lab_cal = np.array([r["label"] for r in cal])
    for t in SCORE_TRAITS:
        v = np.array([r[t] for r in cal])
        a = auc(v, lab_cal)
        auc_cal_trait[t] = a
        dirs[t] = 1 if a >= 0.5 else -1
        mus[t] = float(v.mean())
        sds[t] = float(v.std())  # ddof=0, gele
    for r in rows:
        r["score"] = float(np.mean(
            [dirs[t] * (r[t] - mus[t]) / sds[t] for t in SCORE_TRAITS]))

    with open(HERE / "fenetres.csv", "w", newline="") as fh:
        fields = ["bloc", "groupe", "label", "emotion", "intensite",
                  "enonce", "repetition", "fichier", "sr", "duree_s",
                  "score"] + TRAITS
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows({k: r[k] for k in fields} for r in rows)
    with open(HERE / "evaluation.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["score", "log_rms", "label", "groupe", "bloc"])
        for r in rows:
            w.writerow([r["score"], r["log_rms"], r["label"],
                        r["groupe"], r["bloc"]])
    with open(HERE / "snapshots_calibration.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(TRAITS)
        for r in cal:
            w.writerow([r[t] for t in TRAITS])
    # Fuite gelee : moitie des lignes de l'acteur 17 (reserve) en bloc 0.
    idx17 = [i for i, r in enumerate(rows) if r["groupe"] == 17]
    fuite_idx = set(idx17[::2])
    with open(HERE / "evaluation_fuite.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["score", "log_rms", "label", "groupe", "bloc"])
        for i, r in enumerate(rows):
            w.writerow([r["score"], r["log_rms"], r["label"],
                        r["groupe"], 0 if i in fuite_idx else r["bloc"]])
    dico = [
        ("bloc", "0 calibration acteurs 01-16 ; 1 reserve acteurs 17-24"),
        ("groupe", "acteur RAVDESS 1-24 (groupe disjoint par bloc)"),
        ("label", "1 emotions actees 05 angry + 06 fearful ; "
                  "0 emotions 02 calm + 04 sad"),
        ("emotion", "code emotion du jeu (02/04/05/06 gardes)"),
        ("intensite", "code intensite du jeu (01 normal, 02 strong)"),
        ("enonce", "code enonce du jeu (01/02)"),
        ("repetition", "code repetition du jeu (01/02)"),
        ("fichier", "nom .wav source dans le zip (non republie)"),
        ("sr", "frequence d'echantillonnage Hz lue dans le .wav"),
        ("duree_s", "duree du fichier en secondes"),
        ("score", "moyenne des z diriges des 6 traits de forme, "
                  "directions/moyennes/ecarts-types calibration seulement"),
        ("log_rms", "baseline declaree : log RMS amplitude globale"),
        ("log_spectral_centroid", "forme, signal normalise RMS=1, "
                                  "log centroide spectral f>=20 Hz Hann"),
        ("spectral_entropy", "forme, entropie spectrale normalisee f>=20 Hz"),
        ("band_ratio_voice", "forme, puissance 300-3400 / 20-12000 Hz"),
        ("hjorth_mobility", "forme, sqrt(var(diff y)/var y), y normalise"),
        ("zero_cross_rate", "forme, fraction changements de signe y-mean"),
        ("log_mean_abs_diff", "forme, log mean|diff y|, y normalise"),
    ]
    with open(HERE / "dictionnaire_colonnes.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["colonne", "definition"])
        w.writerows(dico)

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

    def evalrun(name, extra, inp="evaluation.csv"):
        out = HERE / ("%s.json" % name)
        rc = run([sys.executable, str(MONO), "--evaluation-gardee",
                  "--enable-evaluation-gardee",
                  "--input", str(HERE / inp), "--score", "score",
                  "--label", "label", "--bloc", "bloc",
                  "--gain-min", "0.03", "--n-null", "999",
                  "--seed", SEED, "--output", str(out)] + extra, out)
        d = json.loads(out.read_text()) if out.exists() else {}
        print(name, rc, d.get("statut"), flush=True)
        return rc, d

    rc_ev, ev = evalrun("evaluation_gardee",
                        ["--baseline", "log_rms", "--groupe", "groupe"])
    rc_nb, nb = evalrun("refus_sans_baseline", ["--groupe", "groupe"])
    rc_ng, ng = evalrun("sans_groupe", ["--baseline", "log_rms"])
    rc_fu, fu = evalrun("refus_fuite_groupe",
                        ["--baseline", "log_rms", "--groupe", "groupe"],
                        "evaluation_fuite.csv")

    # AUC descriptives par acteur reserve (hors monolithe, rapportees
    # comme detail, jamais comme porte ni reglage).
    par_acteur = {}
    for actor in sorted(set(r["groupe"] for r in res)):
        sub = [r for r in res if r["groupe"] == actor]
        y = np.array([r["label"] for r in sub])
        d_score = 1 if auc([r["score"] for r in cal], lab_cal) >= 0.5 else -1
        d_base = 1 if auc([r["log_rms"] for r in cal], lab_cal) >= 0.5 else -1
        par_acteur[str(actor)] = {
            "n": len(sub),
            "auc_score": auc([d_score * r["score"] for r in sub], y),
            "auc_baseline": auc([d_base * r["log_rms"] for r in sub], y),
        }
        par_acteur[str(actor)]["gain"] = (
            par_acteur[str(actor)]["auc_score"]
            - par_acteur[str(actor)]["auc_baseline"])

    zip_sha = hashlib.sha256(ZIP.read_bytes()).hexdigest()
    zip_md5 = hashlib.md5(ZIP.read_bytes()).hexdigest()
    resultats = {
        "protocole_sha256": hashlib.sha256(
            (HERE / "PROTOCOLE_GELE.md").read_bytes()).hexdigest(),
        "monolithe_sha256": hashlib.sha256(MONO.read_bytes()).hexdigest(),
        "zip": {"fichier": ZIP.name, "octets": ZIP.stat().st_size,
                "sha256": zip_sha, "md5": zip_md5,
                "n_wav_dans_zip": n_zip_wav},
        "n_calibration": len(cal), "n_reserve": len(res),
        "positifs_calibration": int(lab_cal.sum()),
        "positifs_reserve": int(sum(r["label"] for r in res)),
        "acteurs_calibration": sorted(set(r["groupe"] for r in cal)),
        "acteurs_reserve": sorted(set(r["groupe"] for r in res)),
        "exclus": exclus,
        "directions_score": dirs,
        "auc_calibration_traits_score": auc_cal_trait,
        "moyennes_calibration": mus, "ecarts_types_calibration": sds,
        "rotations": rotations,
        "evaluation_rc": rc_ev, "evaluation": ev,
        "refus_sans_baseline": {"rc": rc_nb, "statut": nb.get("statut")},
        "sans_groupe": {"rc": rc_ng, "statut": ng.get("statut"),
                        "nul_transversal": ng.get("nul_transversal")},
        "refus_fuite_groupe": {"rc": rc_fu, "statut": fu.get("statut"),
                               "qualification_transversale":
                                   fu.get("qualification_transversale")},
        "par_acteur_reserve_descriptif": par_acteur,
    }
    (HERE / "resultats.json").write_text(
        json.dumps(resultats, indent=1, ensure_ascii=False))
    print(json.dumps({
        "n_cal": len(cal), "n_res": len(res), "exclus": len(exclus),
        "evaluation_statut": ev.get("statut"),
        "hors_echantillon": ev.get("hors_echantillon"),
        "nul": ev.get("nul_transversal"),
        "refus": [nb.get("statut"), ng.get("statut"), fu.get("statut")],
    }, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
