#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runner apport confondants, terrain neuf Parkinsons Telemonitoring.
Protocole gelé PROTOCOLE_GELE.md (SHA consigné) avant téléchargement.
Retélécharge, recalcule, lance la route monolithe 2.14.0 et les
gardes, bootstrap sujet descriptif. Privé, rien publié.
"""
import csv
import hashlib
import json
import math
import pathlib
import subprocess
import sys
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MONOLITHE = ROOT / "monolith" / "TLog_Universel_Propre.py"
URL = ("https://archive.ics.uci.edu/ml/machine-learning-databases/"
       "parkinsons/telemonitoring/parkinsons_updrs.data")
TRAITS = ["log10_jitter_ppq5", "log10_shimmer_apq11", "log10_nhr",
          "RPDE", "DFA", "PPE"]
CONFONDANTS = ["age", "sex", "test_time"]


def sha_text(t):
    return hashlib.sha256(t.encode()).hexdigest()


def auc(y, s):
    y = np.asarray(y, float); s = np.asarray(s, float)
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    ordre = np.argsort(np.concatenate([pos, neg]), kind="mergesort")
    rangs = np.empty(len(ordre), float)
    vals = np.concatenate([pos, neg])[ordre]
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[j + 1] == vals[i]:
            j += 1
        rangs[ordre[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((rangs[:len(pos)].sum()
                  - len(pos) * (len(pos) + 1) / 2)
                 / (len(pos) * len(neg)))


def main():
    brut = HERE / "parkinsons_updrs.data"
    if not brut.exists():
        urllib.request.urlretrieve(URL, brut)
    data = brut.read_bytes()
    lignes = data.decode("utf-8", "replace").strip().splitlines()
    entete = [c.strip() for c in lignes[0].split(",")]
    rows = []
    for rang, ligne in enumerate(lignes[1:]):
        vals = [c.strip() for c in ligne.split(",")]
        if len(vals) != len(entete):
            continue
        rows.append((rang, dict(zip(entete, vals))))
    sujets = sorted({int(float(r["subject#"])) for _, r in rows})
    tri_sujets = sorted(
        sujets, key=lambda s: sha_text(f"20261229-parkinsons-{s}"))
    cal_sujets, res_sujets = tri_sujets[:28], tri_sujets[28:]
    bloc_de = {s: 0 for s in cal_sujets}
    bloc_de.update({s: 1 for s in res_sujets})
    par_sujet = {}
    for rang, r in rows:
        par_sujet.setdefault(int(float(r["subject#"])), []).append(
            (rang, r))
    retenues, exclues_log = [], 0
    for s in sujets:
        cand = sorted(
            par_sujet[s],
            key=lambda x: sha_text(
                f"20261229-parkinsons-{s}-{x[0]}"))[:50]
        for rang, r in cand:
            try:
                jp = float(r["Jitter:PPQ5"])
                sa = float(r["Shimmer:APQ11"])
                nhr = float(r["NHR"])
                if jp <= 0 or sa <= 0 or nhr <= 0:
                    exclues_log += 1
                    continue
                retenues.append({
                    "groupe": s, "bloc": bloc_de[s],
                    "motor_UPDRS": float(r["motor_UPDRS"]),
                    "HNR": float(r["HNR"]),
                    "log10_jitter_ppq5": math.log10(jp),
                    "log10_shimmer_apq11": math.log10(sa),
                    "log10_nhr": math.log10(nhr),
                    "RPDE": float(r["RPDE"]),
                    "DFA": float(r["DFA"]),
                    "PPE": float(r["PPE"]),
                    "age": float(r["age"]),
                    "sex": float(r["sex"]),
                    "test_time": float(r["test_time"]),
                })
            except (ValueError, KeyError):
                exclues_log += 1
    cal = [r for r in retenues if r["bloc"] == 0]
    seuil = float(np.median([r["motor_UPDRS"] for r in cal]))
    for r in retenues:
        r["y"] = 1 if r["motor_UPDRS"] > seuil else 0
    cols = (["HNR"] + TRAITS + CONFONDANTS
            + ["y", "groupe", "bloc", "motor_UPDRS"])
    eval_csv = HERE / "evaluation_apport.csv"
    with eval_csv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in retenues:
            w.writerow({c: r[c] for c in cols})

    def route(extra, sortie):
        cmd = [sys.executable, str(MONOLITHE), "--apport-structure",
               "--enable-apport-structure",
               "--input", str(eval_csv), "--baseline", "HNR",
               "--traits", ",".join(TRAITS), "--label", "y",
               "--groupe", "groupe", "--bloc", "bloc",
               "--gain-min", "0.03", "--output", str(sortie)] + extra
        proc = subprocess.run(cmd, capture_output=True, text=True)
        return proc.returncode, json.loads(
            pathlib.Path(sortie).read_text())

    code, out = route(["--confondants", ",".join(CONFONDANTS)],
                      HERE / "apport_monolithe.json")
    code_sans, out_sans = route(
        [], HERE / "garde_sans_declaration.json")
    code_aucun, out_aucun = route(
        ["--aucun-confondu-connu"], HERE / "garde_aucun_declare.json")

    # Réplication scores A_conf/B_conf pour bootstrap sujet,
    # gain vérifié égal à la route.
    mat = {c: np.array([r[c] for r in retenues], float)
           for c in cols}
    y, bloc = mat["y"], mat["bloc"]
    mcal, mres = bloc == 0, bloc == 1
    directions, structure = {}, np.zeros(len(retenues))
    for t in TRAITS:
        a = auc(y[mcal], mat[t][mcal])
        directions[t] = 1 if a >= 0.5 else -1
        v = mat[t]
        structure += directions[t] * (v - v[mcal].mean()) \
            / v[mcal].std()
    structure /= len(TRAITS)

    def z(v):
        return (v - v[mcal].mean()) / v[mcal].std()

    design_ols = np.column_stack(
        [np.ones(len(y)), z(mat["HNR"])]
        + [z(mat[c]) for c in CONFONDANTS])
    coef, *_ = np.linalg.lstsq(design_ols[mcal], structure[mcal],
                               rcond=None)
    residu_aj = structure - design_ols @ coef
    # Coefficients logistiques repris de la sortie route.
    modeles = out["modeles"]

    def score(nom, X):
        w = np.array(modeles[nom]["coefficients"], float)
        return np.column_stack([np.ones(len(y)), X]) @ w

    X_a = np.column_stack([z(mat["HNR"])]
                          + [z(mat[c]) for c in CONFONDANTS])
    X_b = np.column_stack([X_a, z(residu_aj)])
    s_a = score("A_avec_confonduants", X_a)
    s_b = score("B_avec_confonduants_plus_residu_ajuste", X_b)
    gain_rep = auc(y[mres], s_b[mres]) - auc(y[mres], s_a[mres])
    gain_route = out["hors_echantillon"]["gain_avec_confonduants"]
    rng = np.random.default_rng(20261229)
    groupes_res = sorted(set(mat["groupe"][mres].astype(int)))
    gains_boot = []
    for _ in range(2000):
        tirage = rng.choice(groupes_res, size=len(groupes_res),
                            replace=True)
        idx = np.concatenate([
            np.where(mres & (mat["groupe"] == g))[0]
            for g in tirage])
        if len(np.unique(y[idx])) < 2:
            continue
        gains_boot.append(auc(y[idx], s_b[idx])
                          - auc(y[idx], s_a[idx]))
    gains_boot = np.array(gains_boot)
    with (HERE / "scores_reserve.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["groupe", "y", "score_A_conf", "score_B_conf"])
        for i in np.where(mres)[0]:
            w.writerow([int(mat["groupe"][i]), int(y[i]),
                        s_a[i], s_b[i]])
    resultats = {
        "protocole_sha256": hashlib.sha256(
            (HERE / "PROTOCOLE_GELE.md").read_bytes()).hexdigest(),
        "monolithe_sha256": hashlib.sha256(
            MONOLITHE.read_bytes()).hexdigest(),
        "source_url": URL,
        "source_octets": len(data),
        "source_sha256": hashlib.sha256(data).hexdigest(),
        "lignes_lues": len(rows), "sujets": len(sujets),
        "sujets_calibration": cal_sujets,
        "sujets_reserve": res_sujets,
        "lignes_retenues": len(retenues),
        "exclues_log_ou_illisible": exclues_log,
        "seuil_motor_updrs_mediane_calibration": seuil,
        "effectifs": out.get("effectifs"),
        "statut_route": out.get("statut"), "code_route": code,
        "auc_reserve": out.get("auc_reserve"),
        "auc_calibration": out.get("auc_calibration"),
        "hors_echantillon": out.get("hors_echantillon"),
        "directions_traits": directions,
        "gain_replique_runner": gain_rep,
        "ecart_gain_runner_route": gain_rep - gain_route,
        "bootstrap_sujet_reserve": {
            "tirages": int(len(gains_boot)), "graine": 20261229,
            "mediane": float(np.median(gains_boot)),
            "ic95": [float(np.percentile(gains_boot, 2.5)),
                     float(np.percentile(gains_boot, 97.5))],
            "fraction_gain_positif": float(
                np.mean(gains_boot > 0)),
            "fraction_gain_sup_003": float(
                np.mean(gains_boot > 0.03))},
        "gardes": {
            "sans_declaration": {
                "code": code_sans,
                "statut": out_sans.get("statut")},
            "aucun_declare_controle_logiciel": {
                "code": code_aucun,
                "statut": out_aucun.get("statut"),
                "gain_sans": out_aucun.get(
                    "hors_echantillon", {}).get(
                        "gain_sans_confonduants"),
                "gain_avec": out_aucun.get(
                    "hors_echantillon", {}).get(
                        "gain_avec_confonduants")}},
    }
    (HERE / "resultats.json").write_text(
        json.dumps(resultats, indent=2, ensure_ascii=False))
    print(json.dumps(resultats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
