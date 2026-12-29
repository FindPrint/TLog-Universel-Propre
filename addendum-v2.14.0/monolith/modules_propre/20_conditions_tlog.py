# Conditions T_log opt-in — référence de mécanisme déclarée ou
# calibration externe jeu A / jeu B, jamais de référence figée.
# Statut de calibration hors échantillon gradué (chantier B,
# protocole gelé checkpoints/d_multivarie_statut/PROTOCOLE_B_GELE.md,
# SHA-256 359b782b…) : CALIBREE_VALIDEE_HORS_ECHANTILLON /
# CALIBREE_FRAGILE / NON_VALIDEE, seuils constants du code non
# surchargeables par le protocole, tous les critères sans moyenne.
# Validée/fragile ne sont ni une loi, ni la référence 4, ni un
# régime, ni une prédiction : stabilité hors échantillon, domaine
# nommé seulement. verdict_regime None, prediction NON_DEMONTREE.
# Agnostique : aucun nom de domaine dans le moteur ; l'opérateur,
# l'axe dimension d'espace, les échelles et le domaine sont
# déclarés par le protocole préenregistré de l'appelant.
# Modèle de flot : ln u = c_condition + s·(R−D)·ln b, correction
# non linéaire optionnelle du/dlnb = s(R−D)u − a·u². Tension par
# D : s·(D−R)·ln(b_max/b_min), signe seulement, aucun régime.

CONDITIONS_TLOG_SEUILS_DEFAUT = {
    "min_dimensions": 3,
    "min_echelles": 4,
    "span_ln_b_min": 1.0,
    "tolerance_reference": 0.05,
    "tolerance_pente_s": 0.10,
    "s_abs_min": 0.2,
    "rmse_ratio_libre_pentes_libres_max": 2.0,
    "rmse_ratio_fixe_libre_max": 2.0,
}


def _conditions_ols(X, y):
    """Moindres carrés, RMSE sur y."""
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    residus = y - X @ coef
    return coef, float(np.sqrt(np.mean(residus ** 2)))


def _conditions_design_groupes(groupes):
    """Indicatrice par condition (intercept de trajectoire)."""
    uniques = sorted(set(groupes.tolist()))
    index = {g: i for i, g in enumerate(uniques)}
    X = np.zeros((len(groupes), len(uniques)))
    for i, g in enumerate(groupes):
        X[i, index[g]] = 1.0
    return X, uniques


def _conditions_pred_non_lineaire(params_c, R, s, a, D, ln_b, groupes,
                                  uniques):
    """ln u prédit, correction −a·u², intercept par condition."""
    index = {g: i for i, g in enumerate(uniques)}
    c = np.asarray([params_c[index[g]] for g in groupes], dtype=float)
    k = s * (R - D)
    u0 = np.exp(np.clip(c, -50.0, 50.0))
    with np.errstate(over="ignore", invalid="ignore",
                      divide="ignore"):
        e = np.exp(np.clip(k * ln_b, -50.0, 50.0))
        denom = np.where(
            np.abs(k) > 1e-12,
            1.0 + a * u0 * (e - 1.0) / np.where(
                np.abs(k) > 1e-12, k, 1.0),
            1.0 + a * u0 * ln_b)
        pred = c + k * ln_b - np.log(denom)
    return pred


def _conditions_nelder_mead(fonction, x0, pas, max_iter=4000):
    """Nelder-Mead minimal, déterministe, sans dépendance nouvelle."""
    x0 = np.asarray(x0, dtype=float)
    n = len(x0)
    simplex = [x0.copy()]
    for i in range(n):
        point = x0.copy()
        point[i] += pas[i]
        simplex.append(point)
    valeurs = [float(fonction(p)) for p in simplex]
    for _ in range(int(max_iter)):
        ordre = np.argsort(valeurs)
        simplex = [simplex[i] for i in ordre]
        valeurs = [valeurs[i] for i in ordre]
        if np.max(np.abs(np.asarray(simplex[1:])
                         - simplex[0])) < 1e-10:
            break
        centroide = np.mean(simplex[:-1], axis=0)
        reflete = centroide + (centroide - simplex[-1])
        v_reflete = float(fonction(reflete))
        if v_reflete < valeurs[0]:
            expans = centroide + 2.0 * (centroide - simplex[-1])
            v_expans = float(fonction(expans))
            if v_expans < v_reflete:
                simplex[-1], valeurs[-1] = expans, v_expans
            else:
                simplex[-1], valeurs[-1] = reflete, v_reflete
        elif v_reflete < valeurs[-2]:
            simplex[-1], valeurs[-1] = reflete, v_reflete
        else:
            contracte = centroide + 0.5 * (simplex[-1] - centroide)
            v_contracte = float(fonction(contracte))
            if v_contracte < valeurs[-1]:
                simplex[-1], valeurs[-1] = contracte, v_contracte
            else:
                for i in range(1, n + 1):
                    simplex[i] = simplex[0] + 0.5 * (
                        simplex[i] - simplex[0])
                    valeurs[i] = float(fonction(simplex[i]))
    ordre = np.argsort(valeurs)
    return simplex[ordre[0]], float(valeurs[ordre[0]])


