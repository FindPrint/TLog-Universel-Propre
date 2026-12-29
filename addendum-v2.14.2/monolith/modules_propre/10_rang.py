# Score de rang, jamais alarme — rang 0-100 par classe, anti-bord rang censuré.

RANG_TRAITS = (
    ("C2", "Higuchi", 1),
    ("C4", "lag1", -1),
    ("C6", "SampleEn", 1),
)

RANG_MIN_REFERENCE = 10

def _rang_fini(value):
    """Float fini ou None (rang)."""
    if isinstance(value, bool) or value is None:
        return None
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None

def rang_traits(x):
    """Traits représentants C2/C4/C6 d'une période, moteur natif.

    Mêmes estimateurs que la batterie des ancres : higuchi_fd (C2),
    lag-1 de c4_ralentissement (C4), sample_entropy (C6).
    Série constante : aucun trait, nommé par des None.
    """
    x = np.asarray(x, dtype=float).ravel()
    x = np.asarray(x, dtype=float).ravel()
    if not np.isfinite(x).all():
        raise ValueError("non-finis refusés, aucun filtrage silencieux")
    if len(x) < 30 or np.ptp(x) == 0:
        return {"C2": None, "C4": None, "C6": None}
    return {
        "C2": _rang_fini(higuchi_fd(x)),
        "C4": _rang_fini(c4_ralentissement(x).get("lag1")),
        "C6": _rang_fini(sample_entropy(x)),
    }

def _rang_percentile(value, reference_values):
    """Percentile midrank 0-100 de value parmi les références finies."""
    refs = [float(v) for v in reference_values
            if _rang_fini(v) is not None]
    if value is None or not refs:
        return None
    below = sum(1 for v in refs if v < value)
    equal = sum(1 for v in refs if v == value)
    return 100.0 * (below + 0.5 * equal) / len(refs)

RANG_CLASSES = (
    ("C1", "moins_log_ratio_ecart_type"),
    ("C2", "Higuchi"),
    ("C3", "TwoNN"),
    ("C4", "lag1"),
    ("C5", "LevinaBickel"),
    ("C6", "SampleEn"),
    ("C7", "z_lag1_contre_permutations"),
    ("C8", "z_SampleEn_contre_IAAFT"),
)

def rang_classes_traits(x, seed=0, n_null=10):
    """Un représentant par classe C1-C8 d'une période, moteur natif.

    C1 confinement direct, C2 Higuchi, C3 TwoNN, C4 lag-1,
    C5 Levina-Bickel, C6 SampleEn : mêmes champs que les ancres.
    C7 : z du lag-1 contre permutations seedées. C8 : z de
    SampleEn contre surrogats IAAFT seedés (définition de travail
    restreinte C5/C6, séparation non démontrée). n_null=0 :
    C7/C8 None nommés, jamais simulés.
    """
    x = np.asarray(x, dtype=float).ravel()
    x = np.asarray(x, dtype=float).ravel()
    if not np.isfinite(x).all():
        raise ValueError("non-finis refusés, aucun filtrage silencieux")
    out = {cls: None for cls, _ in RANG_CLASSES}
    if len(x) < 30 or np.ptp(x) == 0:
        return out
    lag1 = c4_ralentissement(x).get("lag1")
    sampen = _rang_fini(sample_entropy(x))
    out.update({
        "C1": _rang_fini(c1_confinement(x).get(
            "moins_log_ratio_ecart_type")),
        "C2": _rang_fini(higuchi_fd(x)),
        "C3": _rang_fini(two_nn_series(x)),
        "C4": _rang_fini(lag1),
        "C5": _rang_fini(levina_bickel_series(x)),
        "C6": sampen,
    })
    if int(n_null) > 0:
        rng = np.random.default_rng(int(seed))
        if lag1 is not None:
            vals = []
            for _ in range(int(n_null)):
                v = c4_ralentissement(
                    rng.permutation(x)).get("lag1")
                if _rang_fini(v) is not None:
                    vals.append(float(v))
            if len(vals) > 1 and float(np.std(vals, ddof=1)) > 0:
                out["C7"] = float((lag1 - np.mean(vals))
                                  / np.std(vals, ddof=1))
        if sampen is not None:
            vals = []
            for _ in range(int(n_null)):
                v = _rang_fini(sample_entropy(
                    iaaft(x, rng, max_iter=50)))
                if v is not None:
                    vals.append(v)
            if len(vals) > 1 and float(np.std(vals, ddof=1)) > 0:
                out["C8"] = float((sampen - np.mean(vals))
                                  / np.std(vals, ddof=1))
    return out

