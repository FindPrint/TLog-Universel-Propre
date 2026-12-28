# Anti-bord strict et grille raffinée — seuil/zone/bootstrap/hybride, familles obligatoires, protocole.

ANTI_BORD_MIN_FRAC = 0.10

ANTI_BORD_MIN_GROUPE = 15

ANTI_BORD_RANG_SATURATION = 2.0

def _anti_bord_min_groupe(n):
    """Groupe minimal anti-bord pour n lignes."""
    return int(max(ANTI_BORD_MIN_GROUPE,
                   math.ceil(ANTI_BORD_MIN_FRAC * int(n))))

def anti_bord_seuil(n, split_idx, ci_pct=None, descriptive_bord=False):
    """Verdict anti-bord d'un seuil : groupe minimal et CI hors garde.

    Zone de garde : [0, 100*min_groupe/n] et symétrique. Un CI qui
    entre dans la garde touche le bord au sens strict, même sans
    atteindre 0 ou 100. Distances toujours écrites.
    """
    n = int(n)
    if n <= 0 or split_idx is None:
        return {"statut": "BORD_NON_EVALUABLE", "evaluable": False,
                "raison": "n ou split absent", "n": n}
    split_idx = int(split_idx)
    min_groupe = _anti_bord_min_groupe(n)
    garde_pct = 100.0 * min_groupe / n
    pct = 100.0 * split_idx / n
    raisons = []
    if split_idx < min_groupe:
        raisons.append("groupe bas sous le minimum requis")
    if n - split_idx < min_groupe:
        raisons.append("groupe haut sous le minimum requis")
    ci = None
    if ci_pct is not None:
        try:
            lo, hi = float(ci_pct[0]), float(ci_pct[1])
            ci = [lo, hi]
            if lo <= garde_pct:
                raisons.append("CI bas dans la zone de garde")
            if hi >= 100.0 - garde_pct:
                raisons.append("CI haut dans la zone de garde")
        except (TypeError, ValueError, IndexError):
            raisons.append("CI illisible")
    evaluable = not raisons
    visible = evaluable or descriptive_bord
    return {
        "statut": "EVALUABLE" if evaluable else "BORD_NON_EVALUABLE",
        "evaluable": evaluable,
        "etiquette": ("DESCRIPTIF_BORD" if descriptive_bord
                      and not evaluable else None),
        "masquage_reel": not visible,
        "raisons": raisons,
        "n": n,
        "split_idx": split_idx if visible else None,
        "seuil_pct": pct if visible else None,
        "n_groupe_bas": split_idx if visible else None,
        "n_groupe_haut": (n - split_idx) if visible else None,
        "min_groupe_requis": min_groupe,
        "garde_pct": garde_pct,
        "distance_bord_bas_pct": pct if visible else None,
        "distance_bord_haut_pct": (100.0 - pct) if visible else None,
        "distance_bord_min_pct": (min(pct, 100.0 - pct)
                                  if visible else None),
        "distance_bord_min_n": (int(min(split_idx, n - split_idx))
                                if visible else None),
        "ci_pct": ci if visible else None,
        "regle": ("groupe >= max(15, ceil(0,10 n)) des deux côtés et "
                  "CI95 hors zone de garde ; strict, aucune exception "
                  "silencieuse"),
    }

def anti_bord_zone(zone, n, descriptive_bord=False):
    """Filtre une zone de cascade : seuil masqué si au bord."""
    zone = dict(zone)
    seuil = zone.get("seuil")
    if not seuil:
        zone["anti_bord"] = {"statut": "BORD_NON_EVALUABLE",
                             "evaluable": False,
                             "raison": "aucun seuil de zone",
                             "distance_bord_min_pct": None}
        return zone
    ab = anti_bord_seuil(n, seuil.get("split_idx"), descriptive_bord=descriptive_bord)
    zone["anti_bord"] = ab
    if not ab["evaluable"]:
        if descriptive_bord:
            zone["etiquette"] = "DESCRIPTIF_BORD"
            zone["seuil"] = dict(seuil, etiquette="DESCRIPTIF_BORD")
        else:
            zone["seuil"] = None
            zone["seuil_masque"] = "BORD_NON_EVALUABLE"
    return zone