def conditions_tlog_ajuster(D, ln_b, ln_u, groupes, correction=False,
                            R_fixe=None, s_fixe=None, a_fixe=None):
    """Ajuste le flot, libre ou référence/pente fixées.

    Retourne R, s, a éventuel, RMSE sur ln u. Libre linéaire :
    ln u = c + alpha·ln b + beta·D·ln b, s=−beta, R=alpha/s ;
    s proche de 0 = référence non identifiable (leurre sans axe).
    """
    D = np.asarray(D, dtype=float)
    ln_b = np.asarray(ln_b, dtype=float)
    y = np.asarray(ln_u, dtype=float)
    groupes = np.asarray(groupes)
    Xg, uniques = _conditions_design_groupes(groupes)
    if not correction:
        if R_fixe is None or s_fixe is None:
            X = np.column_stack([Xg, ln_b, D * ln_b])
            coef, rmse = _conditions_ols(X, y)
            alpha, beta = float(coef[-2]), float(coef[-1])
            s = -beta
            R = float(alpha / s) if abs(s) > 1e-12 else None
            return {"R": R, "s": float(s), "a": None, "rmse": rmse,
                    "alpha": alpha, "beta": beta,
                    "n_groupes": len(uniques)}
        offset = float(s_fixe) * (float(R_fixe) - D) * ln_b
        _coef, rmse = _conditions_ols(Xg, y - offset)
        return {"R": float(R_fixe), "s": float(s_fixe), "a": None,
                "rmse": rmse, "n_groupes": len(uniques)}
    # Non linéaire : R, s, log a et intercepts par condition.
    libre_lin = conditions_tlog_ajuster(D, ln_b, y, groupes)
    R0 = float(R_fixe if R_fixe is not None
               else (libre_lin["R"] if libre_lin["R"] is not None
                     else float(np.median(D))))
    s0 = float(s_fixe if s_fixe is not None else libre_lin["s"])
    if abs(s0) < 0.05:
        s0 = 0.05 if s0 >= 0 else -0.05
    a0 = float(a_fixe) if a_fixe is not None else 1.0
    c0 = []
    for g in uniques:
        masque = groupes == g
        c0.append(float(np.mean(
            y[masque] - s0 * (R0 - D[masque]) * ln_b[masque])))
    noms, x0, pas = [], [], []
    if R_fixe is None:
        noms.append("R"); x0.append(R0); pas.append(0.1)
    if s_fixe is None:
        noms.append("s"); x0.append(s0); pas.append(0.05)
    if a_fixe is None:
        noms.append("log_a"); x0.append(math.log(max(a0, 1e-9)))
        pas.append(0.2)
    noms += ["c"] * len(uniques)
    x0 += c0
    pas += [0.1] * len(uniques)

    def objectif(params):
        valeurs = {"R": R0, "s": s0, "log_a": math.log(max(a0, 1e-9))}
        c = []
        for nom, valeur in zip(noms, params):
            if nom == "c":
                c.append(float(valeur))
            else:
                valeurs[nom] = float(valeur)
        a = math.exp(max(-20.0, min(20.0, valeurs["log_a"])))
        pred = _conditions_pred_non_lineaire(
            c, valeurs["R"], valeurs["s"], a, D, ln_b, groupes,
            uniques)
        if not np.isfinite(pred).all():
            return 1e100
        return float(np.mean((y - pred) ** 2))

    params, mse = _conditions_nelder_mead(objectif, x0, pas)
    valeurs = {"R": R0, "s": s0, "log_a": math.log(max(a0, 1e-9))}
    for nom, valeur in zip(noms, params):
        if nom != "c":
            valeurs[nom] = float(valeur)
    return {"R": float(valeurs["R"]), "s": float(valeurs["s"]),
            "a": float(math.exp(max(-20.0, min(
                20.0, valeurs["log_a"])))),
            "rmse": float(math.sqrt(max(mse, 0.0))),
            "n_groupes": len(uniques)}


def _conditions_pentes_libres(D, ln_b, y, groupes):
    """RMSE pentes libres par D : garde-fou anti-leurre S80-D."""
    Xg, _uniques = _conditions_design_groupes(groupes)
    colonnes = [Xg]
    for d in sorted(set(D.tolist())):
        colonnes.append(((D == d) * ln_b)[:, None])
    X = np.column_stack(colonnes)
    _coef, rmse = _conditions_ols(X, y)
    return rmse


STATUTS_CALIBRATION_HORS_ECHANTILLON = (
    "CALIBREE_VALIDEE_HORS_ECHANTILLON", "CALIBREE_FRAGILE",
    "NON_VALIDEE")
# Seuils gelés chantier B (protocole ci-dessus, avant campagne) :
# conventions de lecture, pas des constantes physiques.
SEUILS_CALIBRATION_HORS_ECHANTILLON = {
    "validee": {
        "r2_test_ln_u_min": 0.90, "r2_test_D_min": 0.90,
        "mae_D_max": 0.10, "reduction_mae_vs_nul_min": 0.50,
        "reduction_mae_vs_reference_min": 0.30,
        "largeur_ic95_bootstrap_R_max": 0.50,
        "largeur_ic95_bootstrap_mae_D_max": 0.20,
        "taux_identifiabilite_bootstrap_R_min": 0.90,
        "trajectoires_test_min": 5},
    "fragile": {
        "r2_test_ln_u_min": 0.50, "r2_test_D_min": 0.50,
        "mae_D_max": 0.30, "reduction_mae_vs_nul_min": 0.20,
        "reduction_mae_vs_reference_min": 0.10,
        "largeur_ic95_bootstrap_R_max": 2.00,
        "largeur_ic95_bootstrap_mae_D_max": 0.60,
        "taux_identifiabilite_bootstrap_R_min": 0.70,
        "trajectoires_test_min": 3},
    "n_boot": 200,
    "provenance": "protocole gelé chantier B 2026-12-28, "
                  "checkpoints/d_multivarie_statut/"
                  "PROTOCOLE_B_GELE.md SHA-256 359b782b0b8d4202"
                  "215dd44e4ec7de284ff3adaae16bd660d02ed5025f11"
                  "9157 ; constantes du code, non surchargeables "
                  "par le protocole de l'appelant",
}


def _bloc_calibration_non_validee(raison, zero_fuite=False):
    """Bloc gradué NON_VALIDEE, métriques nulles nommées."""
    return {
        "statut": "NON_VALIDEE",
        "seuils_geles": SEUILS_CALIBRATION_HORS_ECHANTILLON,
        "zero_fuite_etabli": bool(zero_fuite),
        "metriques": None, "criteres": None,
        "raisons": [raison],
        "note": "non validée hors échantillon ; verdict_regime "
                "None et prediction NON_DEMONTREE inchangés, "
                "aucune loi ni référence 4 affirmée"}


