# Calibration séparée à deux références opt-in — forme normale
# couplée à deux observables, aucune référence figée.
#   d ln u/dl = s1(dc1-D) - a*u - b*v
#   d ln v/dl = s2(dc2-D) - c*v - d*u ,  l = ln b
# dc1 et dc2 sont apprises séparément sur le bloc A déclaré,
# évaluées sur le bloc B jamais vu (ancres initiales observées
# de chaque trajectoire B, points d'ancre exclus des métriques).
# Refus nommé si une observable est identiquement nulle, si
# l'axe D ou les échelles ne permettent pas l'identification,
# ou si la jacobienne rend dc1/dc2 non identifiables : les
# valeurs sont alors null, jamais inventées. Découpage,
# domaine et seuils de tenue déclarés au protocole
# préenregistré ; statut gradué hors échantillon à seuils
# gelés ci-dessous, non surchargeables. Agnostique : aucun nom
# de domaine, aucun 4 codé ; observables sans dimension ou
# normalisées par l'appelant, provenance nommée.

MULTI_REFERENCES_SEUILS_DEFAUT = {
    "min_dimensions": 3,
    "min_echelles": 4,
    "span_ln_b_min": 1.0,
    "s_abs_min": 0.05,
    "mae_log_test_max": 0.15,
    "reduction_mae_vs_persistance_min": 0.20,
    "ic95_largeur_dc_max": 1.0,
    "condition_jacobienne_max": 1.0e6,
}
# Seuils gradués gelés 2026-12-28 (multi-références), avant
# tout test réel de cette route ; jamais déplacés après lecture.
SEUILS_MULTI_REFERENCES_GRADUE = {
    "validee": {"mae_log_test_max": 0.05, "r2_log_test_min": 0.90,
                "reduction_mae_vs_persistance_min": 0.50,
                "ic95_largeur_dc_max": 0.30},
    "fragile": {"mae_log_test_max": 0.15, "r2_log_test_min": 0.50,
                "reduction_mae_vs_persistance_min": 0.20,
                "ic95_largeur_dc_max": 1.0},
}
_MULTI_NOMS = ("dc1", "dc2", "s1", "s2", "a", "b", "c", "d")
_MULTI_BORNES = ((-2.0, 10.0), (-2.0, 10.0), (-5.0, 5.0),
                 (-5.0, 5.0), (-5.0, 5.0), (-5.0, 5.0),
                 (-5.0, 5.0), (-5.0, 5.0))


def _multi_trajectoires(D, b, u, v, groupes):
    """Trajectoires (condition, D) triées par b, ancre = min b."""
    trajectoires = []
    for cond, dval in sorted(set(zip(groupes.tolist(),
                                     D.tolist()))):
        masque = (groupes == cond) & (D == dval)
        idx = np.where(masque)[0]
        ordre = idx[np.argsort(b[idx])]
        trajectoires.append({
            "condition": float(cond), "D": float(dval),
            "b": b[ordre], "u": u[ordre], "v": v[ordre],
            "ln_b": np.log(b[ordre])})
    return trajectoires


def _multi_predire(params, trajectoires):
    """RK4 vectorisé en (ln u, ln v), ancre observée au min b.

    Trajectoires regroupées par grille ln_b exacte ; retourne
    liste de tableaux (n,2) de log prédits, ancre incluse
    (résidu nul par construction, exclue des métriques).
    """
    dc1, dc2, s1, s2, a, bcoef, c, dcoef = params
    sorties = [None] * len(trajectoires)
    groupes = {}
    for i, traj in enumerate(trajectoires):
        groupes.setdefault(tuple(traj["ln_b"].tolist()), []).append(i)
    for ln_b_tuple, indices in groupes.items():
        ln_b = np.asarray(ln_b_tuple)
        dvals = np.array([trajectoires[i]["D"] for i in indices])
        y = np.array([[np.log(trajectoires[i]["u"][0]),
                       np.log(trajectoires[i]["v"][0])]
                      for i in indices], dtype=float)
        pred = np.empty((len(indices), len(ln_b), 2))
        pred[:, 0, :] = y

        def rhs(yy):
            yc = np.clip(yy, -50.0, 50.0)
            uu, vv = np.exp(yc[:, 0]), np.exp(yc[:, 1])
            return np.column_stack([
                s1 * (dc1 - dvals) - a * uu - bcoef * vv,
                s2 * (dc2 - dvals) - c * vv - dcoef * uu])

        for k in range(1, len(ln_b)):
            dl = float(ln_b[k] - ln_b[k - 1])
            pas = max(1, int(np.ceil(abs(dl) / 0.05)))
            h = dl / pas
            for _ in range(pas):
                k1 = rhs(y)
                k2 = rhs(y + 0.5 * h * k1)
                k3 = rhs(y + 0.5 * h * k2)
                k4 = rhs(y + h * k3)
                y = np.clip(y + (h / 6.0) * (k1 + 2 * k2 + 2 * k3
                                             + k4), -50.0, 50.0)
            pred[:, k, :] = y
        for j, i in enumerate(indices):
            sorties[i] = pred[j]
    return sorties