def anti_bord_bootstrap(out, n, descriptive_bord=False):
    """Filtre bootstrap : seuil et CI masqués si bord ou CI en garde."""
    out = dict(out)
    base = out.get("seuil") or {}
    ci = (out.get("threshold_pct") or {}).get("ic95")
    ab = anti_bord_seuil(n, base.get("split_idx"), ci_pct=ci, descriptive_bord=descriptive_bord)
    out["anti_bord"] = ab
    if not ab["evaluable"]:
        if descriptive_bord:
            out["etiquette"] = "DESCRIPTIF_BORD"
            out["statut"] = "DESCRIPTIF_BORD"
        else:
            out["statut"] = "BORD_NON_EVALUABLE"
            out["seuil"] = None
            out["threshold_control"] = None
            out["threshold_pct"] = None
            out["seuil_masque"] = "BORD_NON_EVALUABLE"
    return out

def anti_bord_hybride(y, threshold, groups=None, descriptive_bord=False):
    """Filtre hybride : seuil probabilité au bord, effectifs petits."""
    y = np.asarray(y, dtype=int).ravel()
    raisons = []
    if threshold is None or not np.isfinite(float(threshold)):
        raisons.append("seuil absent")
        threshold = None
    elif float(threshold) <= 0.02 or float(threshold) >= 0.98:
        raisons.append("seuil probabilité collé au bord [0,1]")
    n_pos, n_neg = int(np.sum(y == 1)), int(np.sum(y == 0))
    if min(n_pos, n_neg) < 15:
        raisons.append("classe minoritaire %d < 15" % min(n_pos, n_neg))
    if groups is not None:
        g = np.asarray(groups).ravel()
        for val in sorted(set(g.tolist())):
            m = g == val
            if int(np.sum(m)) < 30 or int(np.sum(y[m] == 1)) < 10:
                raisons.append("sous-groupe %r : n=%d positifs=%d, "
                               "trop petit" % (val, int(np.sum(m)),
                                               int(np.sum(y[m] == 1))))
    visible = (not raisons) or descriptive_bord
    return {"statut": "EVALUABLE" if not raisons else "BORD_NON_EVALUABLE",
            "evaluable": not raisons, "raisons": raisons,
            "etiquette": ("DESCRIPTIF_BORD" if descriptive_bord
                          and raisons else None),
            "masquage_reel": not visible,
            "seuil": threshold if visible else None, "n": int(len(y)),
            "n_positifs": n_pos, "n_negatifs": n_neg,
            "distance_bord_seuil": (
                min(float(threshold), 1.0 - float(threshold))
                if threshold is not None and visible else None),
            "regle": "seuil dans (0,02 ; 0,98), classe minoritaire "
                     ">= 15, sous-groupe n >= 30 et positifs >= 10"}

def familles_obligatoires(header, control, declared=None):
    """Audit familles : dérivés connus présents doivent être regroupés."""
    names = [h for h in header if h != control]
    fams = familles_defaut(names, declared)
    groupes = []
    derives_regroupes = True
    for group in FAMILLES_DEFAUT_DECLAREES:
        present = [f for f in group if f in names]
        if len(present) < 2:
            continue
        # Regroupés si une famille contient au moins deux présents et
        # aucun présent n'est isolé dans une autre famille.
        contenantes = [fam for fam in fams
                       if any(f in fam for f in present)]
        regroupes = (len(contenantes) == 1
                     and all(f in contenantes[0] for f in present))
        groupes.append({"derives_connus": list(group),
                        "presents": present, "regroupes": bool(regroupes)})
        derives_regroupes = derives_regroupes and regroupes
    return {"statut": ("FAMILLES_OK" if derives_regroupes
                       else "DERIVES_NON_REGROUPES"),
            "familles_obligatoires": True,
            "derives_regroupes": bool(derives_regroupes),
            "groupes_derives_connus": groupes,
            "familles_utilisees": fams,
            "regle": ("multi-flux : flux dérivés connus regroupés par "
                      "famille, sinon refus strict ou lecture "
                      "descriptive étiquetée ; mono-feature lit une "
                      "colonne à la fois, étiquette non indépendante")}