def _bootstrap_R_grappes(D, ln_b, ln_u, groupes, s_abs_min, seed,
                         n_boot=200):
    """IC95 bootstrap de R, grappes conditions rééchantillonnées."""
    uniques = sorted(set(groupes.tolist()))
    rng = np.random.default_rng(int(seed))
    valeurs = []
    for _ in range(int(n_boot)):
        tirages = rng.choice(len(uniques), size=len(uniques),
                             replace=True)
        idx, grp = [], []
        for rang, t in enumerate(tirages):
            masque = np.where(groupes == uniques[t])[0]
            idx.extend(masque.tolist())
            grp.extend([float(rang)] * len(masque))
        idx = np.asarray(idx)
        if len(set(D[idx].tolist())) < 3:
            continue
        essai = conditions_tlog_ajuster(
            D[idx], ln_b[idx], ln_u[idx], np.asarray(grp))
        if essai["R"] is not None and math.isfinite(essai["R"]) \
                and abs(essai["s"]) >= float(s_abs_min):
            valeurs.append(float(essai["R"]))
    taux = len(valeurs) / float(n_boot) if n_boot else 0.0
    if len(valeurs) < 20:
        return {"ic95_R_bootstrap": None, "largeur_ic95_R": None,
                "taux_identifiabilite": float(taux),
                "n_boot": int(n_boot),
                "n_identifiables": len(valeurs),
                "raison": "bootstrap R insuffisant : %d "
                          "rééchantillons identifiables < 20"
                          % len(valeurs)}
    bas, haut = np.percentile(valeurs, [2.5, 97.5])
    return {"ic95_R_bootstrap": [float(bas), float(haut)],
            "largeur_ic95_R": float(haut - bas),
            "taux_identifiabilite": float(taux),
            "n_boot": int(n_boot),
            "n_identifiables": len(valeurs)}


def _trajectoires_inversion_D(D, ln_b, ln_u, groupes, R_cal, s_cal,
                              min_echelles, span_ln_b_min, b=None):
    """D_estimé par trajectoire (condition, D déclaré constant)."""
    trajectoires = []
    if R_cal is None or not s_cal:
        return trajectoires
    for cond, d_decl in sorted(set(zip(groupes.tolist(),
                                       D.tolist()))):
        masque = (groupes == cond) & (D == d_decl)
        x = ln_b[masque]
        n_ech = len(set((b[masque] if b is not None
                         else x).tolist()))
        if n_ech < int(min_echelles) or float(
                x.max() - x.min()) < float(span_ln_b_min):
            trajectoires.append({
                "condition": float(cond),
                "D_declare": float(d_decl), "D_estime": None,
                "raison": "échelles ou span ln b insuffisants"})
            continue
        X = np.column_stack([np.ones(int(masque.sum())), x])
        coef, rmse_traj = _conditions_ols(X, ln_u[masque])
        pente = float(coef[1])
        d_est = float(R_cal - pente / s_cal)
        trajectoires.append({
            "condition": float(cond), "D_declare": float(d_decl),
            "D_estime": d_est, "erreur": float(d_est - d_decl),
            "pente_trajectoire": pente,
            "rmse_trajectoire": rmse_traj,
            "n": int(masque.sum())})
    return trajectoires


