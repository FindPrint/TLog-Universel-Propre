# Rotation unifiée — rotations brutes, familles, cascades mono, qui mène/suit.

def _resume_axe(resultats, n, descriptive_bord=False):
    """Résumé rotation : seuil masqué si anti-bord strict échoue."""
    rows = {}
    for ctrl, r in resultats.items():
        split = r.get("split_idx")
        ab = anti_bord_seuil(n, split, descriptive_bord=descriptive_bord) if split is not None else {
            "statut": "BORD_NON_EVALUABLE", "evaluable": False,
            "raison": r.get("non_evaluable_reason") or "split absent"}
        seuil = r.get("boundary_control")
        if not ab["evaluable"] and not descriptive_bord:
            seuil = None
        rows[ctrl] = {
            "controle": ctrl,
            "flux_analyses": "toutes les autres colonnes",
            "controle_jamais_analyse": True,
            "verdict_axe": r.get("verdict"),
            "maxsep": r.get("maxsep_reel"),
            "seuil_controle": seuil,
            "seuil_pct": r.get("t0_pct") if (
                ab["evaluable"] or descriptive_bord) else None,
            "split_idx": split if (ab["evaluable"] or descriptive_bord) else None,
            "p_permutation": r.get("p_empirique_sup"),
            "q_bh_fdr": r.get("q_bh"),
            "plateau": r.get("plateau_flag"),
            "width90": r.get("width90"),
            "top_fluxes": r.get("top_fluxes"),
            "anti_bord": ab,
            "etiquette": ("DESCRIPTIF_BORD"
                          if descriptive_bord and not ab["evaluable"]
                          else None),
        }
    return rows

def _ordre_cascades(cascades):
    """Qui mène, qui suit : seuils centraux évaluables triés en pct."""
    rows = []
    for nom, casc in cascades.items():
        central = None
        for zone in (casc or {}).get("zones", []):
            if zone.get("zone") == "central":
                central = zone
        seuil = (central or {}).get("seuil") or {}
        if seuil.get("threshold_pct") is not None:
            rows.append({"nom": nom,
                         "seuil_pct": seuil["threshold_pct"],
                         "seuil_controle": seuil.get("threshold_control"),
                         "score": seuil.get("score_maxsep_cohen")})
    rows.sort(key=lambda r: r["seuil_pct"])
    for i, row in enumerate(rows):
        row["rang_arrivee"] = i + 1
        row["role"] = ("mene" if i == 0 else
                       "suit_dernier" if i == len(rows) - 1 else "suit")
    return rows

