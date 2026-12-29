# Gardes transversales universelles — 2026-12-29, sur le mot
# de Zackary : trois défauts mesurés deviennent trois gardes
# d'instrument, agnostiques au domaine, cohérentes C1-C8/TLog.
# 1. Rotation : un axe BORD_NON_EVALUABLE n'est jamais
#    primaire ; politique déclarée abstention (défaut) ou
#    suivant éligible déclaré d'avance. Le descriptif bord
#    ne rend jamais éligible.
# 2. Baseline simple déclarée obligatoire : aucun score
#    rapporté seul ; gain hors échantillon contre baseline,
#    directions apprises sur calibration seulement.
# 3. Qualification transversale avant mesure : groupe/sujet
#    déclaré, fuite de groupe entre blocs refusée, nul par
#    permutation des étiquettes intra-groupe (composition de
#    chaque groupe préservée) ou abstention nommée sans p.
# Qualification avant classes, familles un vote (rotation),
# aucun domaine codé, aucune référence figée, verdict
# régime toujours None, prédiction NON_DEMONTREE. Lien
# théorie : C7 nulls qualifie la lecture ; C1-C6 ne sont
# ni moyennées ni transformées en chaîne par ces gardes ;
# aucun lien démontré référence 4 ni T_log loi.

GARDES_POLITIQUES_PRIMAIRE = ("abstention", "suivant")


def selection_primaire_rotation(par_controle,
                                politique="abstention"):
    """Primaire de rotation sous garde anti-bord stricte.

    Classement par maxsep décroissant (loupe familles, un
    vote par famille, fourni par l'appelant). Éligible =
    anti_bord.evaluable vrai et maxsep fini. Un axe bord
    n'est jamais primaire, même en descriptif bord.
    politique abstention : si le premier du classement est
    bord, aucun primaire. politique suivant : premier
    éligible du classement, axes bord écartés nommés.
    """
    if politique not in GARDES_POLITIQUES_PRIMAIRE:
        raise ValueError(
            "politique primaire inconnue : %r (abstention|suivant)"
            % (politique,))
    classement = []
    for nom, row in (par_controle or {}).items():
        ms = row.get("maxsep")
        fini = isinstance(ms, (int, float)) and math.isfinite(ms)
        ab = row.get("anti_bord") or {}
        classement.append({
            "controle": nom,
            "maxsep": float(ms) if fini else None,
            "evaluable": bool(ab.get("evaluable")),
            "statut_anti_bord": ab.get("statut"),
            "eligible_primaire": bool(fini and ab.get("evaluable")),
        })
    classement.sort(
        key=lambda r: (r["maxsep"] is None,
                       -(r["maxsep"] or 0.0), r["controle"]))
    bord_ecartes = [r["controle"] for r in classement
                    if not r["eligible_primaire"]]
    base = {
        "politique_declaree": politique,
        "loupe": "rotations_familles, un vote par famille",
        "classement_maxsep": classement,
        "axes_non_eligibles": bord_ecartes,
        "regle": ("un axe BORD_NON_EVALUABLE n'est jamais "
                  "primaire ; descriptif bord ne rend pas "
                  "éligible"),
        "verdict_regime": None,
        "prediction": "NON_DEMONTREE",
    }
    if not classement:
        base.update({"statut": "ABSTENTION_AUCUN_AXE",
                     "primaire": None})
        return base
    premier = classement[0]
    if premier["eligible_primaire"]:
        base.update({"statut": "PRIMAIRE_EVALUABLE",
                     "primaire": premier["controle"],
                     "maxsep_primaire": premier["maxsep"]})
        return base
    if politique == "abstention":
        base.update({
            "statut": "ABSTENTION_PREMIER_BORD",
            "primaire": None,
            "premier_classe_non_eligible": premier["controle"],
            "raison": ("premier au classement non évaluable "
                       "(bord) ; politique abstention "
                       "déclarée, aucun suivant substitué")})
        return base
    for row in classement:
        if row["eligible_primaire"]:
            base.update({
                "statut": "PRIMAIRE_SUIVANT_EVALUABLE",
                "primaire": row["controle"],
                "maxsep_primaire": row["maxsep"],
                "raison": ("axes bord écartés nommés, suivant "
                           "éligible déclaré d'avance")})
            return base
    base.update({"statut": "ABSTENTION_AUCUN_EVALUABLE",
                 "primaire": None,
                 "raison": "aucun axe évaluable au classement"})
    return base