def statut_calibration_hors_echantillon(
        tenu, zero_fuite, R_cal, s_cal, D_test, ln_b_test,
        ln_u_test, groupes_test, trajectoires, D_nul_moyenne,
        rmse_fixe_test, bootstrap_R, seed, source):
    """Statut gradué gelé B : tous les critères, aucune moyenne.

    Intercepts de B réajustés (nuisance) : le R² teste la structure
    de pente s(R-D), pas la prédiction absolue de u. Seuils :
    SEUILS_CALIBRATION_HORS_ECHANTILLON, non surchargeables.
    """
    if not zero_fuite:
        return _bloc_calibration_non_validee(
            "zéro fuite non établi (refus fuite/découpage ou "
            "séparation A/B non prouvée) : jamais validée")
    if not tenu:
        return _bloc_calibration_non_validee(
            "statut existant non tenu aux garde-fous du protocole "
            ": le gradué ne peut pas valider ce que le tenu refuse",
            zero_fuite=True)
    if R_cal is None or not s_cal or rmse_fixe_test is None:
        return _bloc_calibration_non_validee(
            "R/s calibrés ou ajustement fixé test indisponibles "
            "(référence non identifiable)", zero_fuite=True)
    evaluees = [t for t in trajectoires
                if t.get("erreur") is not None]
    if not evaluees:
        return _bloc_calibration_non_validee(
            "aucune trajectoire test évaluable pour l'inversion D",
            zero_fuite=True)
    erreurs = np.asarray([abs(t["erreur"]) for t in evaluees])
    mae_D = float(np.mean(erreurs))
    d_decl = np.asarray([t["D_declare"] for t in evaluees])
    d_est = np.asarray([t["D_estime"] for t in evaluees])
    ss_tot_D = float(np.sum((d_decl - np.mean(d_decl)) ** 2))
    r2_D = (float(1.0 - np.sum((d_decl - d_est) ** 2) / ss_tot_D)
            if ss_tot_D > 0 else None)
    mae_nul = float(np.mean(np.abs(d_decl - float(D_nul_moyenne))))
    mae_ref = float(np.mean(np.abs(d_decl - float(R_cal))))
    # R² ln u test contre nul intercept seul par condition.
    ss_nul = 0.0
    for g in sorted(set(groupes_test.tolist())):
        y = ln_u_test[groupes_test == g]
        ss_nul += float(np.sum((y - np.mean(y)) ** 2))
    ss_modele = float(len(ln_u_test) * float(rmse_fixe_test) ** 2)
    r2_ln_u = float(1.0 - ss_modele / ss_nul) if ss_nul > 0 else None
    # IC95 bootstrap de mae_D, trajectoires rééchantillonnées.
    rng = np.random.default_rng(int(seed) + 1)
    n_boot = int(SEUILS_CALIBRATION_HORS_ECHANTILLON["n_boot"])
    tirages = rng.choice(len(erreurs), size=(n_boot, len(erreurs)),
                         replace=True)
    maes = np.mean(erreurs[tirages], axis=1)
    bas, haut = np.percentile(maes, [2.5, 97.5])
    metriques = {
        "source_calibration": source,
        "r2_test_ln_u": r2_ln_u,
        "r2_test_D": r2_D,
        "mae_D": mae_D,
        "mae_D_nul_moyenne_D_plan": mae_nul,
        "D_nul_moyenne_plan": float(D_nul_moyenne),
        "mae_D_reference_R_calibre": mae_ref,
        "reduction_mae_vs_nul": (
            float(1.0 - mae_D / mae_nul) if mae_nul > 0 else None),
        "reduction_mae_vs_reference": (
            float(1.0 - mae_D / mae_ref) if mae_ref > 0 else None),
        "ic95_bootstrap_R": bootstrap_R.get("ic95_R_bootstrap"),
        "largeur_ic95_bootstrap_R": bootstrap_R.get(
            "largeur_ic95_R"),
        "taux_identifiabilite_bootstrap_R": bootstrap_R.get(
            "taux_identifiabilite"),
        "bootstrap_R_detail": bootstrap_R,
        "ic95_bootstrap_mae_D": [float(bas), float(haut)],
        "largeur_ic95_bootstrap_mae_D": float(haut - bas),
        "trajectoires_test_evaluables": len(evaluees),
        "n_test": int(len(ln_u_test)),
        "unite_mae_D": "unités D déclarées du domaine nommé "
                       "(axe de moment p si D = p)",
        "intercepts_test": "réajustés par condition (nuisance "
                           "déclarée) ; R² = structure de pente, "
                           "pas prédiction absolue de u",
    }
    seuils_v = SEUILS_CALIBRATION_HORS_ECHANTILLON["validee"]
    seuils_f = SEUILS_CALIBRATION_HORS_ECHANTILLON["fragile"]
    specs = [
        ("r2_test_ln_u", r2_ln_u, ">=", "r2_test_ln_u_min"),
        ("r2_test_D", r2_D, ">=", "r2_test_D_min"),
        ("mae_D", mae_D, "<=", "mae_D_max"),
        ("reduction_mae_vs_nul",
         metriques["reduction_mae_vs_nul"], ">=",
         "reduction_mae_vs_nul_min"),
        ("reduction_mae_vs_reference",
         metriques["reduction_mae_vs_reference"], ">=",
         "reduction_mae_vs_reference_min"),
        ("largeur_ic95_bootstrap_R",
         metriques["largeur_ic95_bootstrap_R"], "<=",
         "largeur_ic95_bootstrap_R_max"),
        ("largeur_ic95_bootstrap_mae_D",
         metriques["largeur_ic95_bootstrap_mae_D"], "<=",
         "largeur_ic95_bootstrap_mae_D_max"),
        ("taux_identifiabilite_bootstrap_R",
         metriques["taux_identifiabilite_bootstrap_R"], ">=",
         "taux_identifiabilite_bootstrap_R_min"),
        ("trajectoires_test_evaluables", len(evaluees), ">=",
         "trajectoires_test_min"),
    ]
    criteres, manques_v, manques_f = {}, [], []
    for nom, valeur, sens, cle in specs:
        if valeur is None or not math.isfinite(float(valeur)):
            verdict = "INDISPONIBLE"
            manques_v.append(nom)
            manques_f.append(nom)
        else:
            ok_v = (float(valeur) >= seuils_v[cle] if sens == ">="
                    else float(valeur) <= seuils_v[cle])
            ok_f = (float(valeur) >= seuils_f[cle] if sens == ">="
                    else float(valeur) <= seuils_f[cle])
            verdict = ("VALIDEE" if ok_v else
                       "FRAGILE" if ok_f else "ECHEC")
            if not ok_v:
                manques_v.append(nom)
            if not ok_f:
                manques_f.append(nom)
        criteres[nom] = {
            "valeur": (float(valeur) if valeur is not None
                       else None),
            "sens": sens, "seuil_validee": seuils_v[cle],
            "seuil_fragile": seuils_f[cle], "verdict": verdict}
    if not manques_v:
        statut = "CALIBREE_VALIDEE_HORS_ECHANTILLON"
        raisons = ["tous les critères gelés validée passés, zéro "
                   "fuite, tenu existant : stabilité hors "
                   "échantillon dans le domaine nommé seulement"]
    elif not manques_f:
        statut = "CALIBREE_FRAGILE"
        raisons = ["tenue et zéro fuite, planchers fragiles "
                   "passés, critères validée manqués : %s"
                   % ", ".join(manques_v)]
    else:
        statut = "NON_VALIDEE"
        raisons = ["planchers fragiles manqués ou métriques "
                   "indisponibles : %s" % ", ".join(manques_f)]
    return {
        "statut": statut,
        "seuils_geles": SEUILS_CALIBRATION_HORS_ECHANTILLON,
        "zero_fuite_etabli": True, "tenu_existant": True,
        "metriques": metriques, "criteres": criteres,
        "criteres_validee_manques": manques_v,
        "criteres_fragile_manques": manques_f,
        "raisons": raisons,
        "note": "statut gradué hors échantillon, domaine nommé "
                "seulement ; ni loi, ni référence 4, ni régime, "
                "ni prédiction supérieure ; verdict_regime None, "
                "prediction NON_DEMONTREE inchangés"}


