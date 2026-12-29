#!/usr/bin/env python3
"""Rotation transversale bio — rejouable, protocole gelé PROTOCOLE_GELE.md.

Construit snapshots_calibration.csv (calibration, event/far_pre, 6 traits,
aucun label/temps/sujet/score), exécute 6 vrais --rotation du monolithe
(un par trait en contrôle d'entrée, rotation interne toutes colonnes),
sélectionne l'axe primaire au plus grand maxsep familles calibration
(rotations_familles.par_controle[trait].maxsep de son propre run),
direction/seuil Youden calibration seulement, évalue sur réservés
sujet-disjoints. Porte : AUC primaire réservée > 0.886 et > 0.864.
Amendement 1 gelé avant run réussi : --n-null 0 (fenêtres corrélées
intra-sujet, échangeabilité IID fausse ; p non calculé, nommé).
Aucune conclusion clinique/diagnostic/prédiction de crise.
"""
import csv, json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC = ROOT / "checkpoints/bio_longitudinal_transversal/fenetres_longitudinal.csv"
MONOLITH = ROOT / "monolith/TLog_Universel_Propre.py"
TRAITS = ["log_rms", "log_line_length", "spectral_entropy", "band_ratio",
          "hjorth_mobility", "zero_cross_rate"]
FAMILIES = [["log_rms", "log_line_length"],
            ["spectral_entropy", "band_ratio"],
            ["hjorth_mobility", "zero_cross_rate"]]
FAM_NAMES = ["amplitude", "spectral", "forme"]
PORTE_LONGITUDINAL = 0.886
PORTE_RMS = 0.864