def _multi_residus(params, trajectoires):
    """Résidus log hors ancre, pénalité de bornes incluse à part."""
    morceaux = []
    for traj, pred in zip(trajectoires,
                          _multi_predire(params, trajectoires)):
        obs = np.column_stack([np.log(traj["u"][1:]),
                               np.log(traj["v"][1:])])
        morceaux.append((pred[1:] - obs).ravel())
    return np.concatenate(morceaux) if morceaux else np.zeros(0)


def _multi_ajuster(trajectoires):
    """Nelder-Mead déterministe, départ générique, bornes pénalisées."""
    def objectif(params):
        residus = _multi_residus(params, trajectoires)
        penalite = 0.0
        for val, (lo, hi) in zip(params, _MULTI_BORNES):
            if val < lo:
                penalite += 1000.0 * (lo - val) ** 2
            elif val > hi:
                penalite += 1000.0 * (val - hi) ** 2
        return float(np.sum(residus ** 2) + penalite)

    x0 = np.array([3.5, 3.5, 1.0, 1.0, 0.5, 0.5, 0.5, 0.5])
    pas = np.array([0.5, 0.5, 0.25, 0.25, 0.25, 0.25, 0.25, 0.25])
    params, _cout = _conditions_nelder_mead(
        objectif, x0, pas, max_iter=1800)
    # Redémarrage local déterministe depuis l'optimum trouvé.
    params, _cout = _conditions_nelder_mead(
        objectif, params, pas / 4.0, max_iter=1200)
    params = np.clip(params, [b[0] for b in _MULTI_BORNES],
                     [b[1] for b in _MULTI_BORNES])
    residus = _multi_residus(params, trajectoires)
    # Jacobienne numérique centrale et covariance descriptive.
    jac = np.empty((len(residus), len(params)))
    for j in range(len(params)):
        h = 1e-5 * max(1.0, abs(params[j]))
        plus = params.copy(); plus[j] += h
        moins = params.copy(); moins[j] -= h
        jac[:, j] = (_multi_residus(plus, trajectoires)
                     - _multi_residus(moins, trajectoires)) / (2 * h)
    sing = np.linalg.svd(jac, compute_uv=False)
    condition = float(sing[0] / sing[-1]) if sing[-1] > 0 else None
    dof = max(1, len(residus) - len(params))
    s2 = float(np.sum(residus ** 2) / dof)
    try:
        cov = s2 * np.linalg.pinv(jac.T @ jac)
        se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    except np.linalg.LinAlgError:
        se = np.full(len(params), np.inf)
    return {
        "params": {nom: float(val)
                   for nom, val in zip(_MULTI_NOMS, params)},
        "se": {nom: float(val)
               for nom, val in zip(_MULTI_NOMS, se)},
        "ic95": {nom: [float(val - 1.96 * err),
                       float(val + 1.96 * err)]
                 for nom, val, err in zip(_MULTI_NOMS, params, se)},
        "sigma_residuel": float(np.sqrt(s2)),
        "mae_log": float(np.mean(np.abs(residus))),
        "rmse_log": float(np.sqrt(np.mean(residus ** 2))),
        "n_residus": int(len(residus)),
        "condition_jacobienne": condition,
    }