def _conditions_operateur(cfg):
    """(R, s, description) de l'opérateur déclaré, ou (None, raison)."""
    op = cfg.get("operateur")
    if not isinstance(op, dict):
        return None, "opérateur/interaction non déclaré"
    if not str(op.get("provenance") or "").strip():
        return None, "opérateur sans provenance déclarée"
    if op.get("type") == "puissance":
        try:
            p = float(op.get("ordre"))
        except (TypeError, ValueError):
            return None, "ordre d'opérateur illisible"
        if not math.isfinite(p) or p <= 2.0:
            return None, "ordre d'opérateur puissance requis > 2"
        R = 2.0 * p / (p - 2.0)
        s = (p - 2.0) / 2.0
        return ({"R": R, "s": s, "type": "puissance", "ordre": p,
                 "provenance": op["provenance"],
                 "formule": "R=2p/(p-2), s=(p-2)/2, exposant "
                            "s(R-D) ; aucune référence figée"},
                None)
    if op.get("reference") is not None:
        try:
            R = float(op["reference"])
            s = float(op.get("pente_s", 1.0))
        except (TypeError, ValueError):
            return None, "référence/pente d'opérateur illisible"
        if not (math.isfinite(R) and math.isfinite(s) and s != 0):
            return None, "référence/pente d'opérateur non finie"
        return ({"R": R, "s": s, "type": "reference_declaree",
                 "provenance": op["provenance"]}, None)
    return None, "opérateur sans type puissance ni référence déclarée"


def _conditions_calibration(calibration, input_sha256):
    """(référence calibrée, raison d'invalidité) — jeu A ≠ jeu B."""
    if not isinstance(calibration, dict):
        return None, "calibration externe absente"
    if not str(calibration.get("provenance") or "").strip() \
            or not str(calibration.get("domaine_validite")
                       or "").strip():
        return None, ("calibration sans provenance ou domaine de "
                      "validité")
    jeu_a = calibration.get("jeu_A") or {}
    sha_a = jeu_a.get("sha256") if isinstance(jeu_a, dict) else None
    if not sha_a:
        return None, "calibration sans SHA du jeu A d'apprentissage"
    if input_sha256 and str(sha_a) == str(input_sha256):
        return None, ("jeu A de calibration identique au jeu B "
                      "testé (même SHA) : séparation requise")
    bloc = calibration.get("tlog_conditions") \
        or calibration.get("tlog") or {}
    if not isinstance(bloc, dict):
        return None, "calibration sans bloc de référence"
    R = bloc.get("reference", bloc.get("d_ref"))
    s = bloc.get("pente_s", bloc.get("s", 1.0))
    if isinstance(R, dict):
        return None, ("référence calibrée par classe non applicable "
                      "au flot : référence scalaire requise")
    try:
        R, s = float(R), float(s)
        a = float(bloc["a"]) if bloc.get("a") is not None else None
    except (TypeError, ValueError):
        return None, "référence calibrée illisible"
    if not (math.isfinite(R) and math.isfinite(s) and s != 0):
        return None, "référence calibrée non finie"
    return ({"R": R, "s": s, "a": a,
             "provenance": calibration["provenance"],
             "domaine_validite": calibration["domaine_validite"],
             "jeu_A": jeu_a,
             "separation": "SHA jeu A distinct du jeu B ; distinct "
                           "ne prouve pas indépendance"}, None)