def _gardes_auc(y, s):
    """AUC Mann-Whitney, égalités au rang moyen."""
    y = np.asarray(y, dtype=float)
    s = np.asarray(s, dtype=float)
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    ordre = np.argsort(np.concatenate([pos, neg]),
                       kind="mergesort")
    vals = np.concatenate([pos, neg])[ordre]
    rangs = np.empty(len(vals), dtype=float)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[j + 1] == vals[i]:
            j += 1
        rangs[i:j + 1] = 0.5 * (i + j) + 1.0
        i = j + 1
    rang_pos = float(np.sum(rangs[ordre < len(pos)]))
    return float((rang_pos - len(pos) * (len(pos) + 1) / 2.0)
                 / (len(pos) * len(neg)))


def _gardes_direction(y_cal, s_cal):
    auc = _gardes_auc(y_cal, s_cal)
    if auc is None:
        return None, None
    return (1 if auc >= 0.5 else -1), auc


def evaluation_gardee(header, mat, score=None, baseline=None,
                      label=None, groupe=None, bloc=None,
                      gain_min=0.03, n_null=199, seed=0,
                      explicite=False, input_sha256=None):
    """Score jamais seul : baseline déclarée, gain dehors.

    Colonnes numériques déclarées : score, baseline simple,
    label 0/1, bloc 0 calibration / 1 hors échantillon,
    groupe optionnel (id numérique de groupe/sujet).
    Directions apprises sur calibration seulement. Gain =
    AUC score - AUC baseline hors échantillon, comparé au
    gain_min déclaré (convention de l'appelant, pas une
    constante physique). Qualification transversale avant
    mesure : groupe à cheval sur les blocs = fuite refusée ;
    sans groupe, ou moins de 3 groupes hors échantillon à
    deux classes, abstention de p nommée. Nul : permutation
    des étiquettes intra-groupe hors échantillon, statistique
    = moyenne par groupe de (AUC score - AUC baseline),
    groupes à deux classes seulement, jamais moyennée entre
    classes C1-C8 (ceci est une évaluation, pas une classe).
    """
    base = {"mode": "evaluation_gardee_opt_in",
            "verdict_regime": None,
            "prediction": "NON_DEMONTREE",
            "conclusion_clinique": None,
            "lecture": ("évaluation descriptive gardée, "
                        "jamais verdict régime ni diagnostic"),
            "input_sha256": input_sha256,
            "lien_theorie": (
                "C7 nulls qualifie la lecture transversale ; "
                "qualification avant classes ; aucun lien "
                "démontré référence 4 ni T_log loi")}
    if not explicite:
        base.update({"statut": "REFUSE_SANS_OPTIN",
                     "raison": "--enable-evaluation-gardee "
                               "requis, jamais automatique"})
        return base
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim != 2 or mat.shape[1] != len(header):
        base.update({"statut": "REFUSE_TABLEAU",
                     "raison": "matrice 2D alignée requise"})
        return base
    # Garde 2 : baseline obligatoire, nommée, distincte.
    if not baseline:
        base.update({"statut": "REFUSE_BASELINE_ABSENTE",
                     "raison": ("baseline simple déclarée "
                                "obligatoire : aucun score "
                                "rapporté seul")})
        return base
    for nom, role in ((score, "score"), (baseline, "baseline"),
                      (label, "label"), (bloc, "bloc")):
        if not nom or nom not in header:
            base.update({"statut": "REFUSE_COLONNE",
                         "raison": "%s déclaré absent : %r"
                                   % (role, nom)})
            return base
    if len({score, baseline, label, bloc}) != 4:
        base.update({"statut": "REFUSE_COLONNES_CONFONDUES",
                     "raison": ("score, baseline, label et "
                                "bloc doivent être distincts")})
        return base
    if groupe is not None and groupe not in header:
        base.update({"statut": "REFUSE_COLONNE",
                     "raison": "groupe déclaré absent : %r"
                               % (groupe,)})
        return base
    if groupe in (score, baseline, label, bloc):
        base.update({"statut": "REFUSE_COLONNES_CONFONDUES",
                     "raison": "groupe confondu avec un rôle"})
        return base
    try:
        gain_min = float(gain_min)
        n_null = int(n_null)
        seed = int(seed)
    except (TypeError, ValueError):
        base.update({"statut": "REFUSE_PARAMETRE",
                     "raison": "gain_min, n_null, seed numériques"})
        return base
    if not math.isfinite(gain_min) or not -1.0 <= gain_min <= 1.0:
        base.update({"statut": "REFUSE_PARAMETRE",
                     "raison": "gain_min fini dans [-1, 1] requis"})
        return base
    if n_null < 0 or n_null > 9999 or seed < 0:
        base.update({"statut": "REFUSE_PARAMETRE",
                     "raison": "n_null dans [0, 9999], seed >= 0"})
        return base
    col = {h: mat[:, header.index(h)] for h in header}
    for nom in (score, baseline, label, bloc) + (
            (groupe,) if groupe else ()):
        if not np.all(np.isfinite(col[nom])):
            base.update({"statut": "REFUSE_NON_FINIS",
                         "raison": "colonne %s non finie, "
                                   "jamais compactée" % nom})
            return base
    y, b = col[label], col[bloc]
    if not set(np.unique(y)) <= {0.0, 1.0}:
        base.update({"statut": "REFUSE_LABEL",
                     "raison": "label binaire 0/1 requis"})
        return base
    if not set(np.unique(b)) <= {0.0, 1.0}:
        base.update({"statut": "REFUSE_BLOC",
                     "raison": ("bloc 0 calibration / 1 hors "
                                "échantillon requis, découpage "
                                "déclaré par l'appelant")})
        return base
    cal, held = b == 0, b == 1
    # Qualification transversale AVANT toute mesure de gain.
    qualif = {"avant_mesure": True,
              "n_calibration": int(np.sum(cal)),
              "n_hors_echantillon": int(np.sum(held)),
              "positifs_calibration": int(np.sum(y[cal] == 1)),
              "positifs_hors_echantillon":
                  int(np.sum(y[held] == 1)),
              "groupe_declare": groupe,
              "baseline_declaree": baseline}
    if (qualif["n_calibration"] < 20
            or qualif["n_hors_echantillon"] < 20
            or qualif["positifs_calibration"] in
            (0, qualif["n_calibration"])
            or qualif["positifs_hors_echantillon"] in
            (0, qualif["n_hors_echantillon"])):
        base.update({"statut": "REFUSE_SUPPORT",
                     "qualification_transversale": qualif,
                     "raison": ("au moins 20 lignes et deux "
                                "classes par bloc requis")})
        return base
    groupes_held = []
    if groupe:
        g = col[groupe]
        g_cal = set(np.unique(g[cal]).tolist())
        g_held = set(np.unique(g[held]).tolist())
        qualif["n_groupes_calibration"] = len(g_cal)
        qualif["n_groupes_hors_echantillon"] = len(g_held)
        qualif["groupes_a_cheval"] = sorted(g_cal & g_held)
        if g_cal & g_held:
            base.update({
                "statut": "REFUSE_FUITE_GROUPE",
                "qualification_transversale": qualif,
                "raison": ("groupe présent en calibration et "
                           "hors échantillon : fuite, refus "
                           "avant mesure")})
            return base
        for gv in sorted(g_held):
            m = held & (g == gv)
            if 0 < np.sum(y[m] == 1) < np.sum(m):
                groupes_held.append(gv)
        qualif["groupes_hors_echantillon_deux_classes"] = \
            len(groupes_held)
    # Directions sur calibration seulement, puis gain dehors.
    dir_s, auc_s_cal = _gardes_direction(y[cal], col[score][cal])
    dir_b, auc_b_cal = _gardes_direction(
        y[cal], col[baseline][cal])
    s_held = dir_s * col[score][held]
    b_held = dir_b * col[baseline][held]
    auc_s = _gardes_auc(y[held], s_held)
    auc_b = _gardes_auc(y[held], b_held)
    gain = float(auc_s - auc_b)
    # Garde 3 : nul intra-groupe ou abstention nommée.
    nul = {"type": "permutation_etiquettes_intra_groupe",
           "n_null": n_null, "p_gain_par_groupe": None}
    if not groupe:
        nul["statut"] = "ABSTENTION_SANS_GROUPE"
        nul["raison"] = ("groupe/sujet non déclaré : aucun p, "
                         "lignes possiblement corrélées")
    elif len(groupes_held) < 3:
        nul["statut"] = "ABSTENTION_GROUPES_INSUFFISANTS"
        nul["raison"] = ("moins de 3 groupes hors échantillon "
                         "à deux classes : aucun p")
    elif n_null == 0:
        nul["statut"] = "ABSTENTION_N_NULL_ZERO"
        nul["raison"] = "n_null=0 déclaré : aucun p calculé"
    else:
        g = col[groupe]

        def stat(yv):
            vals = []
            for gv in groupes_held:
                m = held & (g == gv)
                a_s = _gardes_auc(yv[m], dir_s * col[score][m])
                a_b = _gardes_auc(
                    yv[m], dir_b * col[baseline][m])
                vals.append(a_s - a_b)
            return float(np.mean(vals))

        observe = stat(y)
        rng = np.random.default_rng(seed)
        depasse = 0
        for _ in range(n_null):
            y_perm = y.copy()
            for gv in groupes_held:
                m = np.where(held & (g == gv))[0]
                y_perm[m] = rng.permutation(y[m])
            if stat(y_perm) >= observe:
                depasse += 1
        nul.update({
            "statut": "NUL_INTRA_GROUPE_CALCULE",
            "statistique": ("moyenne par groupe de "
                            "AUC score - AUC baseline, "
                            "hors échantillon"),
            "gain_moyen_par_groupe": observe,
            "p_gain_par_groupe":
                float((1 + depasse) / (1 + n_null)),
            "composition_groupes_preservee": True,
            "portee": ("conditionnel à la composition de "
                       "chaque groupe ; ne prouve ni régime "
                       "ni causalité")})
    base.update({
        "statut": ("GAIN_HORS_ECHANTILLON_TENU"
                   if gain > gain_min else
                   "PAS_DE_GAIN_HORS_ECHANTILLON"),
        "qualification_transversale": qualif,
        "colonnes": {"score": score, "baseline": baseline,
                     "label": label, "bloc": bloc,
                     "groupe": groupe},
        "directions_apprises_calibration": {
            "score": dir_s, "baseline": dir_b,
            "auc_calibration_score": auc_s_cal,
            "auc_calibration_baseline": auc_b_cal},
        "hors_echantillon": {
            "auc_score": auc_s, "auc_baseline": auc_b,
            "gain_auc": gain, "gain_min_declare": gain_min,
            "gain_min_provenance": (
                "seuil déclaré par l'appelant, convention "
                "d'évaluation, pas constante physique"),
            "score_jamais_seul": True},
        "nul_transversal": nul,
        "limites": ("gain descriptif hors échantillon sous "
                    "découpage et baseline déclarés ; "
                    "indépendance des blocs déclarée, non "
                    "prouvée par le code")})
    return base