def rotation(header, mat, control, seed=20261227, n_null=39,
                n_boot=100, descriptive_bord=False,
                declared_families=None,
                politique_primaire="abstention"):
    """Rotation unifiée axe cible / contrôle / flux.

    Trois lectures du même tableau, jamais moyennées :
    1. rotations brutes : chaque colonne contrôle à tour de rôle,
       les autres flux, nul permutation, FDR Benjamini-Hochberg ;
    2. rotations de familles : flux dérivés regroupés, un vote
       par famille, même rotation sur la table des familles ;
    3. cascades mono : chaque flux hors contrôle cible lu seul
       le long de l'axe cible, cascade individuelle 5 seuils.
    Plus l'aiguillage bruit sur l'axe cible. Qualification
    d'abord, anti-bord strict sur chaque seuil rapporté.
    Qui mène / qui suit est lu par loupe, aucun consensus exigé,
    aucun verdict de régime, prédiction non démontrée.
    """
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim != 2 or mat.shape[1] != len(header):
        raise ValueError("rotation : matrice 2D alignée sur l'en-tête")
    if len(set(header)) != len(header):
        raise ValueError("rotation : en-têtes dupliqués refusés")
    if control not in header:
        raise ValueError("rotation : contrôle inconnu %r" % (control,))
    if not np.isfinite(mat).all():
        raise ValueError("rotation : valeurs non finies refusées, "
                         "aucun filtrage silencieux")
    flux = [h for h in header if h != control]
    if len(flux) < 1 or len(header) < 2:
        raise ValueError("rotation : au moins un flux hors contrôle")
    if int(n_null) < 0 or int(n_boot) < 0:
        raise ValueError("rotation : n_null et n_boot >= 0")
    qualif = qualification(header, mat, column=flux[0])
    out = {
        "version": VERSION,
        "mode": "rotation_unifiee",
        "axe_cible_controle": control,
        "flux": flux,
        "n": int(len(mat)),
        "qualification": qualif,
        "rotations_brutes": None,
        "rotations_familles": None,
        "cascades_mono": None,
        "aiguillage": None,
        "qui_mene_qui_suit": None,
        "verdict_regime": None,
        "prediction": "NON_DEMONTREE",
        "conclusion_clinique": None,
        "note": ("trois loupes côte à côte, jamais moyennées ; "
                 "plusieurs seuils en chaîne causale possibles, "
                 "aucun consensus exigé ; analyse seulement"),
    }
    if not qualif.get("qualifie"):
        out["statut"] = "NON_QUALIFIE"
        out["note"] = "non qualifié : rotations non calculées"
        return out
    n = len(mat)
    # 1. Rotations brutes, chaque colonne contrôle à tour de rôle.
    brut = axe_externe((header, mat), control, seed=int(seed),
                       n_nulls=int(n_null), null_mode="permute",
                       rotations=True, jobs=1)
    out["rotations_brutes"] = {
        "n_null_par_controle": int(n_null),
        "nul": "permutation lignes entières, FDR Benjamini-Hochberg",
        "par_controle": _resume_axe(
            brut["resultats"], n, descriptive_bord),
    }
    # 2. Rotations de familles, un vote par famille.
    agg = familles_agreger(header, mat, control, declared_families)
    fam_header = [control] + agg["family_names"]
    fam_mat = np.column_stack([agg["control_values"], agg["Y"]])
    fam = axe_externe((fam_header, fam_mat), control, seed=int(seed),
                      n_nulls=int(n_null), null_mode="permute",
                      rotations=True, jobs=1)
    out["selection_primaire"] = selection_primaire_rotation(
        _resume_axe(fam["resultats"], n, descriptive_bord),
        politique_primaire)
    out["rotations_familles"] = {
        "familles": agg["families"],
        "n_flux": agg["n_flux"], "n_familles": agg["n_families"],
        "n_null_par_controle": int(n_null),
        "par_controle": _resume_axe(
            fam["resultats"], n, descriptive_bord),
    }
    # Cascades de familles le long de l'axe cible, pour l'ordre.
    ctrl_vals = agg["control_values"]
    casc_fam = {}
    for j, nom in enumerate(agg["family_names"]):
        casc_fam[nom] = cascade_seuils(
            ctrl_vals, agg["Y"][:, [j]],
            descriptive_bord=descriptive_bord)
    # 3. Cascades mono, chaque flux seul le long de l'axe cible.
    mono = mono_colonne(header, mat, column=flux[0], control=control,
                           all_columns=True, seed=int(seed),
                           n_boot=int(n_boot), n_null=0,
                           descriptive_bord=descriptive_bord)
    par_col = (mono["comparaison_toutes_colonnes"]
               ["resultats_par_colonne"])
    casc_mono = {nom: par_col[nom]["cascade_individuelle_5_seuils"]
                 for nom in flux}
    out["cascades_mono"] = {
        "par_flux": {nom: {
            "cascade_individuelle_5_seuils": casc_mono[nom],
            "lecture_reduite": par_col[nom]["lecture_reduite"],
            "bootstrap_ci_seuil": par_col[nom]["bootstrap_ci_seuil"],
        } for nom in flux},
        "aucune_moyenne_entre_flux": True,
    }
    out["aiguillage"] = aiguillage(header, mat, control=control)
    cible_brut = out["rotations_brutes"]["par_controle"].get(control, {})
    out["qui_mene_qui_suit"] = {
        "loupe_mono_cascades": _ordre_cascades(casc_mono),
        "loupe_familles_cascades": _ordre_cascades(casc_fam),
        "loupe_brute_axe_cible_top_fluxes": cible_brut.get("top_fluxes"),
        "lecture": ("ordre d'arrivée des seuils centraux évaluables "
                    "par loupe ; un flux qui mène sous une loupe peut "
                    "suivre sous une autre, c'est de l'information, "
                    "pas une contradiction à moyenner"),
    }
    out["statut"] = "LECTURE"
    return out