def conditions_tlog(header, mat, protocol=None, calibration=None,
                    protocol_sha256=None, calibration_sha256=None,
                    input_sha256=None, column=None, seed=0):
    """T_log sous conditions déclarées, ou calibré, ou refus nommé.

    Aucun domaine codé : opérateur, axe D, échelles b, observable
    et domaine viennent du protocole préenregistré de l'appelant.
    """
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if not isinstance(protocol, dict) \
            or protocol.get("preenregistre") is not True:
        raise ValueError(
            "conditions T_log : protocole préenregistré requis")
    domaine = protocol.get("domaine_nomme")
    if not domaine or not str(domaine).strip():
        raise ValueError(
            "conditions T_log : domaine_nomme requis (nommé par "
            "l'appelant, jamais par le moteur)")
    cfg = protocol.get("tlog_conditions")
    base = {"version": VERSION, "mode": "tlog_conditions_opt_in",
            "domaine_nomme": domaine,
            "protocole": {"protocol_id": protocol.get("protocol_id"),
                          "sha256": protocol_sha256,
                          "preenregistre": True},
            "formule": "ln u = c_condition + s(R-D) ln b ; tension "
                       "par D = s(D-R) ln(b_max/b_min), signe "
                       "seulement",
            "verdict_regime": None, "prediction": "NON_DEMONTREE",
            "tension_par_dimension": None,
            "statut_calibration_hors_echantillon": "NON_VALIDEE",
            "calibration_hors_echantillon":
                _bloc_calibration_non_validee(
                    "évaluation hors échantillon non établie"),
            "note": "référence de mécanisme déclaré ou calibration "
                    "externe jeu A/jeu B ; jamais de référence "
                    "figée, candidat conditionnel, pas un régime"}
    raisons = []
    if not isinstance(cfg, dict) or cfg.get("active") is not True:
        raisons.append("conditions T_log non activées/déclarées "
                       "dans le protocole")
        cfg = cfg if isinstance(cfg, dict) else {}
    colonnes = cfg.get("colonnes") or {}
    noms = {cle: colonnes.get(cle) for cle in
            ("dimension_espace", "echelle_b", "observable",
             "condition", "serie")}
    for cle in ("dimension_espace", "echelle_b", "observable"):
        if not noms[cle]:
            raisons.append("colonne %s non déclarée" % cle)
        elif noms[cle] not in header:
            raisons.append("colonne %s déclarée absente du tableau : "
                           "%r" % (cle, noms[cle]))
    for cle in ("condition", "serie"):
        if noms[cle] and noms[cle] not in header:
            raisons.append("colonne %s déclarée absente : %r"
                           % (cle, noms[cle]))
    if column and noms["observable"] and column != noms["observable"]:
        raise ValueError(
            "--column %r différent de l'observable déclaré %r"
            % (column, noms["observable"]))
    seuils = dict(CONDITIONS_TLOG_SEUILS_DEFAUT)
    seuils.update(cfg.get("seuils") or {})
    base["seuils_protocole"] = seuils
    base["colonnes_declarees"] = noms
    operateur, raison_op = _conditions_operateur(cfg)
    calibre, raison_cal = _conditions_calibration(
        calibration, input_sha256)
    mode = str(cfg.get("mode", "auto")).lower()
    if mode not in ("auto", "mecanisme", "calibration"):
        raisons.append("mode inconnu : %r" % mode)
    source = None
    if mode == "mecanisme":
        source = ("mecanisme", operateur) if operateur else None
    elif mode == "calibration":
        source = ("calibration", calibre) if calibre else None
    elif operateur:
        source = ("mecanisme", operateur)
    elif calibre:
        source = ("calibration", calibre)
    if source is None:
        raisons.append("référence absente : %s ; %s"
                       % (raison_op, raison_cal))
    if raisons:
        base["calibration_hors_echantillon"] = \
            _bloc_calibration_non_validee(
                "refus conditions absentes ou séparation A/B "
                "non établie : " + " ; ".join(raisons))
        base.update({"statut": "REFUSE_CONDITIONS_ABSENTES",
                     "raisons_refus": raisons,
                     "operateur_declare": operateur,
                     "calibration_valide": calibre is not None})
        return base
    D = mat[:, header.index(noms["dimension_espace"])]
    b = mat[:, header.index(noms["echelle_b"])]
    u = mat[:, header.index(noms["observable"])]
    groupes = (mat[:, header.index(noms["condition"])]
               if noms["condition"] else D.copy())
    conditions = {
        "operateur_ou_calibration": source[0],
        "axe_dimension_espace": {
            "colonne": noms["dimension_espace"],
            "valeurs_distinctes": sorted(set(D.tolist())),
            "n_distinctes": len(set(D.tolist()))},
        "multi_echelles_b": {
            "colonne": noms["echelle_b"],
            "valeurs_distinctes": sorted(set(b.tolist())),
            "n_distinctes": len(set(b.tolist())),
            "span_ln_b": float(np.log(b.max() / b.min()))
            if (b > 0).all() else None},
        "observable": noms["observable"],
        "condition": noms["condition"],
    }
    base["conditions_declarees"] = conditions
    defauts = []
    if not (np.isfinite(D).all() and np.isfinite(b).all()
            and np.isfinite(u).all()):
        defauts.append("valeurs non finies dans D, b ou observable")
    if (b <= 0).any():
        defauts.append("échelles b <= 0 : ln b non défini")
    if (u <= 0).any():
        defauts.append("observable <= 0 : ln u non défini")
    if conditions["axe_dimension_espace"]["n_distinctes"] \
            < int(seuils["min_dimensions"]):
        defauts.append(
            "axe dimension d'espace insuffisant : %d valeurs "
            "distinctes < %d (sans axe, seul R-D existe)"
            % (conditions["axe_dimension_espace"]["n_distinctes"],
               int(seuils["min_dimensions"])))
    if conditions["multi_echelles_b"]["n_distinctes"] \
            < int(seuils["min_echelles"]):
        defauts.append("multi-échelles insuffisantes : %d < %d"
                       % (conditions["multi_echelles_b"]
                          ["n_distinctes"],
                          int(seuils["min_echelles"])))
    span = conditions["multi_echelles_b"]["span_ln_b"]
    if span is None or span < float(seuils["span_ln_b_min"]):
        defauts.append("span ln b insuffisant : %s < %.3g"
                       % (span, float(seuils["span_ln_b_min"])))
    base["qualification"] = qualification(
        header, mat, column=noms["observable"])
    if not base["qualification"].get("qualifie"):
        defauts.append("non qualifié avant mesure")
    # Garde m : obligatoire si une série (d par embedding) est
    # déclarée ; sinon nommée non applicable, d n'étant pas estimé.
    if noms["serie"]:
        garde = alerte_seuil4_gardee(
            x=mat[:, header.index(noms["serie"])],
            n_null=int(cfg.get("n_null_garde_m", 5)),
            seed=int(protocol.get("seed", seed)),
            nulls=("blanc", "iaaft"))
        base["garde_m"] = {
            "applicable": True, "colonne_serie": noms["serie"],
            "statut": garde["statut"],
            "declaration_statut": garde["garde_m"]["statut"]}
        if garde["garde_m"]["statut"] != "D_NE_SUIT_PAS_M":
            # Conditions déclarées mais bloquées par la garde :
            # NON_DEMONTRE, pas un refus de conditions absentes.
            base["calibration_hors_echantillon"] = \
                _bloc_calibration_non_validee(
                    "garde m bloque : gradué non établi")
            base.update({
                "statut": "TLOG_NON_DEMONTRE",
                "source_reference": source[0],
                "echecs": ["garde artefact m : %s, T_log bloqué"
                           % garde["garde_m"]["statut"]],
                "raison": "garde m bloque la lecture T_log"})
            return base
    else:
        base["garde_m"] = {
            "applicable": False,
            "statut": "NON_APPLICABLE_OBSERVABLE_FLOT_DECLARE",
            "raison": "aucune série déclarée, d n'est pas estimé "
                      "par reconstruction ; déclarer colonnes.serie "
                      "pour appliquer la garde m"}
    if defauts:
        base["calibration_hors_echantillon"] = \
            _bloc_calibration_non_validee(
                "refus conditions : " + " ; ".join(defauts))
        base.update({"statut": "REFUSE_CONDITIONS_ABSENTES",
                     "raisons_refus": defauts,
                     "source_reference": source[0]})
        return base
    ln_b, ln_u = np.log(b), np.log(u)
    correction = bool((cfg.get("correction_non_lineaire") or {})
                      .get("active"))
    a_declare = (cfg.get("correction_non_lineaire") or {}).get("a")
    ref = source[1]
    libre = conditions_tlog_ajuster(
        D, ln_b, ln_u, groupes, correction=correction)
    fixe = conditions_tlog_ajuster(
        D, ln_b, ln_u, groupes, correction=correction,
        R_fixe=ref["R"], s_fixe=ref["s"],
        a_fixe=(ref.get("a") if ref.get("a") is not None
                else a_declare))
    rmse_pentes = _conditions_pentes_libres(D, ln_b, ln_u, groupes)
    ratio_libre = libre["rmse"] / max(rmse_pentes, 1e-300)
    ratio_fixe = fixe["rmse"] / max(libre["rmse"], 1e-300)
    # Jackknife par condition de R libre (linéaire seulement).
    ic_R = None
    if not correction and libre["R"] is not None:
        valeurs = []
        for g in sorted(set(groupes.tolist())):
            masque = groupes != g
            if len(set(D[masque].tolist())) >= 3:
                essai = conditions_tlog_ajuster(
                    D[masque], ln_b[masque], ln_u[masque],
                    groupes[masque])
                if essai["R"] is not None \
                        and abs(essai["s"]) >= float(
                            seuils["s_abs_min"]):
                    valeurs.append(essai["R"])
        if len(valeurs) >= 4:
            m = len(valeurs)
            se = float(np.sqrt((m - 1) * np.sum(
                (np.asarray(valeurs) - np.mean(valeurs)) ** 2)))
            ic_R = [float(libre["R"] - 1.96 * se),
                    float(libre["R"] + 1.96 * se)]
    if abs(libre["s"]) < float(seuils["s_abs_min"]):
        libre = dict(libre, R=None, R_non_identifiable=True)
    echecs = []
    if libre["R"] is None or abs(libre["s"]) < float(
            seuils["s_abs_min"]):
        echecs.append(
            "pente s libre %.4g sous le plancher %.3g : référence "
            "non identifiable, leurre sans axe possible"
            % (libre["s"], float(seuils["s_abs_min"])))
    elif abs(libre["R"] - ref["R"]) > float(
            seuils["tolerance_reference"]):
        echecs.append("R libre %.4f hors tolérance %.3g de la "
                      "référence déclarée/calibrée %.4f"
                      % (libre["R"],
                         float(seuils["tolerance_reference"]),
                         ref["R"]))
    if abs(libre["s"] - ref["s"]) > float(seuils["tolerance_pente_s"]):
        echecs.append("pente s libre %.4f hors tolérance %.3g de "
                      "%.4f" % (libre["s"],
                                float(seuils["tolerance_pente_s"]),
                                ref["s"]))
    if ratio_libre > float(
            seuils["rmse_ratio_libre_pentes_libres_max"]):
        echecs.append(
            "RMSE libre %.4f = %.2f fois les pentes libres par D "
            "(max %.3g) : le flot ne suit pas s(R-D)"
            % (libre["rmse"], ratio_libre,
               float(seuils["rmse_ratio_libre_pentes_libres_max"])))
    if ratio_fixe > float(seuils["rmse_ratio_fixe_libre_max"]):
        echecs.append("RMSE référence fixée %.2f fois le libre "
                      "(max %.3g)" % (ratio_fixe, float(
                          seuils["rmse_ratio_fixe_libre_max"])))
    tenu = not echecs
    base.update({
        "statut": (("TLOG_CONDITIONS_TENUES_MECANISME"
                    if source[0] == "mecanisme" else
                    "TLOG_EVALUE_CALIBRE_DOMAINE_NOMME")
                   if tenu else "TLOG_NON_DEMONTRE"),
        "source_reference": source[0],
        "reference_declaree_ou_calibree": ref,
        "calibration_sha256": calibration_sha256,
        "correction_non_lineaire": correction,
        "ajustement_libre": libre,
        "ajustement_reference_fixee": fixe,
        "rmse_pentes_libres_par_D": rmse_pentes,
        "rmse_ratio_libre_pentes_libres": float(ratio_libre),
        "rmse_ratio_fixe_libre": float(ratio_fixe),
        "ic95_R_jackknife_conditions": ic_R,
        "echecs": echecs,
        "n_lignes": int(len(D)),
    })
    if tenu:
        base["tension_par_dimension"] = {
            str(d): {
                "D": float(d),
                "tension": float(ref["s"] * (d - ref["R"]) * span),
                "signe": ("saturation" if d < ref["R"] else
                          "divergence" if d > ref["R"] else
                          "transition"),
                "ln_b_span": float(span)}
            for d in sorted(set(D.tolist()))}
        base["raison"] = (
            "conditions déclarées tenues, référence %s, garde-fous "
            "passés ; tension conditionnelle au mécanisme/"
            "calibration nommé, pas une loi universelle"
            % source[0])
    else:
        base["raison"] = ("conditions déclarées mais flot non "
                          "conforme aux garde-fous gelés : "
                          "T_log non démontré")
    # Statut gradué B : calibration externe seulement. Mécanisme
    # déclaré = pas une calibration hors échantillon, nommé.
    if source[0] != "calibration":
        bloc_gradue = _bloc_calibration_non_validee(
            "source mécanisme déclaré : référence déclarée, pas "
            "calibrée hors échantillon ; utiliser une calibration "
            "externe jeu A/jeu B ou --calibration-d")
    elif correction:
        bloc_gradue = _bloc_calibration_non_validee(
            "correction non linéaire active : inversion D par "
            "pente linéaire non applicable, gradué non établi",
            zero_fuite=True)
    else:
        graine = int(protocol.get("seed", seed)) + 20261228
        trajectoires = _trajectoires_inversion_D(
            D, ln_b, ln_u, groupes, ref["R"], ref["s"],
            seuils["min_echelles"], seuils["span_ln_b_min"], b=b)
        base["D_estime_trajectoires"] = trajectoires
        bloc_gradue = statut_calibration_hors_echantillon(
            tenu=tenu, zero_fuite=True, R_cal=ref["R"],
            s_cal=ref["s"], D_test=D, ln_b_test=ln_b,
            ln_u_test=ln_u, groupes_test=groupes,
            trajectoires=trajectoires,
            D_nul_moyenne=float(np.mean(
                sorted(set(D.tolist())))),
            rmse_fixe_test=fixe["rmse"],
            bootstrap_R=_bootstrap_R_grappes(
                D, ln_b, ln_u, groupes, seuils["s_abs_min"],
                graine,
                n_boot=SEUILS_CALIBRATION_HORS_ECHANTILLON[
                    "n_boot"]),
            seed=graine,
            source="calibration externe jeu A (SHA distinct du "
                   "jeu B exigé), évaluée jeu B ; bootstrap R "
                   "sur conditions B, lignes A non fournies")
    base["calibration_hors_echantillon"] = bloc_gradue
    base["statut_calibration_hors_echantillon"] = bloc_gradue[
        "statut"]
    return base


