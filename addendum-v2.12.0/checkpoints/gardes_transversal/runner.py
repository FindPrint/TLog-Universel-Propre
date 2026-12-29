#!/usr/bin/env python3
"""Test réservé gardes transversales — protocole gelé
PROTOCOLE_GELE.md. Synthétique groupé neuf, aucun recyclage
Boston/Sienne. Écrit resultats.json + checkpoints CSV."""
import csv
import hashlib
import importlib.util
import json
import pathlib
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
import numpy as np


def charger(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cand = charger("cand212", HERE / "candidat_2.12.0.py")
base = charger("base211", HERE / "baseline_2.11.0.py")
records = []
t0 = time.time()

# --- Banc A rotation bord, 20 répétitions ---
header_a = ["bord", "central", "f_bord", "f_central", "bruit"]
for rep in range(20):
    rng = np.random.default_rng(2026123000 + rep)
    n = 400
    bord, central = rng.random(n), rng.random(n)
    mat = np.column_stack([
        bord, central,
        np.where(bord > 0.96, 3.0, 0.0) + rng.normal(0, .3, n),
        np.where(central > 0.5, 1.2, 0.0) + rng.normal(0, .5, n),
        rng.normal(0, 1, n)])
    out = cand.rotation(header_a, mat, "central", seed=rep,
                        n_null=0, n_boot=10,
                        politique_primaire="abstention")
    sel_a = out["selection_primaire"]
    sel_s = cand.selection_primaire_rotation(
        out["rotations_familles"]["par_controle"], "suivant")
    classement = sel_a["classement_maxsep"]
    elig = {r["controle"]: r["eligible_primaire"]
            for r in classement}
    premier_suivant = next(
        (r["controle"] for r in classement
         if r["eligible_primaire"]), None)
    records.append({
        "banc": "A_rotation", "rep": rep,
        "premier": classement[0]["controle"],
        "premier_bord": not classement[0]["eligible_primaire"],
        "primaire_abstention": sel_a["primaire"],
        "statut_abstention": sel_a["statut"],
        "primaire_suivant": sel_s["primaire"],
        "primaire_jamais_bord": all(
            p is None or elig[p]
            for p in (sel_a["primaire"], sel_s["primaire"])),
        "suivant_correct": sel_s["primaire"] == premier_suivant,
        "classement": classement})
    print("A", rep, classement[0]["controle"],
          sel_a["statut"], sel_s["primaire"], flush=True)

# --- Banc B évaluation gardée ---
header_b = ["score", "base", "y", "groupe", "bloc"]


def generer(rng, a_score, a_base):
    rows = []
    for bloc_v in (0, 1):
        for gv in range(10):
            effet = rng.normal(0, 0.5)
            for _ in range(20):
                yv = int(rng.random() < 0.35)
                rows.append([
                    a_score * yv + effet + rng.normal(0, 1),
                    a_base * yv + rng.normal(0, 1),
                    float(yv), float(bloc_v * 100 + gv),
                    float(bloc_v)])
    return np.asarray(rows, dtype=float)


scenarios = [("signal", 40, 1.2, 0.3, 2026123100),
             ("amplitude", 40, 0.0, 1.2, 2026123200),
             ("score_fort_base_plus_forte", 20, 1.0, 1.4,
              2026123300),
             ("nul", 60, 0.0, 0.0, 2026123400)]
for nom, reps, a_s, a_b, graine0 in scenarios:
    for rep in range(reps):
        rng = np.random.default_rng(graine0 + rep)
        mat = generer(rng, a_s, a_b)
        kw = dict(score="score", baseline="base", label="y",
                  groupe="groupe", bloc="bloc", gain_min=0.03,
                  n_null=199, seed=graine0 + rep, explicite=True)
        out = cand.evaluation_gardee(header_b, mat, **kw)
        rec = {"banc": "B_" + nom, "rep": rep,
               "statut": out["statut"],
               "auc_score": out["hors_echantillon"]["auc_score"],
               "auc_baseline":
                   out["hors_echantillon"]["auc_baseline"],
               "gain": out["hors_echantillon"]["gain_auc"],
               "p": out["nul_transversal"]["p_gain_par_groupe"],
               "nul_statut": out["nul_transversal"]["statut"]}
        if nom == "signal":
            rec["refus_sans_baseline"] = cand.evaluation_gardee(
                header_b, mat, **{**kw, "baseline": None}
            )["statut"]
            rec["refus_sans_optin"] = cand.evaluation_gardee(
                header_b, mat, **{**kw, "explicite": False}
            )["statut"]
            rec["abstention_sans_groupe"] = \
                cand.evaluation_gardee(
                    header_b, mat, **{**kw, "groupe": None}
                )["nul_transversal"]["statut"]
            mat_f = mat.copy()
            mat_f[mat_f[:, 4] == 1, 3] = 0.0
            rec["refus_fuite"] = cand.evaluation_gardee(
                header_b, mat_f, **kw)["statut"]
        records.append(rec)
    print("B", nom, "fait", round(time.time() - t0, 1), flush=True)

# --- Équivalence rotation 2.11.0 vs 2.12.0 ---
rng = np.random.default_rng(2026123500)
n = 300
x = np.linspace(0, 1, n)
mat_eq = np.column_stack([
    x, np.where(x < .4, rng.normal(0, .3, n),
                rng.normal(2, .3, n)),
    np.where(x < .65, rng.normal(0, .3, n),
             rng.normal(2, .3, n)), rng.normal(0, 1, n)])
header_eq = ["x", "tot", "tard", "bruit"]
csv_eq = HERE / "equivalence_rotation.csv"
with open(csv_eq, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(header_eq)
    w.writerows(mat_eq.tolist())
out_old = base.rotation(header_eq, mat_eq, "x", seed=3,
                        n_null=0, n_boot=10)
out_new = cand.rotation(header_eq, mat_eq, "x", seed=3,
                        n_null=0, n_boot=10)
IGNORER = {"version", "selection_primaire",
           "canonical_sha256", "expected", "temps_s"}  # sceau + temps, pas mesure


def comparer(a, b, chemin=""):
    ecarts = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in IGNORER:
                continue
            if k not in a or k not in b:
                ecarts.append(chemin + "/" + k)
            else:
                ecarts += comparer(a[k], b[k], chemin + "/" + k)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            ecarts.append(chemin + "/longueur")
        for i, (u, v) in enumerate(zip(a, b)):
            ecarts += comparer(u, v, "%s/%d" % (chemin, i))
    elif a != b:
        ecarts.append(chemin)
    return ecarts


ecarts_eq = comparer(out_old, out_new)
print("equivalence ecarts", ecarts_eq[:20], len(ecarts_eq))

# --- Portes gelées ---
def banc(nom):
    return [r for r in records if r["banc"] == nom]


A = banc("A_rotation")
premier_bord = [r for r in A if r["premier_bord"]]
portes = {
    "A_primaire_jamais_bord_20sur20":
        all(r["primaire_jamais_bord"] for r in A),
    "A_abstention_si_premier_bord_100pct": all(
        r["primaire_abstention"] is None for r in premier_bord),
    "A_suivant_correct_20sur20":
        all(r["suivant_correct"] for r in A),
    "A_banc_non_faible_premier_bord_au_moins_10sur20":
        len(premier_bord) >= 10,
}
sig, amp = banc("B_signal"), banc("B_amplitude")
fort, nul = banc("B_score_fort_base_plus_forte"), banc("B_nul")
portes.update({
    "B_signal_gain_tenu_au_moins_80pct":
        np.mean([r["statut"] == "GAIN_HORS_ECHANTILLON_TENU"
                 for r in sig]) >= 0.80,
    "B_signal_p_au_moins_80pct":
        np.mean([r["p"] is not None and r["p"] <= 0.05
                 for r in sig]) >= 0.80,
    "B_amplitude_pas_de_gain_au_moins_95pct":
        np.mean([r["statut"] == "PAS_DE_GAIN_HORS_ECHANTILLON"
                 for r in amp]) >= 0.95,
    "B_score_fort_pas_de_gain_au_moins_80pct":
        np.mean([r["statut"] == "PAS_DE_GAIN_HORS_ECHANTILLON"
                 for r in fort]) >= 0.80,
    "B_nul_fausses_p_au_plus_15pct":
        np.mean([r["p"] is not None and r["p"] <= 0.05
                 for r in nul]) <= 0.15,
    "B_refus_baseline_100pct": all(
        r["refus_sans_baseline"] == "REFUSE_BASELINE_ABSENTE"
        for r in sig),
    "B_refus_optin_100pct": all(
        r["refus_sans_optin"] == "REFUSE_SANS_OPTIN"
        for r in sig),
    "B_abstention_sans_groupe_100pct": all(
        r["abstention_sans_groupe"] == "ABSTENTION_SANS_GROUPE"
        for r in sig),
    "B_refus_fuite_100pct": all(
        r["refus_fuite"] == "REFUSE_FUITE_GROUPE" for r in sig),
    "equivalence_hors_champs_nouveaux_ecart_0":
        len(ecarts_eq) == 0,
})
resume = {
    "A_premier_bord": "%d/20" % len(premier_bord),
    "B_signal_gain_tenu": float(np.mean(
        [r["statut"] == "GAIN_HORS_ECHANTILLON_TENU"
         for r in sig])),
    "B_signal_p_significatif": float(np.mean(
        [r["p"] <= 0.05 for r in sig])),
    "B_signal_gain_median": float(np.median(
        [r["gain"] for r in sig])),
    "B_amplitude_pas_de_gain": float(np.mean(
        [r["statut"] == "PAS_DE_GAIN_HORS_ECHANTILLON"
         for r in amp])),
    "B_amplitude_gain_median": float(np.median(
        [r["gain"] for r in amp])),
    "B_fort_pas_de_gain": float(np.mean(
        [r["statut"] == "PAS_DE_GAIN_HORS_ECHANTILLON"
         for r in fort])),
    "B_fort_auc_score_median": float(np.median(
        [r["auc_score"] for r in fort])),
    "B_fort_gain_median": float(np.median(
        [r["gain"] for r in fort])),
    "B_nul_fausses_p": float(np.mean(
        [r["p"] <= 0.05 for r in nul])),
    "equivalence_ecarts": ecarts_eq,
    "duree_s": round(time.time() - t0, 1),
}
portes = {k: bool(v) for k, v in portes.items()}
out = {"protocole_sha256": hashlib.sha256(
           (HERE / "PROTOCOLE_GELE.md").read_bytes()).hexdigest(),
       "candidat_sha256": hashlib.sha256(
           (HERE / "candidat_2.12.0.py").read_bytes()).hexdigest(),
       "portes": portes,
       "toutes_portes_tenues": bool(all(portes.values())),
       "resume": resume, "records": records}
(HERE / "resultats.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps({"portes": portes, "resume": resume},
                 ensure_ascii=False, indent=2))