def route_rotation(argv=None):
    """Route canonique --rotation, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Rotation unifiée : brutes + familles + mono",
        allow_abbrev=False)
    ap.add_argument("--input", required=True)
    ap.add_argument("--control", required=True)
    ap.add_argument("--seed", type=int, default=20261227)
    ap.add_argument("--n-null", type=int, default=39)
    ap.add_argument("--n-boot", type=int, default=100)
    ap.add_argument("--families-json")
    ap.add_argument("--descriptive-bord", action="store_true")
    ap.add_argument("--politique-primaire", default="abstention",
                    choices=["abstention", "suivant"])
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    try:
        out = rotation(
            header, mat, q.control, seed=q.seed, n_null=q.n_null,
            n_boot=q.n_boot, descriptive_bord=q.descriptive_bord,
            declared_families=(json.loads(q.families_json)
                               if q.families_json else None),
            politique_primaire=q.politique_primaire)
    except ValueError as exc:
        ap.error(str(exc))
    out["source"] = q.input
    out["provenance"] = ("fichier fourni par l'appelant ; nature des "
                         "lignes et de l'axe à déclarer par l'appelant")
    emettre(out, q.output)
    return 0 if out["qualification"].get("qualifie") else 2

def rotation_autotest():
    """Autotest logiciel rotation, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    n = 300
    x = np.linspace(0.0, 1.0, n)
    tot = np.where(x < 0.4, rng.normal(0, 0.3, n),
                   rng.normal(2.0, 0.3, n))
    tard = np.where(x < 0.65, rng.normal(0, 0.3, n),
                    rng.normal(2.0, 0.3, n))
    header = ["x", "tot", "tard", "m", "m2"]
    m = tot.copy()
    mat = np.column_stack([x, tot, tard, m, m ** 2])
    out = rotation(header, mat, "x", seed=3, n_null=9, n_boot=20)
    ordre = out["qui_mene_qui_suit"]["loupe_mono_cascades"]
    tests = {
        "qualification_dabord": out["qualification"].get("qualifie") is True,
        "rotations_brutes_toutes_colonnes": sorted(
            out["rotations_brutes"]["par_controle"]) == sorted(header),
        "controle_jamais_analyse": all(
            r["controle_jamais_analyse"]
            for r in out["rotations_brutes"]["par_controle"].values()),
        "fdr_presente": all(
            "q_bh_fdr" in r
            for r in out["rotations_brutes"]["par_controle"].values()),
        "familles_un_vote": out["rotations_familles"]["n_familles"]
        <= out["rotations_familles"]["n_flux"],
        "cascades_mono_par_flux": sorted(
            out["cascades_mono"]["par_flux"]) == sorted(header[1:]),
        "qui_mene_avant_qui_suit": bool(ordre) and ordre[0]["nom"]
        in ("tot", "m", "m2"),
        "aiguillage_present": out["aiguillage"]["route"] in (
            "bruite_scan", "lisse_pics", "ambigu"),
        "primaire_jamais_bord": (
            out["selection_primaire"]["primaire"] is None
            or out["rotations_familles"]["par_controle"][
                out["selection_primaire"]["primaire"]]
            ["anti_bord"]["evaluable"]),
        "pas_de_verdict": out["verdict_regime"] is None
        and out["prediction"] == "NON_DEMONTREE",
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests, "scope": "clean_rotation_software_only"}