def _multi_metriques(params, trajectoires):
    """MAE/R2 log hors ancre contre persistance de l'ancre."""
    erreurs, obs_tous, pred_tous, base_tous = [], [], [], []
    erreurs_u, erreurs_v = [], []
    for traj, pred in zip(trajectoires,
                          _multi_predire(params, trajectoires)):
        obs = np.column_stack([np.log(traj["u"][1:]),
                               np.log(traj["v"][1:])])
        ancre = np.array([np.log(traj["u"][0]),
                          np.log(traj["v"][0])])
        base = np.tile(ancre, (len(obs), 1))
        erreurs.append(np.abs(pred[1:] - obs).ravel())
        erreurs_u.append(np.abs(pred[1:, 0] - obs[:, 0]))
        erreurs_v.append(np.abs(pred[1:, 1] - obs[:, 1]))
        obs_tous.append(obs.ravel())
        pred_tous.append(pred[1:].ravel())
        base_tous.append(base.ravel())
    err = np.concatenate(erreurs)
    obs = np.concatenate(obs_tous)
    pred = np.concatenate(pred_tous)
    base = np.concatenate(base_tous)
    mae = float(np.mean(err))
    mae_base = float(np.mean(np.abs(obs - base)))
    ss_res = float(np.sum((obs - pred) ** 2))
    ss_tot = float(np.sum((obs - np.mean(obs)) ** 2))
    return {
        "mae_log": mae,
        "mae_log_u": float(np.mean(np.concatenate(erreurs_u))),
        "mae_log_v": float(np.mean(np.concatenate(erreurs_v))),
        "mae_log_persistance_ancre": mae_base,
        "reduction_mae_vs_persistance": (
            float(1.0 - mae / mae_base) if mae_base > 0 else None),
        "r2_log": float(1.0 - ss_res / ss_tot) if ss_tot > 0 else None,
        "max_abs_log": float(np.max(err)),
        "n_points_hors_ancre": int(len(err) // 2),
    }


def multi_references(header, mat, protocol=None,
                     protocol_sha256=None, input_sha256=None,
                     column=None, seed=0, explicite=False):
    """Calibration séparée deux références, opt-in explicite.

    Apprend (dc1, dc2, s1, s2, a, b, c, d) sur le bloc A déclaré,
    évalue sur B jamais vu. Refus nommé si non identifiable.
    """
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if not isinstance(protocol, dict) \
            or protocol.get("preenregistre") is not True:
        raise ValueError(
            "multi-références : protocole préenregistré requis")
    domaine = protocol.get("domaine_nomme")
    if not domaine or not str(domaine).strip():
        raise ValueError(
            "multi-références : domaine_nomme requis (nommé par "
            "l'appelant, jamais par le moteur)")
    cfg = protocol.get("multi_references")
    cfg = cfg if isinstance(cfg, dict) else {}
    base = {
        "version": VERSION, "mode": "multi_references_opt_in",
        "domaine_nomme": domaine,
        "protocole": {"protocol_id": protocol.get("protocol_id"),
                      "sha256": protocol_sha256,
                      "preenregistre": True},
        "formule": "d ln u/dl = s1(dc1-D)-a*u-b*v ; "
                   "d ln v/dl = s2(dc2-D)-c*v-d*u ; l=ln b ; "
                   "dc1/dc2 apprises séparément sur A, "
                   "évaluées sur B jamais vu",
        "verdict_regime": None, "prediction": "NON_DEMONTREE",
        "calibration": None,
        "statut_calibration_hors_echantillon": "NON_VALIDEE",
        "calibration_hors_echantillon": {
            "statut": "NON_VALIDEE",
            "seuils_geles": SEUILS_MULTI_REFERENCES_GRADUE,
            "zero_fuite_etabli": False, "metriques": None,
            "raisons": ["évaluation hors échantillon non établie"],
            "note": "ni loi, ni référence 4, ni régime, ni "
                    "prédiction supérieure"},
        "note": "références apprises sur le bloc A déclaré, "
                "évaluées sur B jamais vu, domaine nommé "
                "seulement ; jamais de référence figée"}
    raisons = []
    if not explicite:
        raisons.append(
            "opt-in explicite absent : "
            "--enable-multi-references requis")
    if cfg.get("active") is not True:
        raisons.append("multi_references non activée/déclarée "
                       "dans le protocole")
    for cle in ("reference", "references", "dc1", "dc2", "d_ref",
                "R", "s1", "s2", "operateur"):
        if cfg.get(cle) is not None:
            raisons.append(
                "réponse fournie dans le protocole (%s) : les "
                "références doivent être apprises sur A" % cle)
    colonnes = cfg.get("colonnes") or {}
    noms = {cle: colonnes.get(cle) for cle in
            ("dimension", "echelle_b", "observable_u",
             "observable_v", "condition", "bloc", "serie")}
    for cle in ("dimension", "echelle_b", "observable_u",
                "observable_v", "bloc"):
        if not noms[cle]:
            raisons.append("colonne %s non déclarée" % cle)
        elif noms[cle] not in header:
            raisons.append("colonne %s déclarée absente : %r"
                           % (cle, noms[cle]))
    for cle in ("condition", "serie"):
        if noms[cle] and noms[cle] not in header:
            raisons.append("colonne %s déclarée absente : %r"
                           % (cle, noms[cle]))
    if noms["observable_u"] and noms["observable_u"] == \
            noms["observable_v"]:
        raisons.append("observable_u et observable_v identiques : "
                       "deux observables distinctes requises")
    if column and noms["observable_u"] and \
            column != noms["observable_u"]:
        raise ValueError(
            "--column %r différent de l'observable_u déclaré %r"
            % (column, noms["observable_u"]))
    seuils = dict(MULTI_REFERENCES_SEUILS_DEFAUT)
    seuils.update(cfg.get("seuils") or {})
    base["seuils_protocole"] = seuils
    base["colonnes_declarees"] = noms
    base["normalisation_declaree"] = cfg.get("normalisation")
    decoupage = cfg.get("decoupage")
    decoupage = decoupage if isinstance(decoupage, dict) else {}
    type_dec = str(decoupage.get("type") or "").lower()
    blocs_a = decoupage.get("blocs_apprentissage")
    blocs_b = decoupage.get("blocs_test")
    if type_dec not in ("temporel", "blocs"):
        raisons.append("découpage non déclaré ou type inconnu : "
                       "%r (temporel ou blocs requis)"
                       % decoupage.get("type"))
    if not isinstance(blocs_a, list) or not blocs_a \
            or not isinstance(blocs_b, list) or not blocs_b:
        raisons.append("blocs d'apprentissage/test non déclarés")
        blocs_a, blocs_b = [], []
    try:
        blocs_a = [float(v) for v in blocs_a]
        blocs_b = [float(v) for v in blocs_b]
    except (TypeError, ValueError):
        raisons.append("blocs déclarés illisibles")
        blocs_a, blocs_b = [], []
    if set(blocs_a) & set(blocs_b):
        raisons.append("blocs A et B recouvrants : jamais le "
                       "même jeu des deux côtés")
    embargo = decoupage.get("embargo", 0)
    try:
        embargo = float(embargo)
    except (TypeError, ValueError):
        raisons.append("embargo illisible")
        embargo = 0.0
    if type_dec == "temporel" and blocs_a and blocs_b:
        if max(blocs_a) >= min(blocs_b):
            raisons.append("découpage temporel non croissant")
        elif min(blocs_b) - max(blocs_a) <= embargo:
            raisons.append("embargo temporel violé")
    base["decoupage_declare"] = {
        "type": type_dec or None, "colonne_bloc": noms["bloc"],
        "blocs_apprentissage_A": blocs_a,
        "blocs_test_B": blocs_b, "embargo": embargo,
        "conditions_partagees_autorisees": bool(
            decoupage.get("conditions_partagees_autorisees")),
        "provenance": decoupage.get("provenance")}
    if raisons:
        base["calibration_hors_echantillon"]["raisons"] = [
            "refus fuite/découpage : " + " ; ".join(raisons)]
        base.update({"statut": "REFUSE_FUITE_OU_DECOUPAGE",
                     "raisons_refus": raisons})
        return base
    D = mat[:, header.index(noms["dimension"])]
    b = mat[:, header.index(noms["echelle_b"])]
    u = mat[:, header.index(noms["observable_u"])]
    v = mat[:, header.index(noms["observable_v"])]
    bloc = mat[:, header.index(noms["bloc"])]
    groupes = (mat[:, header.index(noms["condition"])]
               if noms["condition"] else D.copy())
    masque_a = np.isin(bloc, blocs_a)
    masque_b = np.isin(bloc, blocs_b)
    base["qualification"] = qualification(
        header, mat, column=noms["observable_u"])
    # Non-identifiabilité structurelle avant tout ajustement :
    # observable identiquement nulle sur A (aucune sensibilité
    # à sa référence ni à ses couplages de sortie).
    for etiquette, obs, dc in (("u", u, "dc1"), ("v", v, "dc2")):
        if masque_a.any() and np.max(np.abs(obs[masque_a])) == 0.0:
            base["calibration"] = {
                "dc1": None, "dc2": None,
                "raison": "observable %s identiquement nulle "
                          "sur A : %s non identifiable, refusée, "
                          "pas inventée" % (etiquette, dc)}
            base["calibration_hors_echantillon"]["raisons"] = [
                "non identifiable : observable %s nulle sur A"
                % etiquette]
            base.update({
                "statut": "REFUSE_NON_IDENTIFIABLE",
                "raisons_refus": [
                    "observable %s identiquement nulle sur le "
                    "bloc A : %s et ses couplages refusés nommés"
                    % (etiquette, dc)]})
            return base
    defauts = []
    if not (masque_a | masque_b).all():
        defauts.append("lignes non assignées par le découpage "
                       "déclaré, aucun abandon silencieux")
    if not masque_a.any() or not masque_b.any():
        defauts.append("bloc A ou B vide après découpage")
    for etiquette, masque in (("A", masque_a), ("B", masque_b)):
        if not masque.any():
            continue
        for nom_obs, obs in (("u", u), ("v", v)):
            if not np.isfinite(obs[masque]).all():
                defauts.append("observable %s non finie bloc %s"
                               % (nom_obs, etiquette))
            elif (obs[masque] <= 0).any():
                defauts.append(
                    "observable %s <= 0 bloc %s : flot en log "
                    "non défini, refus nommé"
                    % (nom_obs, etiquette))
        if not np.isfinite(D[masque]).all() \
                or not np.isfinite(b[masque]).all():
            defauts.append("D ou b non fini bloc %s" % etiquette)
        elif (b[masque] <= 0).any():
            defauts.append("échelles b <= 0 bloc %s" % etiquette)
        n_dim = len(set(D[masque].tolist()))
        n_ech = len(set(b[masque].tolist()))
        span = (float(np.log(b[masque].max() / b[masque].min()))
                if (b[masque] > 0).all() else None)
        if n_dim < int(seuils["min_dimensions"]):
            defauts.append(
                "bloc %s : axe D insuffisant, %d valeurs < %d "
                "(sans axe, dc1/dc2 non identifiables)"
                % (etiquette, n_dim, int(seuils["min_dimensions"])))
        if n_ech < int(seuils["min_echelles"]):
            defauts.append("bloc %s : échelles insuffisantes %d < %d"
                           % (etiquette, n_ech,
                              int(seuils["min_echelles"])))
        if span is None or span < float(seuils["span_ln_b_min"]):
            defauts.append("bloc %s : span ln b insuffisant"
                           % etiquette)
    lignes_a = [tuple(float(c[i]) for c in (D, b, u, v))
                for i in np.where(masque_a)[0]]
    lignes_b = [tuple(float(c[i]) for c in (D, b, u, v))
                for i in np.where(masque_b)[0]]
    sha_a = _calibration_d_hash_lignes(lignes_a)
    sha_b = _calibration_d_hash_lignes(lignes_b)
    if set(lignes_a) & set(lignes_b):
        defauts.append("fuite : ligne(s) identique(s) A/B")
    if sha_a == sha_b:
        defauts.append("fuite : contenu A identique au contenu B")
    if noms["condition"] and not decoupage.get(
            "conditions_partagees_autorisees"):
        partagees = (set(groupes[masque_a].tolist())
                     & set(groupes[masque_b].tolist()))
        if partagees:
            defauts.append(
                "fuite possible : conditions partagées A/B %s "
                "sans autorisation déclarée" % sorted(partagees))
    if not base["qualification"].get("qualifie"):
        defauts.append("non qualifié avant mesure")
    if noms["serie"]:
        garde = alerte_seuil4_gardee(
            x=mat[masque_b, header.index(noms["serie"])],
            n_null=int(cfg.get("n_null_garde_m", 5)),
            seed=int(protocol.get("seed", seed)),
            nulls=("blanc", "iaaft"))
        base["garde_m"] = {
            "applicable": True, "colonne_serie": noms["serie"],
            "bloc": "B_test", "statut": garde["statut"],
            "declaration_statut": garde["garde_m"]["statut"]}
        if garde["garde_m"]["statut"] != "D_NE_SUIT_PAS_M":
            base.update({
                "statut": "MULTI_REFERENCES_NON_DEMONTREE",
                "echecs": ["garde artefact m : %s"
                           % garde["garde_m"]["statut"]]})
            return base
    else:
        base["garde_m"] = {
            "applicable": False,
            "statut": "NON_APPLICABLE_OBSERVABLES_FLOT_DECLAREES",
            "raison": "aucune série déclarée ; déclarer "
                      "colonnes.serie pour la garde m"}
    if defauts:
        base["calibration_hors_echantillon"]["raisons"] = [
            "refus fuite/découpage : " + " ; ".join(defauts)]
        base.update({"statut": "REFUSE_FUITE_OU_DECOUPAGE",
                     "raisons_refus": defauts,
                     "sha_canonique_A": sha_a,
                     "sha_canonique_B": sha_b})
        return base
    traj_a = _multi_trajectoires(
        D[masque_a], b[masque_a], u[masque_a], v[masque_a],
        groupes[masque_a])
    traj_b = _multi_trajectoires(
        D[masque_b], b[masque_b], u[masque_b], v[masque_b],
        groupes[masque_b])
    ajuste = _multi_ajuster(traj_a)
    params = [ajuste["params"][nom] for nom in _MULTI_NOMS]
    metriques_a = _multi_metriques(params, traj_a)
    metriques_b = _multi_metriques(params, traj_b)
    largeurs = {dc: float(ajuste["ic95"][dc][1]
                          - ajuste["ic95"][dc][0])
                for dc in ("dc1", "dc2")}
    # Identifiabilité après ajustement : pentes nulles, IC trop
    # larges ou jacobienne quasi singulière = refus des dc.
    non_id = []
    for s_nom in ("s1", "s2"):
        if abs(ajuste["params"][s_nom]) < float(seuils["s_abs_min"]):
            non_id.append(
                "pente %s %.4g sous le plancher %.3g : référence "
                "associée non identifiable"
                % (s_nom, ajuste["params"][s_nom],
                   float(seuils["s_abs_min"])))
    for dc in ("dc1", "dc2"):
        if largeurs[dc] > float(seuils["ic95_largeur_dc_max"]):
            non_id.append(
                "IC95 %s largeur %.3f > %.3g : non identifiable "
                "aux seuils déclarés"
                % (dc, largeurs[dc],
                   float(seuils["ic95_largeur_dc_max"])))
    cond_jac = ajuste["condition_jacobienne"]
    if cond_jac is None or cond_jac > float(
            seuils["condition_jacobienne_max"]):
        non_id.append("jacobienne quasi singulière, condition %s"
                      % cond_jac)
    domaine_validite = {
        "domaine_nomme": domaine,
        "decoupage": base["decoupage_declare"],
        "plage_D_apprentissage": [float(D[masque_a].min()),
                                  float(D[masque_a].max())],
        "plage_b_apprentissage": [float(b[masque_a].min()),
                                  float(b[masque_a].max())],
        "n_apprentissage_A": int(masque_a.sum()),
        "n_test_B": int(masque_b.sum()),
        "sha_canonique_A": sha_a, "sha_canonique_B": sha_b,
        "separation": "blocs déclarés disjoints, SHA distincts ; "
                      "distinct ne prouve pas indépendance",
        "portee": "domaine nommé et construction constante "
                  "seulement ; transfert non démontré"}
    if non_id:
        base["calibration"] = {
            "dc1": None, "dc2": None,
            "ic95_largeurs_dc": largeurs,
            "condition_jacobienne": cond_jac,
            "raison": "non identifiable aux seuils déclarés : "
                      + " ; ".join(non_id)}
        base["calibration_hors_echantillon"] = {
            "statut": "NON_VALIDEE",
            "seuils_geles": SEUILS_MULTI_REFERENCES_GRADUE,
            "zero_fuite_etabli": True,
            "metriques": metriques_b, "criteres": None,
            "raisons": non_id,
            "note": "références refusées, pas inventées"}
        base.update({"statut": "REFUSE_NON_IDENTIFIABLE",
                     "raisons_refus": non_id,
                     "ajustement_apprentissage_A": {
                         "mae_log": ajuste["mae_log"],
                         "sigma_residuel":
                             ajuste["sigma_residuel"],
                         "n_residus": ajuste["n_residus"]},
                     "metriques_test_B": metriques_b,
                     "domaine_validite": domaine_validite})
        return base
    echecs = []
    if metriques_b["mae_log"] > float(seuils["mae_log_test_max"]):
        echecs.append("MAE log test B %.4f > %.3g déclarée"
                      % (metriques_b["mae_log"],
                         float(seuils["mae_log_test_max"])))
    reduction = metriques_b["reduction_mae_vs_persistance"]
    if reduction is None or reduction < float(
            seuils["reduction_mae_vs_persistance_min"]):
        echecs.append(
            "réduction MAE vs persistance %s < %.3g déclarée"
            % (reduction,
               float(seuils["reduction_mae_vs_persistance_min"])))
    tenu = not echecs
    # Statut gradué gelé, zéro fuite établi ci-dessus.
    def _gradue(niveau):
        s = SEUILS_MULTI_REFERENCES_GRADUE[niveau]
        return (tenu and metriques_b["mae_log"]
                <= s["mae_log_test_max"]
                and (metriques_b["r2_log"] or -1)
                >= s["r2_log_test_min"]
                and (reduction or -1)
                >= s["reduction_mae_vs_persistance_min"]
                and max(largeurs.values())
                <= s["ic95_largeur_dc_max"])
    if _gradue("validee"):
        statut_gradue = "CALIBREE_VALIDEE_HORS_ECHANTILLON"
    elif _gradue("fragile"):
        statut_gradue = "CALIBREE_FRAGILE"
    else:
        statut_gradue = "NON_VALIDEE"
    base.update({
        "statut": ("MULTI_REFERENCES_TENUE_DOMAINE_NOMME" if tenu
                   else "MULTI_REFERENCES_NON_DEMONTREE"),
        "calibration": {
            "dc1": ajuste["params"]["dc1"],
            "dc2": ajuste["params"]["dc2"],
            "s1": ajuste["params"]["s1"],
            "s2": ajuste["params"]["s2"],
            "couplages": {nom: ajuste["params"][nom]
                          for nom in ("a", "b", "c", "d")},
            "ic95": ajuste["ic95"],
            "ic95_largeurs_dc": largeurs,
            "appris_sur": "bloc A déclaré seulement",
            "evalue_sur": "bloc B jamais vu, ancres initiales "
                          "observées exclues des métriques",
            "domaine_validite": domaine_validite},
        "ajustement_apprentissage_A": ajuste,
        "metriques_apprentissage_A": metriques_a,
        "metriques_test_B": metriques_b,
        "echecs": echecs,
        "n_lignes": int(len(D)),
        "raison": ("deux références apprises sur A tenues sur B "
                   "jamais vu aux seuils déclarés ; procédure "
                   "universelle, références du domaine nommé "
                   "seulement" if tenu else
                   "deux références apprises sur A non tenues "
                   "sur B aux seuils déclarés")})
    base["statut_calibration_hors_echantillon"] = statut_gradue
    base["calibration_hors_echantillon"] = {
        "statut": statut_gradue,
        "seuils_geles": SEUILS_MULTI_REFERENCES_GRADUE,
        "zero_fuite_etabli": True,
        "metriques": {
            "mae_log_test": metriques_b["mae_log"],
            "r2_log_test": metriques_b["r2_log"],
            "reduction_mae_vs_persistance": reduction,
            "ic95_largeurs_dc": largeurs},
        "criteres": {
            "tenu_protocole": tenu,
            "validee": _gradue("validee"),
            "fragile": _gradue("fragile")},
        "raisons": echecs,
        "note": "statut empirique gradué hors échantillon ; "
                "verdict_regime None et prediction "
                "NON_DEMONTREE inchangés, aucune loi ni "
                "référence 4 affirmée"}
    return base


def route_multi_references(argv=None):
    """Route opt-in --multi-references, protocole JSON requis."""
    ap = argparse.ArgumentParser(
        description="Calibration séparée deux références : flot "
                    "couplé deux observables, apprend dc1/dc2 "
                    "sur A, évalue sur B, refus non identifiable",
        allow_abbrev=False)
    ap.add_argument("--input", required=True)
    ap.add_argument("--column")
    ap.add_argument("--protocol", required=True)
    ap.add_argument("--output")
    ap.add_argument("--enable-multi-references",
                    action="store_true")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    try:
        protocol, protocol_sha = _portes_lire_json(
            q.protocol, "protocole")
        input_sha = hashlib.sha256(
            pathlib.Path(q.input).read_bytes()).hexdigest()
        out = multi_references(
            header, mat, protocol=protocol,
            protocol_sha256=protocol_sha,
            input_sha256=input_sha, column=q.column,
            explicite=bool(q.enable_multi_references))
    except (ValueError, OSError) as exc:
        ap.error(str(exc))
    out["source"] = q.input
    out["input_sha256"] = input_sha
    out["provenance"] = (
        "fichier fourni par l'appelant ; protocole externe "
        "haché, découpage/domaine/seuils déclarés par "
        "l'appelant, références apprises par le code sur le "
        "bloc A déclaré, aucune donnée ni référence embarquée")
    emettre(out, q.output)
    if str(out.get("statut", "")).startswith("REFUSE"):
        return 2
    q_qualif = out.get("qualification") or {}
    return 0 if q_qualif.get("qualifie", True) else 2


def multi_references_autotest():
    """Autotest logiciel multi-références, aucun verdict scientifique."""
    rng = np.random.default_rng(20261228)
    params_vrais = [4.0, 3.0, 1.0, 1.0, 1.0, 0.7, 1.0, 0.4]

    def table(leurre=False, v_nul=False):
        lignes, cond = [], 0
        for bloc, inits in ((0.0, ((0.3, 0.2), (0.1, 0.4),
                                   (0.5, 0.05))),
                            (1.0, ((0.2, 0.3), (0.4, 0.1)))):
            for u0, v0 in inits:
                cond += 1
                for dval in (1.0, 2.0, 3.0, 4.0, 5.0, 6.0):
                    bs = np.array([1., 2., 4., 8., 16., 32.])
                    traj = [{"condition": float(cond), "D": dval,
                             "b": bs, "u": np.full(6, u0),
                             "v": np.full(6, v0),
                             "ln_b": np.log(bs)}]
                    if leurre:
                        uu = u0 * bs ** 0.3
                        vv = v0 * bs ** -0.2
                    else:
                        pred = _multi_predire(params_vrais, traj)[0]
                        uu, vv = np.exp(pred[:, 0]), np.exp(pred[:, 1])
                    uu = uu * np.exp(rng.normal(0, 0.02, 6))
                    vv = vv * np.exp(rng.normal(0, 0.02, 6))
                    if v_nul:
                        vv = np.zeros(6)
                    for k in range(6):
                        lignes.append([dval, bs[k], uu[k], vv[k],
                                       cond, bloc])
        return np.asarray(lignes, dtype=float)

    header = ["D", "b", "u", "v", "condition", "bloc"]
    protocole = {
        "protocol_id": "autotest", "preenregistre": True,
        "domaine_nomme": "flot_couple_synthetique_autotest",
        "seed": 3,
        "multi_references": {
            "active": True,
            "colonnes": {"dimension": "D", "echelle_b": "b",
                         "observable_u": "u", "observable_v": "v",
                         "condition": "condition", "bloc": "bloc"},
            "decoupage": {"type": "temporel",
                          "blocs_apprentissage": [0],
                          "blocs_test": [1],
                          "provenance": "autotest logiciel"}}}
    tenu = multi_references(
        header, table(), protocol=protocole,
        input_sha256="b" * 64, column="u", explicite=True)
    leurre = multi_references(
        header, table(leurre=True), protocol=protocole,
        input_sha256="b" * 64, column="u", explicite=True)
    v_nul = multi_references(
        header, table(v_nul=True), protocol=protocole,
        input_sha256="b" * 64, column="u", explicite=True)
    sans_optin = multi_references(
        header, table(), protocol=protocole,
        input_sha256="b" * 64, column="u", explicite=False)
    recouvrement = json.loads(json.dumps(protocole))
    recouvrement["multi_references"]["decoupage"][
        "blocs_test"] = [0, 1]
    fuite = multi_references(
        header, table(), protocol=recouvrement,
        input_sha256="b" * 64, column="u", explicite=True)
    reponse = json.loads(json.dumps(protocole))
    reponse["multi_references"]["dc1"] = 4.0
    fuite_reponse = multi_references(
        header, table(), protocol=reponse,
        input_sha256="b" * 64, column="u", explicite=True)
    tests = {
        "deux_references_retrouvees": (
            tenu["statut"]
            == "MULTI_REFERENCES_TENUE_DOMAINE_NOMME"
            and abs(tenu["calibration"]["dc1"] - 4.0) <= 0.15
            and abs(tenu["calibration"]["dc2"] - 3.0) <= 0.15),
        "gradue_validee": tenu[
            "statut_calibration_hors_echantillon"]
        == "CALIBREE_VALIDEE_HORS_ECHANTILLON",
        "leurre_sans_reference_refuse_ou_non_valide": (
            leurre["statut"] in ("REFUSE_NON_IDENTIFIABLE",
                                 "MULTI_REFERENCES_NON_DEMONTREE")
            and leurre["statut_calibration_hors_echantillon"]
            == "NON_VALIDEE"),
        "v_nul_non_identifiable_refuse": (
            v_nul["statut"] == "REFUSE_NON_IDENTIFIABLE"
            and v_nul["calibration"]["dc2"] is None),
        "sans_optin_refuse": sans_optin["statut"]
        == "REFUSE_FUITE_OU_DECOUPAGE",
        "blocs_recouvrants_refuses": fuite["statut"]
        == "REFUSE_FUITE_OU_DECOUPAGE",
        "reponse_fournie_refusee": fuite_reponse["statut"]
        == "REFUSE_FUITE_OU_DECOUPAGE",
        "verrous": (tenu["verdict_regime"] is None
                    and tenu["prediction"] == "NON_DEMONTREE"),
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests,
            "scope": "multi_references_logiciel_seulement"}