def route_tlog_conditions(argv=None):
    """Route opt-in --tlog-conditions, protocole JSON requis."""
    ap = argparse.ArgumentParser(
        description="Conditions T_log : opérateur/axe D/"
                    "multi-échelles déclarés ou calibration "
                    "externe jeu A/jeu B, refus sinon",
        allow_abbrev=False)
    ap.add_argument("--input", required=True)
    ap.add_argument("--column")
    ap.add_argument("--protocol", required=True)
    ap.add_argument("--calibration")
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    try:
        protocol, protocol_sha = _portes_lire_json(
            q.protocol, "protocole")
        calibration, calibration_sha = (None, None)
        if q.calibration:
            calibration, calibration_sha = _portes_lire_json(
                q.calibration, "calibration")
        input_sha = hashlib.sha256(
            pathlib.Path(q.input).read_bytes()).hexdigest()
        out = conditions_tlog(
            header, mat, protocol=protocol,
            calibration=calibration, protocol_sha256=protocol_sha,
            calibration_sha256=calibration_sha,
            input_sha256=input_sha, column=q.column)
    except (ValueError, OSError) as exc:
        ap.error(str(exc))
    out["source"] = q.input
    out["input_sha256"] = input_sha
    out["provenance"] = (
        "fichier fourni par l'appelant ; protocole et calibration "
        "externes hachés, opérateur/axe/échelles/domaine déclarés "
        "par l'appelant, aucune donnée ni référence embarquée")
    emettre(out, q.output)
    if out.get("statut") == "REFUSE_CONDITIONS_ABSENTES":
        return 2
    q_qualif = out.get("qualification") or {}
    return 0 if q_qualif.get("qualifie", True) else 2


