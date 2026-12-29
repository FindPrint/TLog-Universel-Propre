#!/usr/bin/env python3
"""Test 3 — terrain amplitude faible par construction (synthetique groupe).

Implemente PROTOCOLE_GELE.md a la lettre. Verifie le SHA du protocole gele
et du monolithe (lecture seule) avant generation. Deterministe : relance =
memes chiffres. Prive, rien publie, aucune integration.
"""
import csv
import hashlib
import json
import math
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MONOLITH = ROOT / "monolith" / "TLog_Universel_Propre.py"
MONOLITH_SHA = ("fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d"
                "20e64908ffd")
FS = 1000.0
N = 2000
PAIRS = 16
TRAITS = ["env_autocorr_lag250", "hjorth_mobility", "spectral_entropy",
          "zero_cross_rate", "band_ratio_mod"]
FAMILIES = [["env_autocorr_lag250", "band_ratio_mod"],
            ["hjorth_mobility", "zero_cross_rate"],
            ["spectral_entropy"]]


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def auc(y, s):
    """AUC Mann-Whitney, egalites au rang moyen."""
    y = np.asarray(y, dtype=float)
    s = np.asarray(s, dtype=float)
    pos, neg = s[y == 1], s[y == 0]
    vals = np.concatenate([pos, neg])
    ordre = np.argsort(vals, kind="mergesort")
    sorted_vals = vals[ordre]
    rangs = np.empty(len(vals), dtype=float)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and sorted_vals[j + 1] == sorted_vals[i]:
            j += 1
        rangs[i:j + 1] = 0.5 * (i + j) + 1.0
        i = j + 1
    rang_pos = float(np.sum(rangs[ordre < len(pos)]))
    return float((rang_pos - len(pos) * (len(pos) + 1) / 2.0)
                 / (len(pos) * len(neg)))


def subject_params(g):
    rng = np.random.default_rng(2026122900 + g)
    return {
        "sujet_id": g,
        "carrier_hz": float(rng.uniform(38.0, 68.0)),
        "period_samples": float(rng.uniform(235.0, 265.0)),
        "sigma_samples": float(rng.uniform(28.0, 44.0)),
        "base_level": float(rng.uniform(0.20, 0.35)),
        "burst_amp": float(rng.uniform(0.85, 1.30)),
        "noise_sd": float(rng.uniform(0.12, 0.25)),
    }


def envelope_label1(par, phase, amp_mult):
    n = np.arange(N, dtype=float)
    period = par["period_samples"]
    env = np.full(N, par["base_level"], dtype=float)
    k_min = math.floor((-period - phase) / period)
    k_max = math.ceil((N + period - phase) / period)
    for k in range(k_min, k_max + 1):
        centre = phase + k * period
        if -period <= centre <= N + period:
            env = env + par["burst_amp"] * amp_mult * np.exp(
                -0.5 * ((n - centre) / par["sigma_samples"]) ** 2)
    return env


def traits(x):
    # Enveloppe estimee : moyenne mobile centree de |x|, fenetre 25.
    padded = np.pad(np.abs(x), 12, mode="reflect")
    env_est = np.convolve(padded, np.ones(25) / 25.0, mode="valid")
    a = env_est[:-250] - np.mean(env_est[:-250])
    b = env_est[250:] - np.mean(env_est[250:])
    env_autocorr = float((a @ b) / math.sqrt(float(a @ a) * float(b @ b)))
    hjorth = float(math.sqrt(np.var(np.diff(x)) / np.var(x)))
    hann = np.hanning(N)
    psd = np.abs(np.fft.rfft(x * hann)) ** 2
    freqs = np.fft.rfftfreq(N, d=1.0 / FS)
    band = (freqs >= 1.0) & (freqs <= 250.0)
    p = psd[band] / np.sum(psd[band])
    spectral_entropy = float(-np.sum(p * np.log(p)) / math.log(len(p)))
    zcr = float(np.mean(x[:-1] * x[1:] < 0))
    env_psd = np.abs(np.fft.rfft((env_est - np.mean(env_est)) * hann)) ** 2
    num = np.sum(env_psd[(freqs >= 3.5) & (freqs <= 4.5)])
    den = np.sum(env_psd[(freqs >= 0.5) & (freqs <= 20.0)])
    band_ratio = float(num / den)
    return [env_autocorr, hjorth, spectral_entropy, zcr, band_ratio]