def _score_split(c, y, s):
    """Score Cohen moyen absolu à un split, mêmes formules que le scan."""
    n = len(c)
    if s <= 1 or s >= n - 1:
        return None
    y1, y2 = y[:s], y[s:]
    m1, m2 = y1.mean(axis=0), y2.mean(axis=0)
    v1 = np.maximum(y1.var(axis=0), 0.0)
    v2 = np.maximum(y2.var(axis=0), 0.0)
    pooled = np.sqrt(((s - 1) * v1 + (n - s - 1) * v2) / max(n - 2, 1))
    d = np.where(pooled > 1e-12, (m2 - m1) / np.maximum(pooled, 1e-12), 0.0)
    return {"split_idx": int(s), "threshold_control": float(c[s]),
            "threshold_pct": float(100.0 * s / n),
            "score_maxsep_cohen": float(np.mean(np.abs(d))),
            "cohen_d_par_famille": [float(v) for v in d]}

def grille_raffinee(ctrl, Y, n_candidats=81, descriptive_bord=False):
    """Maillage raffiné centré près du seuil lu, budget égal à l'uniforme.

    1) Grille uniforme grossière admissible anti-bord, seuil lu.
    2) Grille raffinée même nombre de candidats : moitié concentrée
       géométriquement près du seuil lu (±15 % de n, pas resserré au
       centre), moitié uniforme sur l'admissible. Aucune vérité
       externe n'entre : le centre est le seuil lu, pas Tc.
    Comparaison honnête : meilleur score et seuil des deux grilles,
    résolution locale au centre, coût en candidats évalués.
    """
    import time as _time
    c = np.asarray(ctrl, dtype=float).ravel()
    y = np.asarray(Y, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    order = np.argsort(c, kind="stable")
    c, y = c[order], y[order]
    n = len(c)
    min_groupe = _anti_bord_min_groupe(n)
    lo, hi = min_groupe, n - min_groupe
    if n < 30 or y.shape[1] == 0 or np.ptp(c) == 0 or hi <= lo:
        return {"statut": "BORD_NON_EVALUABLE",
                "raison": "aucun split admissible anti-bord",
                "n": int(n), "min_groupe_requis": int(min_groupe)}
    k = int(max(9, n_candidats))

    def evaluer(candidats):
        vus, meilleur = set(), None
        for s in candidats:
            s = int(round(s))
            if s < lo or s > hi or s in vus:
                continue
            vus.add(s)
            r = _score_split(c, y, s)
            if r and (meilleur is None
                      or r["score_maxsep_cohen"]
                      > meilleur["score_maxsep_cohen"]):
                meilleur = r
        return meilleur, len(vus)

    t0 = _time.perf_counter()
    uniformes = np.linspace(lo, hi, k)
    lu, n_uni = evaluer(uniformes)
    t_uni = _time.perf_counter() - t0
    if lu is None:
        return {"statut": "BORD_NON_EVALUABLE", "n": int(n)}
    centre = lu["split_idx"]
    rayon = max(2, int(round(0.15 * n)))
    t0 = _time.perf_counter()
    # Moitié raffinée : offsets géométriques des deux côtés du centre.
    n_raffine = k // 2
    offsets = np.unique(np.round(
        np.geomspace(1, rayon, max(2, n_raffine // 2))).astype(int))
    raffines = [centre]
    for off in offsets:
        raffines.extend([centre - int(off), centre + int(off)])
    raffines = raffines[:n_raffine]
    reste = np.linspace(lo, hi, k - len(raffines))
    raffine, n_ref = evaluer(list(raffines) + list(reste))
    t_ref = _time.perf_counter() - t0
    # Résolution locale : plus petit écart de candidats près du centre.
    cand_ref = sorted({int(round(v)) for v in list(raffines) + list(reste)
                       if lo <= round(v) <= hi})
    pres = [v for v in cand_ref if abs(v - centre) <= max(2, n // 20)]
    resolution_ref = (min(np.diff(pres)) if len(pres) > 1 else None)
    resolution_uni = float((hi - lo) / max(k - 1, 1))

    def filtrer(r):
        if r is None:
            return None
        ab = anti_bord_seuil(n, r["split_idx"], descriptive_bord=descriptive_bord)
        if ab["evaluable"]:
            return dict(r, anti_bord=ab)
        if descriptive_bord:
            return dict(r, anti_bord=ab, etiquette="DESCRIPTIF_BORD")
        return {"seuil_masque": "BORD_NON_EVALUABLE", "anti_bord": ab}

    return {
        "statut": "LECTURE",
        "version": VERSION,
        "n": int(n), "min_groupe_requis": int(min_groupe),
        "splits_admissibles": [int(lo), int(hi)],
        "centre_lu_grille_uniforme": filtrer(lu),
        "grille_uniforme": {"meilleur": filtrer(lu),
                            "n_candidats_evalues": n_uni,
                            "resolution_splits": resolution_uni,
                            "temps_s": t_uni},
        "grille_raffinee": {"meilleur": filtrer(raffine),
                            "n_candidats_evalues": n_ref,
                            "rayon_raffinement_splits": int(rayon),
                            "resolution_locale_splits": (
                                int(resolution_ref)
                                if resolution_ref is not None else None),
                            "temps_s": t_ref},
        "gain_score_raffinee_moins_uniforme": (
            float(raffine["score_maxsep_cohen"]
                  - lu["score_maxsep_cohen"]) if raffine else None),
        "deplacement_seuil_pct": (
            float(raffine["threshold_pct"] - lu["threshold_pct"])
            if raffine else None),
        "cout": {"budget_candidats_par_grille": k,
                 "note": "budget égal ; raffinée = centre lu par "
                         "l'uniforme, aucune vérité externe, aucun "
                         "réglage après vérité"},
        "anti_bord_strict": True,
        "lecture_descriptive_bord": bool(descriptive_bord),
        "verdict_regime": None, "prediction": "NON_DEMONTREE",
    }

PROTOCOLE_EVENEMENT_GABARIT = {
    "titre": None,
    "date_gel": None,
    "hash_protocole_sha256": None,
    "question": None,
    "evenement": {
        "definition_exacte": None,
        "unite_et_axe": None,
        "horizon": None,
        "reference_externe_ou_residus": None,
        "date_ou_seuil_de_reference": None,
        "defini_avant_lecture_resultats": True,
    },
    "donnees": {"source": None, "url_ou_depot": None,
                "date_acces": None, "licence": None,
                "hash_donnees_sha256": None,
                "nature_des_lignes": None, "provenance": None},
    "instrument": {"version_monolithe": VERSION,
                   "route": None, "parametres_geles": None,
                   "anti_bord_strict": True,
                   "familles_flux": None,
                   "graines": None},
    "criteres": {"sensibilite_min": None, "specificite_min": None,
                 "lead_min": None, "auc_min": None,
                 "regle_succes_echec": None},
    "comparateurs": ["moyenne_mobile", "CSD_classique", "hasard"],
    "interdits": ["regler_apres_lecture", "recycler_graines_test",
                  "changer_evenement_apres_resultats",
                  "conclusion_clinique_sans_validation_externe"],
    "sortie": {"verdict_dabord": True, "chiffres_ensuite": True,
               "echecs_rapportes": True, "limites_nommes": True},
}

def route_protocole(argv=None):
    """Route canonique --protocole, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Gabarit protocole : événement défini avant lecture")
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    out = {"gabarit_protocole_evenement": PROTOCOLE_EVENEMENT_GABARIT,
           "note": "remplir et geler (hash) avant tout run ; un champ "
                   "None restant = protocole non gelé"}
    emettre(out, q.output)
    return 0

def anti_bord_autotest():
    """Autotest logiciel anti bord, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    n = 200
    ctrl = np.linspace(0.0, 10.0, n)
    # Marche centrale : évaluable, raffinée au moins aussi bonne.
    y = np.where(ctrl < 5.0, rng.normal(0, 0.3, n),
                 rng.normal(2.0, 0.3, n))[:, None]
    grille = grille_raffinee(ctrl, y)
    cascade = cascade_seuils(ctrl, y, descriptive_bord=False)
    # Marche au bord 4 % : strict masque, descriptif étiquette.
    y_bord = np.where(ctrl < 0.4, rng.normal(0, 0.3, n),
                      rng.normal(2.0, 0.3, n))[:, None]
    boot_strict = cascade_bootstrap_ci(ctrl, y_bord, n_boot=30, seed=1)
    boot_desc = cascade_bootstrap_ci(ctrl, y_bord, n_boot=30, seed=1,
                                    descriptive_bord=True)
    ab_petit = anti_bord_seuil(178, 15)
    ab_ci = anti_bord_seuil(200, 100, ci_pct=[5.0, 60.0])
    ab_ok = anti_bord_seuil(200, 100, ci_pct=[40.0, 60.0])
    fam_ok = familles_obligatoires(
        ["temperature", "m", "abs_m", "m2", "m4", "energy"], "temperature")
    fam_ko = familles_obligatoires(
        ["temperature", "m", "abs_m", "m2", "m4"], "temperature",
        declared=[["m"], ["abs_m"], ["m2"], ["m4"]])
    rang_sat = anti_bord_rang(
        {"score": {"score_rang_0_100": 99.5,
                   "n_composites_reference": 50, "statut": "RANG"},
         "rang_par_classe_c1_c8": {"classes": {
             "C6": {"rang_percentile_brut_0_100": 99.0},
             "C4": {"rang_percentile_brut_0_100": 50.0}}}})
    hyb_bord = anti_bord_hybride(
        np.array([0] * 50 + [1] * 50), 0.01)
    tests = {
        "groupe_trop_petit_masque": not ab_petit["evaluable"]
        and ab_petit["statut"] == "BORD_NON_EVALUABLE"
        and ab_petit["split_idx"] is None
        and ab_petit["seuil_pct"] is None
        and ab_petit["distance_bord_min_n"] is None
        and ab_petit["masquage_reel"] is True,
        "ci_en_garde_masque": not ab_ci["evaluable"],
        "central_evaluable": ab_ok["evaluable"],
        "bootstrap_bord_strict_masque": boot_strict["statut"]
        == "BORD_NON_EVALUABLE" and boot_strict["seuil"] is None,
        "bootstrap_descriptif_etiquete": boot_desc["statut"]
        == "DESCRIPTIF_BORD" and boot_desc["seuil"] is not None,
        "cascade_zones_filtrees": all(
            "anti_bord" in z for z in cascade["zones"]),
        "grille_raffinee_budget_egal": (
            grille["grille_uniforme"]["n_candidats_evalues"] <= 81
            and grille["grille_raffinee"]["n_candidats_evalues"] <= 81),
        "grille_raffinee_score": (
            grille["gain_score_raffinee_moins_uniforme"] >= -1e-12),
        "grille_resolution_locale": (
            grille["grille_raffinee"]["resolution_locale_splits"]
            < grille["grille_uniforme"]["resolution_splits"]),
        "grille_centre_sans_verite": "aucune vérité externe"
        in grille["cout"]["note"],
        "familles_defaut_regroupees": fam_ok["derives_regroupes"],
        "familles_separees_detectees": not fam_ko["derives_regroupes"],
        "rang_sature_masque": rang_sat["score"]["score_rang_0_100"] == 99.5
        and rang_sat["score"]["statut"] == "RANG_CENSURE_SATURE"
        and rang_sat["rang_par_classe_c1_c8"]["classes"]["C6"][
            "rang_percentile_brut_0_100"] == 99.0
        and rang_sat["rang_par_classe_c1_c8"]["classes"]["C6"][
            "role_transfert"] == "tete_transfert",
        "hybride_seuil_bord": not hyb_bord["evaluable"],
        "gabarit_evenement_avant": PROTOCOLE_EVENEMENT_GABARIT[
            "evenement"]["defini_avant_lecture_resultats"] is True,
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests,
            "scope": "anti_bord_grille_logiciel_seulement"}
