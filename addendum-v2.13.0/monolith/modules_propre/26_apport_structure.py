# Apport de structure au-delà d'une baseline — 2026-12-29,
# sur le mot de Zackary : construction confirmée sous
# protocole gelé sur un second domaine à groupes réservés
# nombreux, intégrée opt-in seulement, agnostique.
# Baseline simple déclarée par l'appelant (jamais choisie
# par le code), traits de structure déclarés, directions
# et standardisations apprises sur calibration seulement,
# score structure = moyenne des z dirigés (familles non
# moyennées en verdict : ceci est une évaluation, pas une
# classe C1-C8), résidu = structure résidualisée
# linéairement sur la baseline en calibration. Modèle A
# logistique baseline seule, modèle B baseline + résidu,
# modèle C secondaire baseline + traits (jamais une
# porte). Gain = AUC réservée B - AUC réservée A, comparé
# au gain_min déclaré. Qualification avant mesure :
# groupe obligatoire, fuite de groupe entre blocs refusée.
# Aucun domaine codé, aucune référence figée, verdict
# régime toujours None, prédiction NON_DEMONTREE, aucune
# conclusion clinique. Lien théorie : C7 nulls et
# qualification qualifient la lecture ; aucun lien
# démontré référence 4 ni T_log loi.


def _apport_logistique(X, y, lam=1.0):
    """Logistique L2 (intercept non pénalisé), Newton amorti."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    Xd = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(Xd.shape[1])
    pen = np.ones(Xd.shape[1])
    pen[0] = 0.0

    def objectif(wv):
        z = Xd @ wv
        return float(np.sum(np.logaddexp(0, z) - y * z)
                     + 0.5 * lam * np.sum(pen * wv ** 2))

    obj = objectif(w)
    iterations = 0
    for it in range(100):
        iterations = it + 1
        z = Xd @ w
        p = 1.0 / (1.0 + np.exp(-z))
        grad = Xd.T @ (p - y) + lam * pen * w
        hess = (Xd.T * (p * (1.0 - p))) @ Xd + lam * np.diag(pen)
        try:
            step = np.linalg.solve(hess, grad)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(hess, grad, rcond=None)[0]
        t = 1.0
        while t > 1e-12:
            wn = w - t * step
            on = objectif(wn)
            if on <= obj:
                break
            t /= 2.0
        delta = float(np.max(np.abs(wn - w)))
        w, obj = wn, on
        if delta < 1e-10:
            break
    z = Xd @ w
    p = 1.0 / (1.0 + np.exp(-z))
    grad = Xd.T @ (p - y) + lam * pen * w
    return w, {"iterations": iterations, "objectif": obj,
               "norme_gradient_max": float(np.max(np.abs(grad)))}


def _apport_predict(X, w):
    X = np.asarray(X, dtype=float)
    return np.column_stack([np.ones(len(X)), X]) @ w


def apport_structure(header, mat, baseline=None, traits=None,
                     label=None, groupe=None, bloc=None,
                     gain_min=0.03, l2=1.0, explicite=False,
                     input_sha256=None):
    """Gain hors échantillon d'un résidu de structure.

    Colonnes numériques déclarées : baseline simple, traits
    de structure (>= 2, distincts), label 0/1, bloc 0
    calibration / 1 réservé, groupe obligatoire (id
    numérique). Tout est appris sur calibration seulement.
    Refus nommés sans opt-in, sans baseline, sans traits,
    sans groupe, ou en cas de fuite de groupe.
    """
    base = {"mode": "apport_structure_opt_in",
            "verdict_regime": None,
            "prediction": "NON_DEMONTREE",
            "conclusion_clinique": None,
            "lecture": ("évaluation descriptive gardée, "
                        "jamais verdict régime ni diagnostic"),
            "input_sha256": input_sha256,
            "lien_theorie": (
                "qualification avant classes ; C7 nulls "
                "qualifie la lecture ; aucun lien démontré "
                "référence 4 ni T_log loi")}
    if not explicite:
        base.update({"statut": "REFUSE_SANS_OPTIN",
                     "raison": "--enable-apport-structure "
                               "requis, jamais automatique"})
        return base
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim != 2 or mat.shape[1] != len(header):
        base.update({"statut": "REFUSE_TABLEAU",
                     "raison": "matrice 2D alignée requise"})
        return base
    if not baseline:
        base.update({"statut": "REFUSE_BASELINE_ABSENTE",
                     "raison": ("baseline simple déclarée "
                                "obligatoire : aucun score "
                                "rapporté seul")})
        return base
    traits = [t.strip() for t in (traits or []) if t.strip()]
    if len(traits) < 2 or len(set(traits)) != len(traits):
        base.update({"statut": "REFUSE_TRAITS",
                     "raison": "au moins deux traits de "
                               "structure distincts déclarés"})
        return base
    if not groupe:
        base.update({"statut": "REFUSE_GROUPE_ABSENT",
                     "raison": ("groupe/sujet déclaré "
                                "obligatoire avant mesure")})
        return base
    roles = {"baseline": baseline, "label": label,
             "groupe": groupe, "bloc": bloc}
    if any(not v for v in roles.values()):
        base.update({"statut": "REFUSE_ROLE_ABSENT",
                     "raison": "label et bloc déclarés requis"})
        return base
    noms = [baseline, label, groupe, bloc] + traits
    if len(set(noms)) != len(noms):
        base.update({"statut": "REFUSE_COLONNES_CONFONDUES",
                     "raison": "rôles et traits distincts requis"})
        return base
    manquantes = [n for n in noms if n not in header]
    if manquantes:
        base.update({"statut": "REFUSE_COLONNE_ABSENTE",
                     "raison": "colonnes absentes : %s"
                               % ", ".join(manquantes)})
        return base
    idx = {n: header.index(n) for n in noms}
    cols = {n: mat[:, idx[n]] for n in noms}
    if not all(np.isfinite(cols[n]).all() for n in noms):
        base.update({"statut": "REFUSE_NON_FINI",
                     "raison": "valeurs finies requises"})
        return base
    y = cols[label]
    bloc_v = cols[bloc]
    if not set(np.unique(y)) <= {0.0, 1.0}:
        base.update({"statut": "REFUSE_LABEL",
                     "raison": "label 0/1 requis"})
        return base
    if not set(np.unique(bloc_v)) <= {0.0, 1.0}:
        base.update({"statut": "REFUSE_BLOC",
                     "raison": "bloc 0 calibration / 1 réservé"})
        return base
    cal = bloc_v == 0
    res = bloc_v == 1
    if cal.sum() < 20 or res.sum() < 20:
        base.update({"statut": "REFUSE_EFFECTIF",
                     "raison": "au moins 20 lignes par bloc"})
        return base
    for nom, m in (("calibration", cal), ("reserve", res)):
        if len(np.unique(y[m])) < 2:
            base.update({"statut": "REFUSE_CLASSE_UNIQUE",
                         "raison": "deux classes requises "
                                   "dans le bloc " + nom})
            return base
    g_cal = set(cols[groupe][cal].tolist())
    g_res = set(cols[groupe][res].tolist())
    if g_cal & g_res:
        base.update({"statut": "REFUSE_FUITE_GROUPE",
                     "raison": ("groupe présent dans les deux "
                                "blocs : fuite refusée"),
                     "groupes_en_fuite": sorted(g_cal & g_res)[:20]})
        return base
    if not (np.isfinite(gain_min) and gain_min >= 0):
        base.update({"statut": "REFUSE_GAIN_MIN",
                     "raison": "gain-min fini >= 0 requis"})
        return base
    if not (np.isfinite(l2) and l2 > 0):
        base.update({"statut": "REFUSE_L2",
                     "raison": "l2 fini > 0 requis"})
        return base
    directions = {}
    mus = {}
    sds = {}
    auc_traits_cal = {}
    for t in traits:
        v = cols[t][cal]
        a = _gardes_auc(y[cal], v)
        auc_traits_cal[t] = a
        directions[t] = 1 if (a is not None and a >= 0.5) else -1
        mus[t] = float(v.mean())
        sds[t] = float(v.std())
        if sds[t] == 0:
            base.update({"statut": "REFUSE_TRAIT_CONSTANT",
                         "raison": "trait constant en "
                                   "calibration : " + t})
            return base
    structure = np.mean(
        [directions[t] * (cols[t] - mus[t]) / sds[t]
         for t in traits], axis=0)
    base_cal = cols[baseline][cal]
    if float(base_cal.std()) == 0:
        base.update({"statut": "REFUSE_BASELINE_CONSTANTE",
                     "raison": "baseline constante en calibration"})
        return base
    coef, *_ = np.linalg.lstsq(
        np.column_stack([np.ones(int(cal.sum())), base_cal]),
        structure[cal], rcond=None)
    a_ols, b_ols = float(coef[0]), float(coef[1])
    residu = structure - (a_ols + b_ols * cols[baseline])

    def zcal(v):
        mu = float(v[cal].mean())
        sd = float(v[cal].std())
        return (v - mu) / sd, mu, sd

    z_base, mu_b, sd_b = zcal(cols[baseline])
    if float(residu[cal].std()) == 0:
        base.update({"statut": "REFUSE_RESIDU_CONSTANT",
                     "raison": "résidu constant en calibration"})
        return base
    z_res, mu_r, sd_r = zcal(residu)
    z_traits = {t: (cols[t] - mus[t]) / sds[t] for t in traits}
    designs = {
        "A_baseline_seule": np.column_stack([z_base]),
        "B_baseline_plus_residu": np.column_stack([z_base, z_res]),
        "C_baseline_plus_traits": np.column_stack(
            [z_base] + [z_traits[t] for t in traits]),
    }
    dir_base = 1 if (_gardes_auc(y[cal], base_cal) or 0) >= 0.5 else -1
    modeles = {}
    scores = {}
    for nom, X in designs.items():
        w, info = _apport_logistique(X[cal], y[cal], lam=float(l2))
        scores[nom] = _apport_predict(X, w)
        modeles[nom] = {"coefficients": [float(v) for v in w],
                        **info}

    def aucs(m):
        out = {}
        for nom in designs:
            out["auc_" + nom] = _gardes_auc(y[m], scores[nom][m])
        out["auc_baseline_dirigee"] = _gardes_auc(
            y[m], dir_base * cols[baseline][m])
        out["auc_structure"] = _gardes_auc(y[m], structure[m])
        out["auc_residu"] = _gardes_auc(y[m], residu[m])
        out["gain_B_moins_A"] = (
            out["auc_B_baseline_plus_residu"]
            - out["auc_A_baseline_seule"])
        out["gain_C_moins_A"] = (
            out["auc_C_baseline_plus_traits"]
            - out["auc_A_baseline_seule"])
        return out

    auc_cal = aucs(cal)
    auc_res = aucs(res)
    gain = auc_res["gain_B_moins_A"]
    base.update({
        "statut": ("GAIN_HORS_ECHANTILLON_TENU"
                   if gain > gain_min else
                   "PAS_DE_GAIN_HORS_ECHANTILLON"),
        "colonnes": {"baseline": baseline, "traits": traits,
                     "label": label, "groupe": groupe,
                     "bloc": bloc},
        "effectifs": {
            "calibration": {"n": int(cal.sum()),
                            "groupes": len(g_cal),
                            "positifs": int(y[cal].sum())},
            "reserve": {"n": int(res.sum()),
                        "groupes": len(g_res),
                        "positifs": int(y[res].sum())}},
        "construction": {
            "directions_traits_calibration": directions,
            "auc_traits_calibration": auc_traits_cal,
            "moyennes_calibration": mus,
            "ecarts_types_calibration": sds,
            "residualisation_ols": {"a": a_ols, "b": b_ols},
            "direction_baseline": dir_base,
            "z_baseline": {"mu": mu_b, "sd": sd_b},
            "z_residu": {"mu": mu_r, "sd": sd_r},
            "l2": float(l2),
            "regle": ("tout appris sur calibration "
                      "seulement ; réservé jamais vu")},
        "modeles": modeles,
        "auc_calibration": auc_cal,
        "auc_reserve": auc_res,
        "hors_echantillon": {
            "gain_auc_B_moins_A": gain,
            "gain_min_declare": float(gain_min),
            "gain_min_provenance": (
                "seuil déclaré par l'appelant, convention "
                "d'évaluation, pas constante physique"),
            "score_jamais_seul": True,
            "modele_C_secondaire_jamais_porte": True},
        "limites": ("gain descriptif hors échantillon sous "
                    "baseline, traits, découpage et groupe "
                    "déclarés ; ne démontre ni régime, ni "
                    "causalité, ni généralisation hors du "
                    "périmètre mesuré")})
    return base


def route_apport_structure(argv=None):
    """Route opt-in --apport-structure, gain gardé."""
    ap = argparse.ArgumentParser(
        description="Apport de structure : baseline déclarée "
                    "obligatoire, résidu de structure appris "
                    "en calibration, gain hors échantillon, "
                    "groupe obligatoire, jamais verdict",
        allow_abbrev=False)
    ap.add_argument("--input", required=True)
    ap.add_argument("--baseline")
    ap.add_argument("--traits")
    ap.add_argument("--label", required=True)
    ap.add_argument("--groupe")
    ap.add_argument("--bloc", required=True)
    ap.add_argument("--gain-min", type=float, default=0.03)
    ap.add_argument("--l2", type=float, default=1.0)
    ap.add_argument("--output")
    ap.add_argument("--enable-apport-structure",
                    action="store_true")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    input_sha = hashlib.sha256(
        pathlib.Path(q.input).read_bytes()).hexdigest()
    out = apport_structure(
        header, mat, baseline=q.baseline,
        traits=(q.traits.split(",") if q.traits else []),
        label=q.label, groupe=q.groupe, bloc=q.bloc,
        gain_min=q.gain_min, l2=q.l2,
        explicite=bool(q.enable_apport_structure),
        input_sha256=input_sha)
    out["source"] = q.input
    out["provenance"] = (
        "fichier fourni par l'appelant ; rôles des colonnes, "
        "baseline, traits, découpage et groupe déclarés par "
        "l'appelant ; aucune donnée embarquée")
    emettre(out, q.output)
    return 2 if str(out.get("statut", "")).startswith(
        "REFUSE") else 0


def apport_structure_autotest():
    """Autotest logiciel apport structure, aucune science."""
    rng = np.random.default_rng(20261229)
    rows = []
    for bloc_v in (0, 1):
        for gv in range(30):
            groupe_id = bloc_v * 1000 + gv
            for _ in range(10):
                yv = int(rng.random() < 0.5)
                amp = rng.normal(0, 1) + 0.3 * yv
                t1 = rng.normal(0, 1) + 1.2 * yv + 0.4 * amp
                t2 = rng.normal(0, 1) - 1.0 * yv + 0.4 * amp
                rows.append([amp, t1, t2, float(yv),
                             float(groupe_id), float(bloc_v)])
    header = ["amp", "t1", "t2", "y", "groupe", "bloc"]
    mat = np.asarray(rows, dtype=float)
    ok = apport_structure(
        header, mat, baseline="amp", traits=["t1", "t2"],
        label="y", groupe="groupe", bloc="bloc",
        explicite=True)
    # Amplitude seule : traits sans signal, gain faible.
    mat_amp = mat.copy()
    mat_amp[:, 1] = rng.normal(0, 1, len(mat))
    mat_amp[:, 2] = rng.normal(0, 1, len(mat))
    amp_seule = apport_structure(
        header, mat_amp, baseline="amp", traits=["t1", "t2"],
        label="y", groupe="groupe", bloc="bloc",
        explicite=True)
    sans_optin = apport_structure(
        header, mat, baseline="amp", traits=["t1", "t2"],
        label="y", groupe="groupe", bloc="bloc",
        explicite=False)
    sans_base = apport_structure(
        header, mat, baseline=None, traits=["t1", "t2"],
        label="y", groupe="groupe", bloc="bloc",
        explicite=True)
    sans_groupe = apport_structure(
        header, mat, baseline="amp", traits=["t1", "t2"],
        label="y", groupe=None, bloc="bloc", explicite=True)
    mat_fuite = mat.copy()
    mat_fuite[mat_fuite[:, 5] == 1, 4] = 0.0
    fuite = apport_structure(
        header, mat_fuite, baseline="amp", traits=["t1", "t2"],
        label="y", groupe="groupe", bloc="bloc",
        explicite=True)
    tests = {
        "signal_gain_tenu": (
            ok["statut"] == "GAIN_HORS_ECHANTILLON_TENU"
            and ok["hors_echantillon"]["gain_auc_B_moins_A"]
            > 0.03),
        "baseline_cote_a_cote": (
            ok["auc_reserve"]["auc_A_baseline_seule"]
            is not None
            and ok["hors_echantillon"]["score_jamais_seul"]
            is True),
        "amplitude_seule_pas_de_gain": (
            amp_seule["statut"]
            == "PAS_DE_GAIN_HORS_ECHANTILLON"),
        "sans_optin_refuse": (
            sans_optin["statut"] == "REFUSE_SANS_OPTIN"),
        "sans_baseline_refuse": (
            sans_base["statut"] == "REFUSE_BASELINE_ABSENTE"),
        "sans_groupe_refuse": (
            sans_groupe["statut"] == "REFUSE_GROUPE_ABSENT"),
        "fuite_groupe_refusee": (
            fuite["statut"] == "REFUSE_FUITE_GROUPE"),
        "verrous": (ok["verdict_regime"] is None
                    and ok["prediction"] == "NON_DEMONTREE"
                    and ok["conclusion_clinique"] is None),
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()),
            "total": len(tests), "checks": tests,
            "scope": "apport_structure_logiciel_seulement"}