def conditions_tlog_autotest():
    """Autotest logiciel conditions T_log, aucun verdict scientifique."""
    rng = np.random.default_rng(20261228)
    Ds = [2.0, 3.0, 3.5, 4.0, 4.5, 5.0]
    bs = [1.0, 2.0, 4.0, 8.0, 16.0, 32.0]
    lignes, cond = [], 0
    for D in Ds:
        for u0 in (0.05, 0.8):
            cond += 1
            for b in bs:
                u = u0 * b ** (4.0 - D) * float(
                    np.exp(rng.normal(0, 0.02)))
                lignes.append([D, b, u, cond])
    mat = np.asarray(lignes, dtype=float)
    header = ["D", "b", "u", "condition"]
    protocole = {
        "protocol_id": "autotest", "preenregistre": True,
        "domaine_nomme": "flot_synthetique_autotest", "seed": 3,
        "tlog_conditions": {
            "active": True, "mode": "auto",
            "colonnes": {"dimension_espace": "D", "echelle_b": "b",
                         "observable": "u", "condition": "condition"},
            "operateur": {"type": "puissance", "ordre": 4,
                          "provenance": "autotest logiciel"},
            "seuils": {"tolerance_reference": 0.05,
                       "tolerance_pente_s": 0.10}}}
    tenu = conditions_tlog(header, mat, protocol=protocole,
                           input_sha256="b" * 64, column="u")
    sans = json.loads(json.dumps(protocole))
    del sans["tlog_conditions"]["operateur"]
    refuse = conditions_tlog(header, mat, protocol=sans,
                             input_sha256="b" * 64, column="u")
    calibration = {
        "provenance": "autotest jeu A", "domaine_validite": "autotest",
        "jeu_A": {"id": "A", "sha256": "a" * 64},
        "tlog_conditions": {"reference": 4.0, "pente_s": 1.0}}
    calibre = conditions_tlog(header, mat, protocol=sans,
                              calibration=calibration,
                              input_sha256="b" * 64, column="u")
    meme_jeu = conditions_tlog(
        header, mat, protocol=sans, calibration=calibration,
        input_sha256="a" * 64, column="u")
    leurre_mat = mat.copy()
    leurre_mat[:, 2] = 0.2 * leurre_mat[:, 1] ** 0.3
    leurre = conditions_tlog(header, leurre_mat, protocol=protocole,
                             input_sha256="c" * 64, column="u")
    tests = {
        "mecanisme_tenu": tenu["statut"]
        == "TLOG_CONDITIONS_TENUES_MECANISME",
        "reference_retrouvee": abs(
            tenu["ajustement_libre"]["R"] - 4.0) <= 0.05,
        "refus_sans_conditions_ni_calibration": (
            refuse["statut"] == "REFUSE_CONDITIONS_ABSENTES"
            and refuse["tension_par_dimension"] is None),
        "calibre_hors_conditions": calibre["statut"]
        == "TLOG_EVALUE_CALIBRE_DOMAINE_NOMME",
        "meme_jeu_A_B_refuse": meme_jeu["statut"]
        == "REFUSE_CONDITIONS_ABSENTES",
        "leurre_sans_reference_non_demontre": leurre["statut"]
        == "TLOG_NON_DEMONTRE",
        "garde_m_non_applicable_nommee": tenu["garde_m"]["statut"]
        == "NON_APPLICABLE_OBSERVABLE_FLOT_DECLARE",
        "verdict_prudent_none": tenu["verdict_regime"] is None,
        "gradue_calibre_validee": calibre[
            "statut_calibration_hors_echantillon"]
        == "CALIBREE_VALIDEE_HORS_ECHANTILLON",
        "gradue_mecanisme_non_validee": tenu[
            "statut_calibration_hors_echantillon"] == "NON_VALIDEE",
        "gradue_meme_jeu_non_validee": meme_jeu[
            "statut_calibration_hors_echantillon"] == "NON_VALIDEE",
        "gradue_verrous": (
            calibre["verdict_regime"] is None
            and calibre["prediction"] == "NON_DEMONTREE"
            and "loi" not in calibre
            and "reference4" not in calibre),
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests,
            "scope": "conditions_tlog_logiciel_seulement"}