def rang_par_classe(current_traits, reference_traits):
    """Rang percentile brut 0-100 de chaque classe C1-C8.

    Chaque classe seule contre la référence, jamais moyennée en
    verdict, aucun signe de risque imposé : percentile haut =
    valeur haute parmi les références, rien de plus. Fonction
    pure, la validation l'appelle telle quelle. Alarme None.
    """
    reference_traits = list(reference_traits)
    classes = {}
    for cls, champ in RANG_CLASSES:
        v = _rang_fini((current_traits or {}).get(cls))
        refs = [_rang_fini((t or {}).get(cls))
                for t in reference_traits]
        refs = [r for r in refs if r is not None]
        rang = (_rang_percentile(v, refs)
                if v is not None and len(refs) >= RANG_MIN_REFERENCE
                else None)
        classes[cls] = {
            "champ_representant": champ,
            "valeur": v,
            "n_reference_finies": len(refs),
            "rang_percentile_brut_0_100": rang,
            "statut": "RANG" if rang is not None else "NON_EVALUABLE",
            "interpretation": (
                "valeur plus haute que %.1f %% des %d périodes de "
                "référence pour %s ; descriptif, ni alarme ni régime"
                % (rang, len(refs), cls)) if rang is not None else None,
            "alarme": None, "verdict_regime": None,
        }
    return {
        "classes": classes,
        "n_periodes_reference": len(reference_traits),
        "note": ("rang individuel par classe C1-C8, jamais moyenné "
                 "en verdict ; C7 référence C1-C4, C8 IAAFT "
                 "référence C5/C6 définition de travail non "
                 "démontrée ; prédiction non démontrée"),
        "alarme": None, "verdict_regime": None,
    }

def rang_score_traits(current_traits, reference_traits):
    """Rang d'un jeu de traits contre une distribution de référence.

    Traits orientés (C2 +, C4 -, C6 +), standardisés par la
    référence seulement, composite = moyenne des z orientés
    disponibles, rang = percentile midrank du composite courant
    parmi les composites de référence. Fonction pure : la
    validation dev15 l'appelle telle quelle sur les traits gelés.
    """
    reference_traits = list(reference_traits)
    calibration = {}
    oriented_reference = {}
    for cls, champ, sens in RANG_TRAITS:
        vals = []
        for traits in reference_traits:
            v = _rang_fini((traits or {}).get(cls))
            if v is not None:
                vals.append(sens * v)
        oriented_reference[cls] = vals
        mean = float(np.mean(vals)) if vals else None
        sd = float(np.std(vals, ddof=1)) if len(vals) > 1 else None
        inclus = bool(sd is not None and sd > 0)
        calibration[cls] = {
            "champ": champ, "sens_oriente": sens,
            "n_reference_finies": len(vals),
            "moyenne_oriente_reference": mean,
            "ecart_type_oriente_reference": sd,
            "inclus_dans_composite": inclus,
            "raison_exclusion": (None if inclus else
                                 "référence insuffisante ou écart-type nul"),
        }

    def composite(traits):
        zs = []
        for cls, champ, sens in RANG_TRAITS:
            cal = calibration[cls]
            v = _rang_fini((traits or {}).get(cls))
            if v is None or not cal["inclus_dans_composite"]:
                continue
            zs.append((sens * v - cal["moyenne_oriente_reference"])
                      / cal["ecart_type_oriente_reference"])
        return float(np.mean(zs)) if zs else None

    reference_composites = [c for c in
                            (composite(t) for t in reference_traits)
                            if c is not None]
    current_composite = composite(current_traits)
    traits_detail = {}
    for cls, champ, sens in RANG_TRAITS:
        v = _rang_fini((current_traits or {}).get(cls))
        cal = calibration[cls]
        traits_detail[cls] = {
            "champ": champ, "valeur": v, "sens_oriente": sens,
            "percentile_oriente_contre_reference": (
                _rang_percentile(sens * v, oriented_reference[cls])
                if v is not None else None),
            "z_oriente": (
                (sens * v - cal["moyenne_oriente_reference"])
                / cal["ecart_type_oriente_reference"]
                if v is not None and cal["inclus_dans_composite"]
                else None),
            "inclus_dans_composite": bool(
                v is not None and cal["inclus_dans_composite"]),
        }
    if (current_composite is None
            or len(reference_composites) < RANG_MIN_REFERENCE):
        return {
            "statut": "NON_EVALUABLE",
            "raison": ("composite courant absent ou moins de %d "
                       "composites de référence" % RANG_MIN_REFERENCE),
            "score_rang_0_100": None,
            "composite_z": current_composite,
            "n_composites_reference": len(reference_composites),
            "traits": traits_detail, "calibration_reference": calibration,
            "alarme": None, "verdict_regime": None,
        }
    rank = _rang_percentile(current_composite, reference_composites)
    quantiles = {
        ("q%d" % q): float(np.percentile(reference_composites, q))
        for q in (50, 80, 90, 95)}
    if rank < 50:
        bande = "[0,50)"
    elif rank < 80:
        bande = "[50,80)"
    elif rank < 90:
        bande = "[80,90)"
    else:
        bande = "[90,100]"
    return {
        "statut": "RANG",
        "score_rang_0_100": rank,
        "bande_descriptive": bande,
        "composite_z": current_composite,
        "n_composites_reference": len(reference_composites),
        "quantiles_composite_reference": quantiles,
        "traits": traits_detail,
        "calibration_reference": calibration,
        "interpretation": (
            "période courante plus haute que %.1f %% des %d périodes "
            "de référence sur le composite orienté C2/C4/C6 (plus "
            "risquée au sens de l'événement de volatilité dev15, par "
            "construction) ; ce n'est ni une alarme ni un régime"
            % (rank, len(reference_composites))),
        "alarme": None, "verdict_regime": None,
    }

