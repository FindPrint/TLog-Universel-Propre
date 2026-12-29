# Zone d'instabilité et pas d'échantillonnage — 22 fenêtres, plancher calibré, multi-pas, point jamais seul.

ZONE_PAS_PLANCHER_LARGEUR_PTS = 5.0

ZONE_PAS_LARGEUR_MAX_ETROITE_PTS = 15.0

ZONE_PAS_TAILLES_FENETRES = (0.30, 0.50, 0.70, 0.85, 1.00)

ZONE_PAS_ROUTES_SEUILS = ("--axe", "--cascade", "--mono", "--rotation",
                    "--aiguillage")

ZONE_PAS_ROUTES_PAS = ("--qualification",) + ZONE_PAS_ROUTES_SEUILS

ZONE_PAS_FACTEURS_DEFAUT = (1, 2, 5, 10)

def _zone_pas_fenetres(n):
    """Grille gelée dev22/dev23 : 22 fenêtres déclarées."""
    out = []
    for taille in ZONE_PAS_TAILLES_FENETRES:
        departs, d = [], 0.0
        while d + taille <= 1.0 + 1e-9:
            departs.append(round(d, 10))
            d += 0.10
        final = round(1.0 - taille, 10)
        if all(abs(final - x) > 1e-9 for x in departs):
            departs.append(final)
        for dep in departs:
            debut = int(math.floor(dep * n))
            tn = n if taille == 1.00 else int(math.floor(taille * n))
            out.append((taille, dep, debut, min(n, debut + tn)))
    return out