def route_evaluation_gardee(argv=None):
    """Route opt-in --evaluation-gardee, gardes 2 et 3."""
    ap = argparse.ArgumentParser(
        description="Évaluation gardée : baseline simple "
                    "déclarée obligatoire, gain hors "
                    "échantillon, qualification groupe et "
                    "nul intra-groupe ou abstention",
        allow_abbrev=False)
    ap.add_argument("--input", required=True)
    ap.add_argument("--score", required=True)
    ap.add_argument("--baseline")
    ap.add_argument("--label", required=True)
    ap.add_argument("--groupe")
    ap.add_argument("--bloc", required=True)
    ap.add_argument("--gain-min", type=float, default=0.03)
    ap.add_argument("--n-null", type=int, default=199)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--output")
    ap.add_argument("--enable-evaluation-gardee",
                    action="store_true")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    input_sha = hashlib.sha256(
        pathlib.Path(q.input).read_bytes()).hexdigest()
    out = evaluation_gardee(
        header, mat, score=q.score, baseline=q.baseline,
        label=q.label, groupe=q.groupe, bloc=q.bloc,
        gain_min=q.gain_min, n_null=q.n_null, seed=q.seed,
        explicite=bool(q.enable_evaluation_gardee),
        input_sha256=input_sha)
    out["source"] = q.input
    out["provenance"] = (
        "fichier fourni par l'appelant ; rôles des colonnes, "
        "baseline, découpage et groupe déclarés par "
        "l'appelant ; aucune donnée embarquée")
    emettre(out, q.output)
    return 2 if str(out.get("statut", "")).startswith(
        "REFUSE") else 0