def _rang_window(n_current, n_reference, window, step, causal):
    """Fenêtre effective : la plus grande <= demandée qui donne
    au moins PN_RANG_MIN_REFERENCE fenêtres de référence."""
    upper = min(int(window), int(n_current))
    if not causal:
        upper = min(upper, int(n_reference))
    for w in range(upper, 29, -1):
        s = int(step) if step else max(1, w // 40)
        if causal:
            last_start = n_current - 2 * w
        else:
            last_start = n_reference - w
        if last_start < 0:
            continue
        count = last_start // s + 1
        if count >= RANG_MIN_REFERENCE:
            return w, s, count
    return None, (int(step) if step else None), 0

def rang_score(header, mat, column=None, reference_header=None,
            reference_mat=None, reference_column=None, window=240,
            step=None, seed=0, n_null=0, n_null_rang=10,
            descriptive_bord=False):
    """Score de rang 0-100 d'une période, jamais une alarme.

    Période courante : dernière fenêtre de la série lue. Référence :
    série fournie (fenêtres glissantes de même longueur), sinon
    fenêtres entièrement avant la période courante (causal, aucun
    point courant ou futur dans la référence). Qualification
    d'abord, sur la série lue et sur la référence fournie.
    """
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim != 2 or mat.shape[1] != len(header):
        raise ValueError("rang : matrice 2D alignée sur l'en-tête")
    if len(set(header)) != len(header):
        raise ValueError("rang : noms de colonnes dupliqués, refusé")
    if int(window) < 30:
        raise ValueError("rang : fenêtre >= 30")
    if step is not None and int(step) < 1:
        raise ValueError("rang : pas >= 1")
    if int(n_null) < 0:
        raise ValueError("rang : n_null >= 0")
    if int(n_null_rang) < 0:
        raise ValueError("rang : n_null_rang >= 0")
    if column is None:
        column = next((name for name in header
                       if name not in ("step", "index", "t")), header[0])
    if column not in header:
        raise ValueError("rang : colonne inconnue %r" % (column,))
    x = mat[:, header.index(column)]
    causal = reference_mat is None
    ref_x = None
    ref_column = None
    if not causal:
        reference_header = list(reference_header)
        reference_mat = np.asarray(reference_mat, dtype=float)
        if (reference_mat.ndim != 2
                or reference_mat.shape[1] != len(reference_header)):
            raise ValueError("rang : référence 2D alignée sur son en-tête")
        if len(set(reference_header)) != len(reference_header):
            raise ValueError("rang : colonnes de référence dupliquées")
        ref_column = reference_column or (
            column if column in reference_header else next(
                (name for name in reference_header
                 if name not in ("step", "index", "t")),
                reference_header[0]))
        if ref_column not in reference_header:
            raise ValueError("rang : colonne de référence inconnue %r"
                             % (ref_column,))
        ref_x = reference_mat[:, reference_header.index(ref_column)]

    # Qualification d'abord, avant tout trait et toute ancre.
    qualif = qualification(header, mat, column=column)
    qualif_ref = (None if causal else qualification(
        reference_header, reference_mat, column=ref_column))
    out = {
        "version": VERSION,
        "mode": "score_de_rang",
        "sortie_principale": ("rang_causal_meme_domaine" if causal
                              else "rang_transfert_reference_fournie_secondaire"),
        "lecture_transfert_tete": ["C6", "C4"],
        "lecture_autres_classes": ["C1", "C2", "C3", "C5", "C7", "C8"],
        "colonne": column,
        "qualification": qualif,
        "qualification_reference": qualif_ref,
        "reference": {
            "type": ("fenetre_passee_causale" if causal
                     else "domaine_fourni"),
            "colonne_reference": ref_column,
            "causale": bool(causal),
        },
        "score": None,
        "rang_par_classe_c1_c8": None,
        "ancres_c1_c8_periode_courante": None,
        "alarme": None,
        "verdict_regime": None,
        "prediction": "NON_DEMONTREE",
        "conclusion_clinique": None,
    }
    if not qualif.get("qualifie") or (
            qualif_ref is not None and not qualif_ref.get("qualifie")):
        out["statut"] = "NON_QUALIFIE"
        out["note"] = ("non qualifié : score et ancres non calculés")
        return out

    w, s, n_ref_windows = _rang_window(
        len(x), 0 if causal else len(ref_x), window, step, causal)
    out["parametres"] = {
        "fenetre_demandee": int(window), "fenetre_effective": w,
        "pas": s, "seed": int(seed), "n_null_par_nul": int(n_null),
        "n_null_rang_c7_c8": int(n_null_rang),
        "adaptation_fenetre": (
            None if w == int(window) else
            "fenêtre réduite pour obtenir au moins %d fenêtres de "
            "référence" % RANG_MIN_REFERENCE),
    }
    if w is None:
        out["statut"] = "NON_EVALUABLE"
        out["note"] = ("série trop courte pour une période et au "
                       "moins %d fenêtres de référence"
                       % RANG_MIN_REFERENCE)
        return out
    current = x[-w:]
    out["periode_courante"] = {
        "indices_dans_serie": [int(len(x) - w), int(len(x))],
        "n": int(w),
        "constante": bool(np.ptp(current) == 0),
    }
    if causal:
        starts = list(range(0, len(x) - 2 * w + 1, s))
        reference_series = x
    else:
        starts = list(range(0, len(ref_x) - w + 1, s))
        reference_series = ref_x
    out["reference"].update({
        "n_fenetres": len(starts),
        "fenetre": int(w), "pas": int(s),
        "chevauchement_fenetres": bool(s < w),
        "premier_debut": int(starts[0]), "dernier_debut": int(starts[-1]),
        "fin_derniere_fenetre_reference": int(starts[-1] + w),
        "note_causalite": (
            "fenêtres de référence entièrement avant la période "
            "courante ; aucun point courant ou futur"
            if causal else
            "domaine de référence fourni par l'appelant ; nature et "
            "provenance à déclarer par l'appelant"),
    })
    if out["periode_courante"]["constante"]:
        out["statut"] = "NON_EVALUABLE"
        out["note"] = ("période courante constante : aucun trait, "
                       "score et ancres non calculés")
        return out

    # Ancres de la période courante ; traits représentants relus
    # dans les ancres, même moteur natif que la référence.
    ancres = ancres_c1_c8(current, n_null=int(n_null), seed=int(seed))
    out["ancres_c1_c8_periode_courante"] = ancres
    current_traits = {
        "C2": _rang_fini(
            ancres["classes"]["C2"]["champs"].get("Higuchi")),
        "C4": _rang_fini(
            ancres["classes"]["C4"]["champs"].get("lag1")),
        "C6": _rang_fini(
            ancres["classes"]["C6"]["champs"].get("SampleEn")),
    }
    reference_traits = [rang_traits(reference_series[a:a + w])
                        for a in starts]
    score = rang_score_traits(current_traits, reference_traits)
    out["score"] = score
    current_classes = rang_classes_traits(
        current, seed=int(seed), n_null=int(n_null_rang))
    reference_classes = [
        rang_classes_traits(reference_series[a:a + w],
                               seed=int(seed) + 1 + i,
                               n_null=int(n_null_rang))
        for i, a in enumerate(starts)]
    out["rang_par_classe_c1_c8"] = rang_par_classe(
        current_classes, reference_classes)
    out = anti_bord_rang(out, descriptive_bord)
    out["statut"] = out["score"]["statut"]
    out["note"] = (
        "score de rang composite et rang par classe C1-C8 : plus haut "
        "que X % des périodes de "
        "référence sur le composite C2/C4/C6 orienté ; jamais "
        "alarme, jamais régime, référence 4 et T_log non démontrés, "
        "aucune conclusion clinique, financière ou climatique")
    return out

def route_rang(argv=None):
    """Route canonique --rang, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Score de rang 0-100 contre une référence "
                    "(domaine fourni ou fenêtre passée causale), "
                    "jamais une alarme")
    ap.add_argument("--input", required=True)
    ap.add_argument("--column",
                    help="colonne lue (défaut : première hors index)")
    ap.add_argument("--reference-input",
                    help="série du domaine de référence ; défaut : "
                         "fenêtre passée causale de la série lue")
    ap.add_argument("--reference-column",
                    help="colonne de référence (défaut : même nom si "
                         "présent, sinon première hors index)")
    ap.add_argument("--window", type=int, default=240,
                    help="longueur de période demandée (défaut 240, "
                         "adaptée et nommée si nécessaire)")
    ap.add_argument("--step", type=int,
                    help="pas des fenêtres de référence (défaut : "
                         "fenêtre/40)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n-null", type=int, default=0,
                    help="tirages par nul C7/C8 des ancres ; 0 = sans")
    ap.add_argument("--descriptive-bord", action="store_true",
                    help="lecture descriptive étiquetée si rang saturé au bord")
    ap.add_argument("--n-null-rang", type=int, default=10,
                    help="tirages C7 permutations / C8 IAAFT du rang "
                         "par classe (défaut 10 ; 0 = C7/C8 non "
                         "évaluables nommés)")
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    ref_header = ref_mat = None
    if q.reference_input:
        ref_header, ref_mat = charger_tableau(q.reference_input)
    try:
        out = rang_score(
            header, mat, column=q.column,
            reference_header=ref_header, reference_mat=ref_mat,
            reference_column=q.reference_column, window=q.window,
            step=q.step, seed=q.seed, n_null=q.n_null,
            n_null_rang=q.n_null_rang,
            descriptive_bord=q.descriptive_bord)
    except ValueError as exc:
        ap.error(str(exc))
    out["source"] = q.input
    out["source_reference"] = q.reference_input
    out["provenance"] = (
        "fichiers fournis par l'appelant ; nature des lignes, de "
        "l'axe et du domaine de référence à déclarer par l'appelant, "
        "aucune donnée embarquée")
    emettre(out, q.output)
    return 0 if out.get("statut") in ("RANG", "RANG_CENSURE_SATURE") else 2

def rang_autotest():
    """Autotest logiciel rang, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    # Formule pure : haut orienté = rang haut, bas = rang bas.
    reference = [{"C2": 1.2 + 0.01 * i, "C4": 0.9 - 0.01 * i,
                  "C6": 0.5 + 0.02 * i} for i in range(20)]
    haut = rang_score_traits(
        {"C2": 1.9, "C4": 0.1, "C6": 1.5}, reference)
    bas = rang_score_traits(
        {"C2": 1.0, "C4": 0.99, "C6": 0.1}, reference)
    # Route causale : série longue, référence avant la période.
    n = 600
    t = np.arange(n)
    serie = np.sin(2.0 * np.pi * t / 25.0) + 0.3 * rng.normal(size=n)
    header = ["t", "flux"]
    mat = np.column_stack([t.astype(float), serie])
    causal = rang_score(header, mat, column="flux", window=120, step=10,
                     descriptive_bord=True)
    causal_strict = rang_score(header, mat, column="flux", window=120,
                            step=10)
    # Référence fournie : autre série, même longueur de période.
    autre = np.cumsum(rng.normal(size=n)) * 0.1\
        + np.sin(2.0 * np.pi * t / 40.0)
    fourni = rang_score(
        header, mat, column="flux",
        reference_header=header,
        reference_mat=np.column_stack([t.astype(float), autre]),
        window=120, step=10)
    classes_haut = rang_par_classe(
        {cls: 100.0 for cls, _ in RANG_CLASSES},
        [{cls: float(i) for cls, _ in RANG_CLASSES}
         for i in range(20)])
    classes_bas = rang_par_classe(
        {cls: -100.0 for cls, _ in RANG_CLASSES},
        [{cls: float(i) for cls, _ in RANG_CLASSES}
         for i in range(20)])
    court = rang_score(header, mat[:10], column="flux", window=120)
    constante = rang_score(
        header, np.column_stack([t.astype(float), np.ones(n)]),
        column="flux", window=120, step=10)
    tests = {
        "formule_haut": haut["score_rang_0_100"] is not None
        and haut["score_rang_0_100"] > 90.0,
        "formule_bas": bas["score_rang_0_100"] is not None
        and bas["score_rang_0_100"] < 10.0,
        "causal_score_0_100": causal["statut"] in ("RANG", "BORD_NON_EVALUABLE", "RANG_CENSURE_SATURE")
        and 0.0 <= causal["score"]["score_rang_0_100"] <= 100.0,
        "causal_sans_fuite": causal["reference"]["causale"] is True
        and causal["reference"]["fin_derniere_fenetre_reference"]
        <= causal["periode_courante"]["indices_dans_serie"][0],
        "ancres_c1_c8": list(
            causal["ancres_c1_c8_periode_courante"]["classes"])
        == [f"C{i}" for i in range(1, 9)],
        "traits_c2_c4_c6": list(causal["score"]["traits"])
        == ["C2", "C4", "C6"],
        "rang_par_classe_c1_c8": list(
            causal["rang_par_classe_c1_c8"]["classes"])
        == [f"C{i}" for i in range(1, 9)]
        and all(c["rang_percentile_brut_0_100"] is None
                or 0.0 <= c["rang_percentile_brut_0_100"] <= 100.0
                for c in causal["rang_par_classe_c1_c8"]
                ["classes"].values()),
        "classes_haut_bas": all(
            c["rang_percentile_brut_0_100"] > 90.0
            for c in classes_haut["classes"].values())
        and all(c["rang_percentile_brut_0_100"] < 10.0
                for c in classes_bas["classes"].values()),
        "classes_jamais_alarme": classes_haut["alarme"] is None
        and causal["rang_par_classe_c1_c8"]["alarme"] is None,
        "anti_bord_strict_masque": (
            causal_strict["score"]["score_rang_0_100"] is not None
            and causal_strict["anti_bord"]["statut"]
            in ("RANG_CENSURE_SATURE", "EVALUABLE")
            if not causal_strict["anti_bord"]["evaluable"] else True),
        "reference_fournie": fourni["statut"] in ("RANG", "BORD_NON_EVALUABLE", "RANG_CENSURE_SATURE")
        and fourni["reference"]["type"] == "domaine_fourni"
        and fourni["qualification_reference"].get("qualifie") is True,
        "interpretation_pourcent": "%" in causal["score"]["interpretation"],
        "court_non_qualifie": court["statut"] == "NON_QUALIFIE"
        and court["score"] is None
        and court["ancres_c1_c8_periode_courante"] is None,
        "constante_non_evaluable": constante["statut"] == "NON_EVALUABLE"
        and constante["score"] is None,
        "jamais_alarme_ni_regime": causal["alarme"] is None
        and causal["verdict_regime"] is None
        and causal["score"]["alarme"] is None
        and causal["prediction"] == "NON_DEMONTREE"
        and causal["conclusion_clinique"] is None,
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests, "scope": "rang_logiciel_seulement"}

def anti_bord_rang(out, descriptive_bord=False):
    """Anti-bord rang, quatre cas sans absorption.

    1. rang central, référence >= 20 : EVALUABLE.
    2. rang saturé (<=2 ou >=98), référence >= 20 :
       RANG_CENSURE_SATURE, information conservée et étiquetée.
    3. rang central, référence < 20 : BORD_NON_EVALUABLE.
    4. rang saturé, référence < 20 : BORD_NON_EVALUABLE, la
       saturation n'absorbe pas la référence trop courte.
    Aucun masquage : le rang reste écrit, le statut dit son sort.
    """
    out = dict(out)
    score = dict(out.get("score") or {})
    rang = score.get("score_rang_0_100")
    n_ref = score.get("n_composites_reference") or 0
    sature = rang is not None and (
        rang <= ANTI_BORD_RANG_SATURATION
        or rang >= 100.0 - ANTI_BORD_RANG_SATURATION)
    ref_courte = bool(n_ref) and n_ref < 20
    raisons = []
    if sature:
        raisons.append("rang %.2f sature au bord de la reference" % rang)
    if ref_courte:
        raisons.append("reference %d fenetres < 20, resolution de rang "
                       "trop grossiere" % n_ref)
    if rang is None:
        statut, evaluable, censure = "BORD_NON_EVALUABLE", False, False
        raisons.append("rang absent")
    elif ref_courte:
        statut, evaluable, censure = "BORD_NON_EVALUABLE", False, False
    elif sature:
        statut, evaluable, censure = "RANG_CENSURE_SATURE", True, True
    else:
        statut, evaluable, censure = "EVALUABLE", True, False
    out["anti_bord"] = {
        "statut": statut, "evaluable": evaluable, "censure": censure,
        "raisons": raisons, "rang": rang, "n_reference": n_ref,
        "distance_bord_min": (min(rang, 100.0 - rang)
                              if rang is not None else None),
        "regle": ("quatre cas : central/sature x reference >=20/<20 ; "
                  "sature conserve et etiquete si reference suffisante, "
                  "non evaluable si reference courte, aucun masquage")}
    if rang is not None and statut != "EVALUABLE":
        if descriptive_bord:
            score["etiquette"] = "DESCRIPTIF_BORD"
            out["etiquette"] = "DESCRIPTIF_BORD"
        if not descriptive_bord:
            score["statut"] = statut
        score["censure"] = censure
        if statut == "RANG_CENSURE_SATURE" and not descriptive_bord:
            score["interpretation"] = (
                "rang sature : au-dela de %.0f, information censuree"
                % (100.0 - ANTI_BORD_RANG_SATURATION)
                if rang >= 100.0 - ANTI_BORD_RANG_SATURATION else
                "rang sature : en deca de %.0f, information censuree"
                % ANTI_BORD_RANG_SATURATION)
        elif ref_courte and not descriptive_bord:
            score["interpretation"] = (
                "rang non evaluable : reference %d fenetres < 20, "
                "valeur ecrite mais sans lecture" % n_ref)
        out["score"] = score
    rpc = out.get("rang_par_classe_c1_c8") or {}
    classes = {}
    for cls, row in (rpc.get("classes") or {}).items():
        row = dict(row)
        r = row.get("rang_percentile_brut_0_100")
        sat = (r is not None and (r <= ANTI_BORD_RANG_SATURATION
                                  or r >= 100.0
                                  - ANTI_BORD_RANG_SATURATION))
        if r is None or ref_courte:
            st, ev, cen = "BORD_NON_EVALUABLE", False, False
        elif sat:
            st, ev, cen = "RANG_CENSURE_SATURE", True, True
        else:
            st, ev, cen = "EVALUABLE", True, False
        row["anti_bord"] = {
            "statut": st, "evaluable": ev, "censure": cen,
            "distance_bord_min": (min(r, 100.0 - r)
                                  if r is not None else None),
            "n_reference": n_ref}
        row["role_transfert"] = ("tete_transfert"
                                 if cls in ("C6", "C4") else "lecture")
        if st != "EVALUABLE":
            row["statut"] = st
            row["censure"] = cen
            if descriptive_bord:
                row["etiquette"] = "DESCRIPTIF_BORD"
        classes[cls] = row
    if rpc:
        out["rang_par_classe_c1_c8"] = dict(rpc, classes=classes)
    return out