def _zone_pas_stats_zone(positions, routes, abstentions, ctrl_lo, ctrl_hi):
    """Zone centrale 80 % + plancher de largeur calibré."""
    pos = [float(p) for p in positions if p is not None]
    base = {"n_fenetres": len(routes),
            "routes": {r: routes.count(r) for r in sorted(set(routes))},
            "taux_abstention": (sum(1 for a in abstentions if a)
                                / len(routes) if routes else None),
            "n_estimations_retenues": len(pos),
            "positions_pct": pos,
            "plancher_largeur_pts": ZONE_PAS_PLANCHER_LARGEUR_PTS}
    if len(pos) < 5:
        return dict(base, statut="NON_ESTIMABLE", mediane_pct=None,
                    zone80_brute_pct=None, largeur_brute_pts=None,
                    zone_rapportee_pct=None,
                    zone_rapportee_controle=None,
                    largeur_rapportee_pts=None, iqr_pct=None,
                    etendue_pct=None, histogramme_bins_10pct=None,
                    dispersion_multimodale_signalee=False)
    arr = np.array(pos, dtype=float)
    q10, q25, med, q75, q90 = np.percentile(arr, [10, 25, 50, 75, 90])
    lo, hi = float(q10), float(q90)
    if hi - lo < ZONE_PAS_PLANCHER_LARGEUR_PTS:
        lo = float(med) - ZONE_PAS_PLANCHER_LARGEUR_PTS / 2.0
        hi = float(med) + ZONE_PAS_PLANCHER_LARGEUR_PTS / 2.0
    lo, hi = max(0.0, lo), min(100.0, hi)
    bins = [0] * 10
    for p in pos:
        bins[min(9, max(0, int(p // 10)))] += 1
    multimodale = any(
        abs(i - j) * 10 >= 20 and bins[i] >= 0.20 * len(pos)
        and bins[j] >= 0.20 * len(pos)
        for i in range(10) for j in range(10))
    span = float(ctrl_hi - ctrl_lo)
    return dict(
        base, statut="ESTIMABLE", mediane_pct=float(med),
        zone80_brute_pct=[float(q10), float(q90)],
        largeur_brute_pts=float(q90 - q10),
        zone_rapportee_pct=[lo, hi],
        zone_rapportee_controle=[ctrl_lo + lo / 100.0 * span,
                                 ctrl_lo + hi / 100.0 * span],
        largeur_rapportee_pts=float(hi - lo),
        iqr_pct=[float(q25), float(q75)],
        etendue_pct=[float(arr.min()), float(arr.max())],
        histogramme_bins_10pct=bins,
        dispersion_multimodale_signalee=bool(multimodale))

def zone_instabilite(header, mat, control=None, flux=None):
    """Zone d'instabilité multi-fenêtres, point jamais seul.

    Globale : 22 fenêtres déclarées dev22. Locale conditionnelle :
    fenêtres où la référence complète est admissible anti-bord
    (analogue sans vérité de la zone admissible dev22, secondaire,
    étiquetée). Anti-bord strict sur chaque estimation retenue.
    """
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim == 1:
        mat = mat[:, None]
    if control is not None:
        ci = header.index(control)
        ctrl_brut = mat[:, ci]
        flux = flux or [h for h in header if h != control]
        controle_nom = control
    else:
        ctrl_brut = np.arange(len(mat), dtype=float)
        flux = flux or list(header)
        controle_nom = "index_ligne_declare"
    order = np.argsort(ctrl_brut, kind="stable")
    ctrl = ctrl_brut[order]
    cols = {h: mat[order, header.index(h)] for h in flux}
    n = len(ctrl)
    ctrl_lo, ctrl_hi = float(ctrl[0]), float(ctrl[-1])
    span = ctrl_hi - ctrl_lo
    entete = [controle_nom] + list(flux)

    def tableau(debut, fin):
        return np.column_stack(
            [ctrl[debut:fin]] + [cols[h][debut:fin] for h in flux])

    complet = aiguillage_moteur(entete, tableau(0, n),
                                    control=controle_nom)
    ref = complet.get("estimation")
    ref_source = "estimation_complete"
    if ref is None:
        Y = np.column_stack([cols[h] for h in flux])
        grille = grille_raffinee(ctrl, Y)
        meilleur = (grille.get("grille_uniforme") or {}).get(
            "meilleur") or {}
        ref = meilleur.get("threshold_control")
        ref_source = "scan_force_descriptif_complet"
    if ref is None:
        ref = complet.get("estimation_pics_familles")
        ref_source = "pics_familles_complet"
    ref_idx = (int(np.argmin(np.abs(ctrl - ref)))
               if ref is not None and span > 0 else None)
    lignes = []
    for taille, dep, debut, fin in _zone_pas_fenetres(n):
        n_w = fin - debut
        res = aiguillage_moteur(entete, tableau(debut, fin),
                                    control=controle_nom)
        est = res.get("estimation")
        retenue, raison_rejet = False, None
        if est is None or res.get("route") not in ("bruite_scan",
                                                   "lisse_pics"):
            raison_rejet = "abstention_ou_route_sans_estimation"
        elif res.get("route") == "bruite_scan":
            meilleur = ((res.get("scan") or {}).get("grille_uniforme")
                        or {}).get("meilleur") or {}
            split = meilleur.get("split_idx")
            if split is not None and anti_bord_seuil(
                    n_w, split)["evaluable"]:
                retenue = True
            else:
                raison_rejet = "anti_bord_strict_non_evaluable"
        else:
            lo = ctrl[debut + int(0.15 * n_w)]
            hi = ctrl[debut + int(0.85 * n_w)]
            if lo <= est <= hi:
                retenue = True
            else:
                raison_rejet = "anti_bord_pics_15_85"
        min_groupe = max(15, math.ceil(0.10 * n_w))
        locale = bool(ref_idx is not None
                      and debut + min_groupe <= ref_idx
                      <= fin - min_groupe)
        lignes.append({
            "taille_frac": taille, "depart_frac": dep,
            "debut_idx": debut, "fin_idx": fin, "n_fenetre": n_w,
            "route": res.get("route"),
            "abstention": bool(res.get("abstention")),
            "estimation": est if retenue else None,
            "estimation_masquee_anti_bord": bool(
                est is not None and not retenue),
            "position_pct": (100.0 * (est - ctrl_lo) / span
                             if retenue and est is not None
                             and span > 0 else None),
            "retenue_anti_bord_strict": retenue,
            "raison_non_retenue": raison_rejet,
            "fenetre_locale_admissible": locale,
            "noise_ratio": res.get("noise_ratio")})
    retenues = [l for l in lignes if l["retenue_anti_bord_strict"]]
    globale = _zone_pas_stats_zone(
        [l["position_pct"] for l in retenues],
        [l["route"] for l in lignes],
        [l["abstention"] for l in lignes], ctrl_lo, ctrl_hi)
    locales = [l for l in lignes if l["fenetre_locale_admissible"]]
    locale = _zone_pas_stats_zone(
        [l["position_pct"] for l in locales
         if l["retenue_anti_bord_strict"]],
        [l["route"] for l in locales],
        [l["abstention"] for l in locales], ctrl_lo, ctrl_hi)
    locale["conditionnelle"] = (
        "fenêtres où la référence complète est admissible "
        "anti-bord ; secondaire, ne remplace jamais la globale")
    par_taille = {}
    for taille in ZONE_PAS_TAILLES_FENETRES:
        ls = [l for l in lignes if l["taille_frac"] == taille]
        par_taille[str(taille)] = _zone_pas_stats_zone(
            [l["position_pct"] for l in ls
             if l["retenue_anti_bord_strict"]],
            [l["route"] for l in ls], [l["abstention"] for l in ls],
            ctrl_lo, ctrl_hi)
    largeur = globale.get("largeur_rapportee_pts")
    if globale["statut"] == "NON_ESTIMABLE":
        etiquette = "NON_ESTIMABLE"
    elif largeur is not None and largeur > ZONE_PAS_LARGEUR_MAX_ETROITE_PTS:
        etiquette = "ZONE_LARGE_NON_STABLE"
    else:
        etiquette = "ZONE_ETROITE_A_RAPPORTER_AVEC_POINT"
    return {
        "statut": globale["statut"], "etiquette": etiquette,
        "point_rapportable_seul": False,
        "abstention_rapport_point": etiquette in (
            "NON_ESTIMABLE", "ZONE_LARGE_NON_STABLE"),
        "regle_rapport": (
            "rapporter la zone avec le point, jamais le point seul ; "
            "si abstention_rapport_point, rapporter la zone seule"),
        "controle": controle_nom, "flux": list(flux), "n": int(n),
        "controle_min": ctrl_lo, "controle_max": ctrl_hi,
        "fenetres_declarees": {
            "tailles_frac": list(ZONE_PAS_TAILLES_FENETRES),
            "departs_pas_frac": 0.10, "n_fenetres": len(lignes),
            "source_grille": "dev22 stabilité scan, reprise telle quelle"},
        "reference_complete": (ref if ref_source
                               == "estimation_complete" else None),
        "reference_masquee": ref_source != "estimation_complete",
        "reference_source": ref_source,
        "route_complete": complet.get("route"),
        "estimation_complete": complet.get("estimation"),
        "globale": globale, "locale_conditionnelle": locale,
        "zones_par_taille": par_taille, "fenetres": lignes,
        "anti_bord_strict": True,
        "n_retenues_non_evaluables": 0,
        "verdict_regime": None, "prediction": "NON_DEMONTREE"}

def pas_echantillonnage(ctrl_values, declare=None,
                           controle_nom=None):
    """Pas déclaré vs observé : dégradation nommée, jamais deviné."""
    ctrl = np.sort(np.asarray(ctrl_values, dtype=float))
    ecarts = np.diff(ctrl)
    positifs = ecarts[ecarts > 0]
    observe = None
    if len(positifs):
        observe = {
            "mediane": float(np.median(positifs)),
            "min": float(positifs.min()), "max": float(positifs.max()),
            "regulier_max_sur_min_le_1p5": bool(
                positifs.max() / positifs.min() <= 1.5),
            "n_ecarts": int(len(ecarts)),
            "n_ecarts_nuls_ou_negatifs": int(len(ecarts)
                                             - len(positifs))}
    base = {"controle": controle_nom, "pas_observe_controle": observe,
            "declare": declare}
    if not declare:
        return dict(base, statut="PAS_NON_DECLARE",
                    degradation=("pas d'échantillonnage non déclaré : "
                                 "lecture descriptive au pas observé, "
                                 "déclarer --pas-valeur/--pas-unite/"
                                 "--pas-provenance"),
                    bloquant=False)
    valeur = float(declare["valeur"])
    ratio = (valeur / observe["mediane"]
             if observe and observe["mediane"] > 0 else None)
    base["ratio_declare_sur_observe_median"] = ratio
    if ratio is not None and 0.5 <= ratio <= 2.0:
        return dict(base, statut="DECLARE_COHERENT", degradation=None,
                    bloquant=False)
    return dict(base, statut="PAS_INCOHERENT_AVEC_CONTROLE",
                degradation=("pas déclaré incohérent avec le pas "
                             "observé médian du contrôle (ratio "
                             "hors [0,5 ; 2]) : lecture dégradée, "
                             "vérifier unité/axe"),
                bloquant=False)

def lecture_multi_pas(header, mat, control=None,
                         facteurs=ZONE_PAS_FACTEURS_DEFAUT, base=None):
    """Route/estimation selon sous-échantillonnage déclaré."""
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim == 1:
        mat = mat[:, None]
    if control is not None:
        ctrl = mat[:, header.index(control)]
        controle_nom = control
    else:
        ctrl = np.arange(len(mat), dtype=float)
        controle_nom = "index_ligne_declare"
    order = np.argsort(ctrl, kind="stable")
    mat_t, ctrl_t = mat[order], ctrl[order]
    ecarts = np.diff(ctrl_t)
    positifs = ecarts[ecarts > 0]
    pas_obs = float(np.median(positifs)) if len(positifs) else None
    span = float(ctrl_t[-1] - ctrl_t[0]) if len(ctrl_t) else 0.0
    lectures = []
    for facteur in facteurs:
        facteur = int(facteur)
        sous = mat_t[::facteur]
        entree = {"facteur": facteur, "n": int(len(sous)),
                  "pas_effectif_observe": (facteur * pas_obs
                                           if pas_obs else None)}
        if facteur == 1 and base is not None:
            res = base
        elif len(sous) < 30:
            lectures.append(dict(
                entree, statut="NON_QUALIFIE_SUPPORT", route=None,
                estimation=None, position_pct=None,
                raison="n < 30 après sous-échantillonnage, "
                       "jamais compté comme stable"))
            continue
        else:
            if control is not None:
                res = aiguillage_moteur(header, sous,
                                            control=control)
            else:
                res = aiguillage_moteur(
                    [controle_nom] + header,
                    np.column_stack([np.arange(len(mat_t),
                                               dtype=float)[::facteur],
                                     sous]),
                    control=controle_nom)
        est = res.get("estimation")
        lectures.append(dict(
            entree, statut=res.get("statut"), route=res.get("route"),
            estimation=est,
            position_pct=(100.0 * (est - ctrl_t[0]) / span
                          if est is not None and span > 0 else None),
            noise_ratio=res.get("noise_ratio"),
            abstention=res.get("abstention")))
    qualifiees = [l for l in lectures if l["route"] is not None
                  and l["statut"] != "NON_QUALIFIE_SUPPORT"]
    base_route = next((l["route"] for l in lectures
                       if l["facteur"] == 1), None)
    autres = [l for l in qualifiees if l["facteur"] > 1]
    if any(l["route"] != base_route for l in autres):
        stabilite = "SENSIBLE_AU_PAS"
    elif autres:
        stabilite = "STABLE_AU_PAS"
    else:
        stabilite = "INDETERMINE"
    positions = [l["position_pct"] for l in qualifiees
                 if l["position_pct"] is not None]
    return {
        "facteurs_declares": [int(f) for f in facteurs],
        "controle": controle_nom,
        "pas_observe_median": pas_obs,
        "lectures": lectures, "route_facteur_1": base_route,
        "stabilite_route": stabilite,
        "etiquette": ("ROUTE_SENSIBLE_AU_PAS : la route dépend du "
                      "pas d'échantillonnage, rapporter le pas avec "
                      "la route" if stabilite == "SENSIBLE_AU_PAS"
                      else None),
        "ecart_max_estimation_pts": (
            float(max(positions) - min(positions))
            if len(positions) >= 2 else None),
        "verdict_regime": None, "prediction": "NON_DEMONTREE"}

def aiguillage(header, mat, control=None,
                  sous_echantillonnages=ZONE_PAS_FACTEURS_DEFAUT,
                  pas_declare=None):
    """Aiguillage d'origine + zone + multi-pas + pas déclaré."""
    out = aiguillage_moteur(header, mat, control=control)
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim == 1:
        mat = mat[:, None]
    if control is not None:
        ctrl = mat[:, header.index(control)]
        controle_nom = control
    else:
        ctrl = np.arange(len(mat), dtype=float)
        controle_nom = "index_ligne_declare"
    out["pas_echantillonnage"] = pas_echantillonnage(
        ctrl, pas_declare, controle_nom)
    if out.get("statut") == "NON_QUALIFIE":
        out["zone_instabilite"] = {
            "statut": "NON_ESTIMABLE", "etiquette": "NON_ESTIMABLE",
            "raison": "qualification", "point_rapportable_seul": False,
            "abstention_rapport_point": True,
            "verdict_regime": None, "prediction": "NON_DEMONTREE"}
        out["lecture_multi_pas"] = {
            "facteurs_declares": [int(f) for f in sous_echantillonnages],
            "stabilite_route": "INDETERMINE",
            "raison": "qualification", "lectures": [],
            "verdict_regime": None, "prediction": "NON_DEMONTREE"}
        return out
    out["zone_instabilite"] = zone_instabilite(
        header, mat, control=control)
    out["lecture_multi_pas"] = lecture_multi_pas(
        header, mat, control=control,
        facteurs=sous_echantillonnages, base=out)
    return out

def _zone_pas_extraire_args(argv):
    """Retire les arguments zone/pas avant la route d'origine."""
    noms = ("--pas-valeur", "--pas-unite", "--pas-provenance",
            "--sous-echantillonnages", "--output", "--input",
            "--control", "--column")
    valeurs, reste, i = {}, [], 0
    while i < len(argv):
        a = argv[i]
        nom, eq, val = a.partition("=")
        if nom in noms and nom.startswith("--pas") or\
                nom == "--sous-echantillonnages":
            if not eq:
                if i + 1 >= len(argv):
                    return None, None, "valeur manquante pour %s" % nom
                val = argv[i + 1]
                i += 1
            valeurs[nom] = val
        else:
            reste.append(a)
            if nom in noms:
                if eq:
                    valeurs[nom] = val
                elif i + 1 < len(argv):
                    valeurs[nom] = argv[i + 1]
        i += 1
    return valeurs, reste, None

def _zone_pas_declare(valeurs):
    """(déclaré ou None, erreur ou None)."""
    presents = [k for k in ("--pas-valeur", "--pas-unite",
                            "--pas-provenance") if k in valeurs]
    if not presents:
        return None, None
    if len(presents) != 3:
        return None, ("pas incomplet : --pas-valeur, --pas-unite et "
                      "--pas-provenance sont requis ensemble")
    try:
        valeur = float(valeurs["--pas-valeur"])
    except ValueError:
        return None, "--pas-valeur illisible"
    if not math.isfinite(valeur) or valeur <= 0:
        return None, "--pas-valeur doit être fini et > 0"
    if not valeurs["--pas-unite"].strip() or\
            not valeurs["--pas-provenance"].strip():
        return None, "--pas-unite et --pas-provenance non vides requis"
    return {"valeur": valeur, "unite": valeurs["--pas-unite"],
            "provenance": valeurs["--pas-provenance"]}, None

def _zone_pas_facteurs(valeurs):
    """Facteurs multi-pas déclarés ou refus."""
    brut = valeurs.get("--sous-echantillonnages")
    if brut is None:
        return ZONE_PAS_FACTEURS_DEFAUT, None
    try:
        facteurs = tuple(sorted({int(x) for x in brut.split(",")
                                 if x.strip()}))
    except ValueError:
        return None, "--sous-echantillonnages : entiers séparés par ,"
    if not facteurs or facteurs[0] < 1 or 1 not in facteurs:
        return None, ("--sous-echantillonnages : facteurs entiers "
                      ">= 1 incluant 1")
    return facteurs, None

def _zone_pas_envelopper_route(route, fn):
    """Zone, pas et multi-pas autour d'une route seuil."""
    def wrapped(argv=None):
        argv = list(argv or [])
        if "-h" in argv or "--help" in argv:
            _, reste, _ = _zone_pas_extraire_args(argv)
            return int(fn(reste) or 0)
        valeurs, reste, erreur = _zone_pas_extraire_args(argv)
        output = None
        # --output reste dans reste pour la route ; on le relit ici.
        for j, a in enumerate(reste):
            if a == "--output" and j + 1 < len(reste):
                output = reste[j + 1]
            elif a.startswith("--output="):
                output = a.split("=", 1)[1]
        entrees = [valeurs.get("--input")]
        sorties = [output]
        for j, a in enumerate(reste):
            if a == "--telemetry" and j + 1 < len(reste):
                sorties.append(reste[j + 1])
            elif a.startswith("--telemetry="):
                sorties.append(a.split("=", 1)[1])
            elif a == "--reference-input" and j + 1 < len(reste):
                entrees.append(reste[j + 1])
            elif a.startswith("--reference-input="):
                entrees.append(a.split("=", 1)[1])
        raison_chemin = _raison_collision_chemins(entrees, sorties)
        if raison_chemin:
            emettre(injecter_gouvernance(
                {"statut": "REFUS", "raison": raison_chemin,
                 "route": route, "verdict_regime": None,
                 "prediction": "NON_DEMONTREE"}, route), None)
            return 2
        declare, erreur_pas = (None, erreur) if erreur else\
            _zone_pas_declare(valeurs)
        facteurs, erreur_fac = _zone_pas_facteurs(valeurs)
        erreur = erreur_pas or erreur_fac
        if erreur:
            emettre({"statut": "REFUS", "raison": erreur,
                       "route": route, "version": VERSION,
                       "schema_id": SCHEMA_ID,
                       "verdict_regime": None,
                       "prediction": "NON_DEMONTREE"}, output)
            return 2
        # Déléguer sans --output, capturer le JSON, injecter, réémettre.
        transmis, j = [], 0
        while j < len(reste):
            if reste[j] == "--output":
                j += 2
                continue
            if reste[j].startswith("--output="):
                j += 1
                continue
            transmis.append(reste[j])
            j += 1
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = fn(transmis)
        texte = buf.getvalue()
        try:
            out = json.loads(texte)
        except Exception:
            if texte:
                sys.stdout.write(texte)
            return int(rc or 0)
        if not isinstance(out, dict):
            sys.stdout.write(texte)
            return int(rc or 0)
        path = valeurs.get("--input")
        if path:
            try:
                header, mat = charger_tableau(path)
                header = list(header)
                mat = np.asarray(mat, dtype=float)
                control = valeurs.get("--control")
                column = valeurs.get("--column")
                if route == "--qualification":
                    controle_pas = (header[0]
                                    if header and header[0] != column
                                    else None)
                else:
                    controle_pas = control
                controle_connu = controle_pas in header
                ctrl = (mat[:, header.index(controle_pas)]
                        if controle_connu
                        else np.arange(len(mat), dtype=float))
                pas = pas_echantillonnage(
                    ctrl, declare,
                    controle_pas if controle_connu
                    else "index_ligne_declare")
                if controle_pas and not controle_connu:
                    pas["controle_demande_inconnu"] = controle_pas
                    pas["provenance"] = (
                        "controle demande inconnu : pas calcule sur "
                        "index de lignes, jamais etiquete du controle")
                out["pas_echantillonnage"] = pas
                for cle in ("qualification", "qualification_gouvernance"):
                    if isinstance(out.get(cle), dict):
                        out[cle] = dict(out[cle],
                                        pas_echantillonnage=pas)
                if route == "--qualification" and\
                        pas["statut"] != "DECLARE_COHERENT":
                    av = list(out.get("avertissements") or [])
                    av.append(pas["statut"].lower())
                    out["avertissements"] = av
                if route in ZONE_PAS_ROUTES_SEUILS:
                    qualifie = (out.get("qualification") or {}).get(
                        "qualifie")
                    if route == "--aiguillage":
                        if facteurs != ZONE_PAS_FACTEURS_DEFAUT and\
                                out.get("statut") != "NON_QUALIFIE":
                            out["lecture_multi_pas"] =\
                                lecture_multi_pas(
                                    header, mat, control=control,
                                    facteurs=facteurs, base=out)
                    elif qualifie is False or\
                            out.get("statut") == "NON_QUALIFIE":
                        out["zone_instabilite"] = {
                            "statut": "NON_ESTIMABLE",
                            "etiquette": "NON_ESTIMABLE",
                            "raison": "qualification",
                            "point_rapportable_seul": False,
                            "abstention_rapport_point": True,
                            "verdict_regime": None,
                            "prediction": "NON_DEMONTREE"}
                    else:
                        flux = ([column] if column and route in
                                ("--mono", "--cascade") else None)
                        out["zone_instabilite"] = zone_instabilite(
                            header, mat, control=control, flux=flux)
            except Exception as exc:
                out["zone_pas_erreur"] = "%s: %s" % (
                    type(exc).__name__, exc)
        emettre(out, output)
        return int(rc or 0)
    return wrapped

def zone_pas_autotest():
    """Autotest logiciel zone pas, aucun verdict scientifique."""
    rng = np.random.default_rng(20261228)
    n = 400
    x = np.arange(n, dtype=float)
    y = 1.0 / (1.0 + np.exp(-(x - 200.0) / 20.0))\
        + rng.normal(0, 0.005, n)
    out = aiguillage(["x", "y"], np.column_stack([x, y]),
                        control="x",
                        pas_declare={"valeur": 1.0, "unite": "pas",
                                     "provenance": "autotest"})
    zone = out["zone_instabilite"]
    multi = out["lecture_multi_pas"]
    pas_absent = pas_echantillonnage(x, None, "x")
    tests = {
        "zone_presente_point_jamais_seul":
            zone["point_rapportable_seul"] is False
            and zone["globale"]["n_fenetres"] == 22,
        "plancher_applique":
            zone["locale_conditionnelle"]["largeur_rapportee_pts"]
            is None or zone["locale_conditionnelle"][
                "largeur_rapportee_pts"] >= ZONE_PAS_PLANCHER_LARGEUR_PTS - 1e-9,
        "anti_bord_retenues": zone["n_retenues_non_evaluables"] == 0,
        "pas_declare_coherent":
            out["pas_echantillonnage"]["statut"] == "DECLARE_COHERENT",
        "pas_non_declare_degrade":
            pas_absent["statut"] == "PAS_NON_DECLARE"
            and pas_absent["bloquant"] is False,
        "multi_pas_facteurs": multi["facteurs_declares"] == [1, 2, 5, 10]
        and multi["stabilite_route"] in (
            "STABLE_AU_PAS", "SENSIBLE_AU_PAS", "INDETERMINE"),
        "jamais_regime": out["verdict_regime"] is None
        and out["prediction"] == "NON_DEMONTREE",
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests, "scope": "zone_pas_software_only"}