def gardes_transversal_autotest():
    """Autotest logiciel des trois gardes, aucune science."""
    par = {
        "axe_bord": {"maxsep": 3.2, "anti_bord": {
            "evaluable": False,
            "statut": "BORD_NON_EVALUABLE"}},
        "axe_central": {"maxsep": 1.6, "anti_bord": {
            "evaluable": True, "statut": "EVALUABLE"}},
        "axe_faible": {"maxsep": 0.4, "anti_bord": {
            "evaluable": True, "statut": "EVALUABLE"}},
    }
    abst = selection_primaire_rotation(par, "abstention")
    suiv = selection_primaire_rotation(par, "suivant")
    rng = np.random.default_rng(20261229)
    rows = []
    for bloc_v in (0, 1):
        for gv in range(10):
            groupe_id = bloc_v * 100 + gv
            effet = rng.normal(0, 0.5)
            for _ in range(20):
                yv = int(rng.random() < 0.35)
                rows.append([
                    yv * 1.2 + effet + rng.normal(0, 1),
                    yv * 0.3 + rng.normal(0, 1),
                    float(yv), float(groupe_id),
                    float(bloc_v)])
    header = ["score", "base", "y", "groupe", "bloc"]
    mat = np.asarray(rows, dtype=float)
    ok = evaluation_gardee(
        header, mat, score="score", baseline="base",
        label="y", groupe="groupe", bloc="bloc",
        n_null=49, seed=7, explicite=True)
    sans_base = evaluation_gardee(
        header, mat, score="score", baseline=None,
        label="y", groupe="groupe", bloc="bloc",
        explicite=True)
    sans_groupe = evaluation_gardee(
        header, mat, score="score", baseline="base",
        label="y", groupe=None, bloc="bloc",
        explicite=True)
    mat_fuite = mat.copy()
    mat_fuite[mat_fuite[:, 4] == 1, 3] = 0.0
    fuite = evaluation_gardee(
        header, mat_fuite, score="score", baseline="base",
        label="y", groupe="groupe", bloc="bloc",
        explicite=True)
    sans_optin = evaluation_gardee(
        header, mat, score="score", baseline="base",
        label="y", groupe="groupe", bloc="bloc",
        explicite=False)
    tests = {
        "bord_jamais_primaire_abstention": (
            abst["primaire"] is None
            and abst["statut"] == "ABSTENTION_PREMIER_BORD"),
        "bord_jamais_primaire_suivant": (
            suiv["primaire"] == "axe_central"
            and "axe_bord" in suiv["axes_non_eligibles"]),
        "baseline_obligatoire": (
            sans_base["statut"] == "REFUSE_BASELINE_ABSENTE"),
        "gain_avec_baseline_cote_a_cote": (
            ok["hors_echantillon"]["score_jamais_seul"] is True
            and ok["hors_echantillon"]["auc_baseline"]
            is not None
            and ok["hors_echantillon"]["gain_auc"] > 0),
        "nul_intra_groupe_calcule": (
            ok["nul_transversal"]["statut"]
            == "NUL_INTRA_GROUPE_CALCULE"
            and ok["nul_transversal"]["p_gain_par_groupe"]
            is not None),
        "sans_groupe_abstention_p": (
            sans_groupe["nul_transversal"]["statut"]
            == "ABSTENTION_SANS_GROUPE"
            and sans_groupe["nul_transversal"]
            ["p_gain_par_groupe"] is None),
        "fuite_groupe_refusee": (
            fuite["statut"] == "REFUSE_FUITE_GROUPE"),
        "sans_optin_refuse": (
            sans_optin["statut"] == "REFUSE_SANS_OPTIN"),
        "verrous": (ok["verdict_regime"] is None
                    and ok["prediction"] == "NON_DEMONTREE"),
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()),
            "total": len(tests), "checks": tests,
            "scope": "gardes_transversal_logiciel_seulement"}