def generate():
    subjects = []
    rows = []
    n = np.arange(N, dtype=float)
    for bloc, ids in ((0, range(0, 40)), (1, range(1000, 1040))):
        for g in ids:
            par = subject_params(g)
            subjects.append(dict(par, bloc=bloc))
            for pair in range(PAIRS):
                rng = np.random.default_rng(202612300000 + g * 1000 + pair)
                phase = float(rng.uniform(0.0, par["period_samples"]))
                amp_mult = float(rng.uniform(0.85, 1.15))
                perm = rng.permutation(125)
                carrier_phase = {1: float(rng.uniform(0.0, 2.0 * math.pi)),
                                 0: float(rng.uniform(0.0, 2.0 * math.pi))}
                noise = {1: rng.normal(size=N), 0: rng.normal(size=N)}
                env1 = envelope_label1(par, phase, amp_mult)
                env0 = env1.reshape(125, 16)[perm].reshape(N)
                # Meme multi-ensemble, histogramme et RMS d'enveloppe exacts.
                assert np.array_equal(np.sort(env1), np.sort(env0))
                # RMS mathematiquement identique (meme multi-ensemble) ;
                # la somme flottante depend de l'ordre, tolerance 1e-12.
                assert abs(float(np.sqrt(np.mean(env1 ** 2)))
                           - float(np.sqrt(np.mean(env0 ** 2)))) < 1e-12
                for label, env in ((1, env1), (0, env0)):
                    raw = (env * np.sin(2.0 * math.pi * par["carrier_hz"]
                                        * n / FS + carrier_phase[label])
                           + par["noise_sd"] * noise[label])
                    rms_pre = float(np.sqrt(np.mean(raw ** 2)))
                    x = raw / rms_pre
                    assert abs(float(np.sqrt(np.mean(x ** 2))) - 1.0) < 1e-12
                    row = {"sujet_id": g, "bloc": bloc, "paire_id": pair,
                           "label": label, "log_rms": 0.0,
                           "log_rms_pre": math.log(rms_pre)}
                    row.update(dict(zip(TRAITS, traits(x))))
                    rows.append(row)
    return subjects, rows


def fmt(v):
    return format(float(v), ".17g")