def auc(scores, labels):
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg:
        return None
    wins = sum(1.0 if p > n else 0.5 if p == n else 0.0
               for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def sens_spec(scores, labels, seuil):
    tp = sum(1 for s, y in zip(scores, labels) if y == 1 and s >= seuil)
    fn = sum(1 for s, y in zip(scores, labels) if y == 1 and s < seuil)
    tn = sum(1 for s, y in zip(scores, labels) if y == 0 and s < seuil)
    fp = sum(1 for s, y in zip(scores, labels) if y == 0 and s >= seuil)
    return (tp / (tp + fn) if tp + fn else None,
            tn / (tn + fp) if tn + fp else None)


def youden(scores, labels):
    uniq = sorted(set(scores))
    cands = [(a + b) / 2 for a, b in zip(uniq, uniq[1:])]
    best = None
    for t in cands:  # croissant : égalité -> plus petit seuil (gelé)
        se, sp = sens_spec(scores, labels, t)
        j = se + sp - 1
        if best is None or j > best[0]:
            best = (j, t, se, sp)
    return best  # (J, seuil, sens_cal, spec_cal)


def main():
    skip = "--skip-rotation" in sys.argv
    rows = list(csv.DictReader(open(SRC)))
    cal = [r for r in rows if r["split"] == "calibration"
           and r["phase"] in ("event", "far_pre")]
    res = [r for r in rows if r["split"] == "reserve"
           and r["phase"] in ("event", "far_pre")]
    assert len(cal) == 222 and len(res) == 440, (len(cal), len(res))

    snap = HERE / "snapshots_calibration.csv"
    with open(snap, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(TRAITS)
        for r in cal:
            w.writerow([r[t] for t in TRAITS])

    runs = {}
    for trait in TRAITS:
        out = HERE / f"rotation_{trait}.json"
        if not (skip and out.exists()):
            cmd = [sys.executable, str(MONOLITH), "--rotation",
                   "--input", str(snap), "--control", trait,
                   "--seed", "20261227", "--n-null", "0", "--n-boot", "100",
                   "--families-json", json.dumps(FAMILIES),
                   "--output", str(out)]
            print("RUN", " ".join(cmd), flush=True)
            subprocess.run(cmd, check=True)
        runs[trait] = json.loads(out.read_text())

    # CSV rotation par contrôle : toutes loupes, tous contrôles, tous seuils.
    rot_rows = []
    for trait in TRAITS:
        run = runs[trait]
        for loupe, key in (("brutes", "rotations_brutes"),
                           ("familles", "rotations_familles")):
            bloc = run.get(key) or {}
            fams = bloc.get("familles")
            for ctrl, r in (bloc.get("par_controle") or {}).items():
                ab = r.get("anti_bord") or {}
                rot_rows.append({
                    "run_controle_entree": trait, "loupe": loupe,
                    "controle": ctrl,
                    "cibles_familles": json.dumps(fams) if loupe == "familles"
                    else json.dumps([t for t in TRAITS if t != ctrl]),
                    "controle_jamais_analyse": r.get("controle_jamais_analyse"),
                    "verdict_axe": r.get("verdict_axe"),
                    "maxsep": r.get("maxsep"),
                    "p_permutation": r.get("p_permutation"),
                    "q_bh_fdr": r.get("q_bh_fdr"),
                    "seuil_controle": r.get("seuil_controle"),
                    "seuil_pct_zone": r.get("seuil_pct"),
                    "split_idx": r.get("split_idx"),
                    "plateau": r.get("plateau"), "width90": r.get("width90"),
                    "anti_bord_statut": ab.get("statut"),
                    "anti_bord_evaluable": ab.get("evaluable"),
                    "etiquette": r.get("etiquette"),
                    "top_fluxes": json.dumps(r.get("top_fluxes")),
                })
    with open(HERE / "rotation_par_controle.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rot_rows[0]))
        w.writeheader(); w.writerows(rot_rows)

    # Cascades mono : tous les seuils de chaîne, par run/flux/zone.
    casc_rows = []
    for trait in TRAITS:
        par_flux = (runs[trait].get("cascades_mono") or {}).get("par_flux") or {}
        for flux, bloc in par_flux.items():
            casc = bloc.get("cascade_individuelle_5_seuils") or {}
            for zone in casc.get("zones", []):
                s = zone.get("seuil") or {}
                casc_rows.append({
                    "run_controle_entree": trait, "flux": flux,
                    "zone": zone.get("zone"),
                    "seuil_pct": s.get("threshold_pct"),
                    "seuil_controle": s.get("threshold_control"),
                    "score_maxsep_cohen": s.get("score_maxsep_cohen"),
                    "zone_json": json.dumps(zone),
                })
    with open(HERE / "cascades_mono.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(casc_rows[0]))
        w.writeheader(); w.writerows(casc_rows)

    # Sélection primaire gelée : plus grand maxsep familles calibration.
    maxsep_fam = {}
    for trait in TRAITS:
        bloc = runs[trait].get("rotations_familles") or {}
        maxsep_fam[trait] = (bloc.get("par_controle") or {}).get(
            trait, {}).get("maxsep")
    primaire = max(TRAITS, key=lambda t: (maxsep_fam[t] is not None,
                                          maxsep_fam[t] or float("-inf"),
                                          -TRAITS.index(t)))

    cal_y = [int(r["label_event"]) for r in cal]
    res_y = [int(r["label_event"]) for r in res]
    eval_rows, axes = [], {}
    for trait in TRAITS:
        cal_x = [float(r[trait]) for r in cal]
        a_cal = auc(cal_x, cal_y)
        direction = 1 if a_cal >= 0.5 else -1
        cal_s = [direction * x for x in cal_x]
        j, seuil, se_cal, sp_cal = youden(cal_s, cal_y)
        res_s = [direction * float(r[trait]) for r in res]
        a_res = auc(res_s, res_y)
        se, sp = sens_spec(res_s, res_y, seuil)
        axes[trait] = {
            "role": "primaire" if trait == primaire else "secondaire",
            "maxsep_familles_calibration": maxsep_fam[trait],
            "auc_calibration_brut": a_cal, "direction": direction,
            "seuil_score": seuil, "seuil_trait": direction * seuil,
            "youden_calibration": j, "sens_calibration": se_cal,
            "spec_calibration": sp_cal,
            "auc_reserve": a_res, "sens_reserve": se, "spec_reserve": sp,
        }
        eval_rows.append({
            "axe": trait, "role": axes[trait]["role"], "portee": "global",
            "sujet": "", "n_event": sum(res_y),
            "n_far_pre": len(res_y) - sum(res_y), "auc": a_res,
            "sensibilite": se, "specificite": sp, "direction": direction,
            "seuil_trait": direction * seuil,
            "maxsep_familles_calibration": maxsep_fam[trait],
            "auc_calibration_brut": a_cal})
        for sujet in sorted({r["subject"] for r in res}):
            idx = [i for i, r in enumerate(res) if r["subject"] == sujet]
            sy = [res_y[i] for i in idx]
            ss = [res_s[i] for i in idx]
            sse, ssp = sens_spec(ss, sy, seuil)
            eval_rows.append({
                "axe": trait, "role": axes[trait]["role"],
                "portee": "sujet", "sujet": sujet, "n_event": sum(sy),
                "n_far_pre": len(sy) - sum(sy), "auc": auc(ss, sy),
                "sensibilite": sse, "specificite": ssp,
                "direction": direction, "seuil_trait": direction * seuil,
                "maxsep_familles_calibration": maxsep_fam[trait],
                "auc_calibration_brut": a_cal})
    with open(HERE / "evaluation_reserves.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(eval_rows[0]))
        w.writeheader(); w.writerows(eval_rows)

    a_prim = axes[primaire]["auc_reserve"]
    tenue = bool(a_prim is not None and a_prim > PORTE_LONGITUDINAL
                 and a_prim > PORTE_RMS)
    resultats = {
        "protocole": "PROTOCOLE_GELE.md gelé avant tout run",
        "provenance": ("CHB-MIT Scalp EEG Database v1.0.0, Guttag 2010, "
                       "PhysioNet DOI 10.13026/C2K01R, licence ODC-By-1.0 ; "
                       "fenetres_longitudinal.csv antérieur, EEG instrumental"),
        "calibration": {"sujets": sorted({r["subject"] for r in cal}),
                        "n": len(cal), "n_event": sum(cal_y)},
        "reserves": {"sujets": sorted({r["subject"] for r in res}),
                     "n": len(res), "n_event": sum(res_y)},
        "traits": TRAITS, "familles_declarees": dict(zip(FAM_NAMES, FAMILIES)),
        "regle_selection": ("axe primaire = plus grand "
                            "rotations_familles.par_controle[trait].maxsep "
                            "calibration, 6 runs --rotation symétriques"),
        "axe_primaire": primaire, "axes": axes,
        "porte": {"auc_longitudinal_anterieur": PORTE_LONGITUDINAL,
                  "auc_rms_anterieur": PORTE_RMS,
                  "auc_primaire_reserve": a_prim,
                  "surpasser_temps_tenue": tenue},
        "verdict": ("PORTE TENUE" if tenue else "PORTE NON TENUE"),
        "limites": ["même centre, pas cohorte institution externe",
                    "aucune conclusion clinique/diagnostic/prédiction crise",
                    "discrimination descriptive event vs far_pre seulement"],
    }
    (HERE / "resultats.json").write_text(
        json.dumps(resultats, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(resultats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