def write_csv(path, header, records):
    with open(path, "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(header)
        for rec in records:
            writer.writerow([rec[h] if isinstance(rec[h], int)
                             else fmt(rec[h]) for h in header])


def resume_rotation(rot):
    def par_controle(section):
        out = {}
        for nom, row in (section or {}).get("par_controle", {}).items():
            keep = {}
            for key, val in row.items():
                if isinstance(val, (int, float, str, bool)) or val is None:
                    keep[key] = val
                elif key in ("anti_bord", "top_fluxes"):
                    keep[key] = val
            out[nom] = keep
        return out
    return {
        "statut": rot.get("statut"),
        "qualification_qualifie": (rot.get("qualification") or {}).get(
            "qualifie"),
        "n": rot.get("n"),
        "axe_cible_controle": rot.get("axe_cible_controle"),
        "flux": rot.get("flux"),
        "selection_primaire": rot.get("selection_primaire"),
        "rotations_brutes_par_controle": par_controle(
            rot.get("rotations_brutes")),
        "rotations_familles": {
            "familles": (rot.get("rotations_familles") or {}).get(
                "familles"),
            "n_flux": (rot.get("rotations_familles") or {}).get("n_flux"),
            "n_familles": (rot.get("rotations_familles") or {}).get(
                "n_familles"),
            "par_controle": par_controle(rot.get("rotations_familles")),
        },
        "qui_mene_qui_suit": rot.get("qui_mene_qui_suit"),
        "aiguillage_route": (rot.get("aiguillage") or {}).get("route"),
        "zone_instabilite": {
            "statut": (rot.get("zone_instabilite") or {}).get("statut"),
            "etiquette": (rot.get("zone_instabilite") or {}).get(
                "etiquette"),
            "abstention_rapport_point": (
                rot.get("zone_instabilite") or {}).get(
                    "abstention_rapport_point"),
            "zone_rapportee_pct": (
                (rot.get("zone_instabilite") or {}).get("globale") or {}
            ).get("zone_rapportee_pct"),
            "largeur_rapportee_pts": (
                (rot.get("zone_instabilite") or {}).get("globale") or {}
            ).get("largeur_rapportee_pts"),
            "mediane_pct": (
                (rot.get("zone_instabilite") or {}).get("globale") or {}
            ).get("mediane_pct"),
        },
        "verdict_regime": rot.get("verdict_regime"),
        "prediction": rot.get("prediction"),
    }


def main():
    protocol = HERE / "PROTOCOLE_GELE.md"
    frozen = (HERE / "PROTOCOLE_GELE.sha256").read_text().split()[0]
    protocol_sha = sha256(protocol)
    if protocol_sha != frozen:
        raise SystemExit("protocole modifie apres gel : %s != %s"
                         % (protocol_sha, frozen))
    monolith_before = sha256(MONOLITH)
    if monolith_before != MONOLITH_SHA:
        raise SystemExit("monolithe different du SHA declare")

    subjects, rows = generate()

    cal = [r for r in rows if r["bloc"] == 0]
    held = [r for r in rows if r["bloc"] == 1]
    stats = {}
    for trait in TRAITS:
        vals_cal = np.array([r[trait] for r in cal])
        mean1 = np.mean([r[trait] for r in cal if r["label"] == 1])
        mean0 = np.mean([r[trait] for r in cal if r["label"] == 0])
        direction = 1 if mean1 - mean0 >= 0 else -1
        stats[trait] = {"moyenne_calibration": float(np.mean(vals_cal)),
                        "ecart_type_calibration_ddof0": float(
                            np.std(vals_cal)),
                        "moyenne_cal_label1": float(mean1),
                        "moyenne_cal_label0": float(mean0),
                        "direction": direction}
    for r in rows:
        r["score_structure"] = float(np.mean([
            stats[t]["direction"]
            * (r[t] - stats[t]["moyenne_calibration"])
            / stats[t]["ecart_type_calibration_ddof0"] for t in TRAITS]))

    write_csv(HERE / "sujets.csv",
              ["sujet_id", "bloc", "carrier_hz", "period_samples",
               "sigma_samples", "base_level", "burst_amp", "noise_sd"],
              subjects)
    write_csv(HERE / "donnees_traits.csv",
              ["sujet_id", "bloc", "paire_id", "label", "log_rms",
               "log_rms_pre"] + TRAITS + ["score_structure"], rows)
    write_csv(HERE / "rotation_calibration_traits.csv", TRAITS, cal)

    dictionnaire = [
        ("sujet_id", "id global du sujet simule ; 0-39 calibration, "
                     "1000-1039 reserves, disjoints"),
        ("bloc", "0 calibration, 1 reserve (hors echantillon)"),
        ("paire_id", "0-15 ; chaque paire partage le meme multi-ensemble "
                     "d'enveloppe entre label 1 et label 0"),
        ("label", "1 rafales periodiques lisses, 0 enveloppe melangee "
                  "par blocs de 16"),
        ("log_rms", "baseline declaree : log RMS apres normalisation "
                    "exacte, identiquement 0"),
        ("log_rms_pre", "diagnostic hors porte : log RMS avant "
                        "normalisation"),
        ("env_autocorr_lag250", "correlation de Pearson de l'enveloppe "
                                "estimee au lag 250 echantillons"),
        ("hjorth_mobility", "sqrt(var(diff(x))/var(x)), ddof=0"),
        ("spectral_entropy", "entropie spectrale normalisee, PSD Hann "
                             "1-250 Hz"),
        ("zero_cross_rate", "proportion de changements de signe"),
        ("band_ratio_mod", "puissance enveloppe 3,5-4,5 Hz / 0,5-20 Hz"),
        ("score_structure", "moyenne des 5 z diriges, parametres de "
                            "calibration seulement"),
    ]
    with open(HERE / "dictionnaire_donnees.csv", "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["colonne", "definition"])
        writer.writerows(dictionnaire)

    # Rotation complete, calibration traits seulement, sans label/groupe/score.
    # Tentative 1 conforme au protocole gele (--n-null 39) : refusee
    # NON_QUALIFIE par la gouvernance (permutation sans echangeabilite
    # IID declaree ; lignes groupees/appariees, IID faux, non declare).
    # Tentative 2 selon AMENDEMENT_ROTATION.md : --n-null 0, reste identique.
    def run_rotation(n_null, output):
        cmd = [sys.executable, str(MONOLITH), "--rotation",
               "--input", str(HERE / "rotation_calibration_traits.csv"),
               "--control", "env_autocorr_lag250",
               "--seed", "20261229", "--n-null", str(n_null),
               "--n-boot", "100",
               "--politique-primaire", "abstention",
               "--families-json", json.dumps(FAMILIES),
               "--output", str(HERE / output)]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode not in (0, 2):
            raise SystemExit("rotation echouee rc=%s\n%s\n%s"
                             % (proc.returncode, proc.stdout, proc.stderr))
        return proc, json.loads((HERE / output).read_text())

    proc_rot1, rotation1 = run_rotation(
        39, "rotation_tentative1_non_qualifie.json")
    proc_rot, rotation = run_rotation(0, "rotation_calibration.json")

    # Evaluation gardee monolithe, groupe = sujet, gain-min 0,03.
    cmd_eval = [sys.executable, str(MONOLITH), "--evaluation-gardee",
                "--enable-evaluation-gardee",
                "--input", str(HERE / "donnees_traits.csv"),
                "--score", "score_structure", "--baseline", "log_rms",
                "--label", "label", "--groupe", "sujet_id",
                "--bloc", "bloc", "--gain-min", "0.03",
                "--n-null", "999", "--seed", "20261230",
                "--output", str(HERE / "evaluation_gardee.json")]
    proc_eval = subprocess.run(cmd_eval, capture_output=True, text=True)
    if proc_eval.returncode != 0:
        raise SystemExit("evaluation gardee echouee rc=%s\n%s\n%s"
                         % (proc_eval.returncode, proc_eval.stdout,
                            proc_eval.stderr))
    evaluation = json.loads((HERE / "evaluation_gardee.json").read_text())

    def auc_bloc(records, col):
        return auc([r["label"] for r in records], [r[col] for r in records])

    per_subject_held = []
    for g in range(1000, 1040):
        recs = [r for r in held if r["sujet_id"] == g]
        per_subject_held.append({
            "sujet_id": g,
            "auc_score": auc_bloc(recs, "score_structure"),
            "auc_baseline": auc_bloc(recs, "log_rms"),
        })
    subject_aucs = [r["auc_score"] for r in per_subject_held]

    # Diagnostic log_rms_pre : brut et direction apprise en calibration.
    auc_pre_cal = auc_bloc(cal, "log_rms_pre")
    dir_pre = 1 if auc_pre_cal >= 0.5 else -1
    auc_pre_held_raw = auc_bloc(held, "log_rms_pre")
    auc_pre_held_dir = auc([r["label"] for r in held],
                           [dir_pre * r["log_rms_pre"] for r in held])

    hors = evaluation["hors_echantillon"]
    porte_a = bool(0.45 <= hors["auc_baseline"] <= 0.55)
    porte_b = bool(hors["gain_auc"] > 0.03)

    resultats = {
        "test": "TEST 3 terrain amplitude faible par construction",
        "nature": ("signaux 100% simules, generateur synthetique declare "
                   "au protocole gele, aucune mesure reelle"),
        "protocole_sha256": protocol_sha,
        "monolithe": {"version": "2.12.0", "sha256_avant": monolith_before,
                      "sha256_apres": sha256(MONOLITH),
                      "inchange": sha256(MONOLITH) == MONOLITH_SHA},
        "effectifs": {"sujets_calibration": 40, "sujets_reserves": 40,
                      "paires_par_sujet": PAIRS,
                      "essais_calibration": len(cal),
                      "essais_reserves": len(held),
                      "essais_total": len(rows)},
        "score_calibration_par_trait": stats,
        "auc_par_trait": {t: {"calibration_brute": auc_bloc(cal, t),
                              "reservee_brute": auc_bloc(held, t),
                              "direction_calibration":
                                  stats[t]["direction"]}
                          for t in TRAITS},
        "auc_score_calibration": auc_bloc(cal, "score_structure"),
        "diagnostic_log_rms_pre": {
            "auc_calibration_brute": auc_pre_cal,
            "direction_calibration": dir_pre,
            "auc_reservee_brute": auc_pre_held_raw,
            "auc_reservee_direction_calibration": auc_pre_held_dir,
            "role": "diagnostic hors porte, baseline declaree = log_rms",
        },
        "evaluation_gardee": evaluation,
        "portes": {
            "a_validite_construction": {
                "critere": "AUC baseline reservee dans [0,45 ; 0,55]",
                "auc_baseline_reservee": hors["auc_baseline"],
                "tenue": porte_a,
                "note": ("tenue exactement par construction : log_rms "
                         "identiquement 0 apres normalisation RMS "
                         "exacte ; controle de construction, pas une "
                         "decouverte"),
            },
            "b_gain": {
                "critere": "AUC score - AUC baseline reserve > 0,03",
                "auc_score_reservee": hors["auc_score"],
                "auc_baseline_reservee": hors["auc_baseline"],
                "gain": hors["gain_auc"],
                "tenue": porte_b,
            },
        },
        "auc_score_par_sujet_reserve": {
            "mediane": float(np.median(subject_aucs)),
            "min": float(np.min(subject_aucs)),
            "max": float(np.max(subject_aucs)),
            "par_sujet": per_subject_held,
        },
        "rotation_tentative1_protocole_gele": {
            "n_null": 39, "code_retour": proc_rot1.returncode,
            "statut": rotation1.get("statut"),
            "raison": rotation1.get("raison"),
            "amendement": "AMENDEMENT_ROTATION.md : --n-null 0, IID non "
                          "declare car lignes groupees par sujet et "
                          "appariees ; aucun p/q de permutation en "
                          "rotation",
        },
        "rotation_calibration_resume": resume_rotation(rotation),
        "rotation_code_retour": proc_rot.returncode,
        "limites": [
            "construction favorable declaree : lag 250 et bande "
            "3,5-4,5 Hz alignes sur la periode generee",
            "prouve seulement que le lecteur lit cette structure quand "
            "l'amplitude est neutralisee par construction",
            "aucune generalisation reelle, aucune integration",
            "reference 4, T_log, regime, prediction non demontres",
        ],
    }
    (HERE / "resultats.json").write_text(
        json.dumps(resultats, indent=2, sort_keys=True,
                   ensure_ascii=False) + "\n")
    print(json.dumps({
        "porte_a": porte_a, "porte_b": porte_b,
        "auc_score_reservee": hors["auc_score"],
        "auc_baseline_reservee": hors["auc_baseline"],
        "gain": hors["gain_auc"],
        "p_gain_par_groupe": evaluation["nul_transversal"].get(
            "p_gain_par_groupe"),
        "auc_log_rms_pre_reservee_brute": auc_pre_held_raw,
        "rotation_statut": rotation.get("statut"),
        "rotation_primaire": (rotation.get("selection_primaire") or {}
                              ).get("primaire"),
        "monolithe_inchange": resultats["monolithe"]["inchange"],
    }, indent=2))


if __name__ == "__main__":
    main()
