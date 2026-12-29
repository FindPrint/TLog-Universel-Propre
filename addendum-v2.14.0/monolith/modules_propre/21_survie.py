# Survie opt-in --survie — durée/événement, censure à droite.
# Réécriture propre depuis la spécification durée/événement
# (protocole gelé checkpoints/survie/PROTOCOLE_GELE_SURVIE.md),
# aucun code externe copié, aucun domaine, aucune constante
# calibrée : Kaplan-Meier, log-rank, Cox propre numpy (Efron),
# baselines KM global / exponentielle constante, métriques hors
# échantillon. Descriptif, non certifié, jamais diagnostic,
# verdict_regime None, prediction NON_DEMONTREE toujours ici.

SURVIE_N_MIN = 30
SURVIE_N_MAX = 20000
SURVIE_EVENEMENTS_MIN = 5
SURVIE_GROUPE_N_MIN = 10
SURVIE_GROUPE_FRAC_MIN = 0.05
SURVIE_EVENEMENTS_PAR_PARAMETRE = 10
SURVIE_PARAMETRES_MAX = 20


def _survie_gammaincc(a, x):
    """Gamma régularisée supérieure Q(a,x), série / fraction continue."""
    if x < 0 or a <= 0:
        return None
    if x == 0:
        return 1.0
    gln = math.lgamma(a)
    if x < a + 1.0:
        ap, somme, delta = a, 1.0 / a, 1.0 / a
        for _ in range(1000):
            ap += 1.0
            delta *= x / ap
            somme += delta
            if abs(delta) < abs(somme) * 1e-15:
                break
        return max(0.0, min(1.0, 1.0 - somme * math.exp(
            -x + a * math.log(x) - gln)))
    tiny = 1e-300
    b, c, d = x + 1.0 - a, 1.0 / tiny, 1.0 / (x + 1.0 - a)
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return max(0.0, min(1.0, math.exp(-x + a * math.log(x) - gln) * h))


def _survie_chi2_sf(x, df):
    """Survie chi2 asymptotique, nommée comme approximation."""
    if x is None or df <= 0:
        return None
    return _survie_gammaincc(df / 2.0, max(0.0, x) / 2.0)


def _survie_z(alpha):
    """Quantile normal bilatéral au niveau alpha déclaré."""
    from statistics import NormalDist
    return float(NormalDist().inv_cdf(1.0 - alpha / 2.0))


def _survie_km(durees, evenements, alpha=0.05):
    """Kaplan-Meier : table, médiane, jalons, fonction S(t)."""
    t = np.asarray(durees, dtype=float)
    e = np.asarray(evenements, dtype=int)
    temps_evt = np.sort(np.unique(t[e == 1]))
    z = _survie_z(alpha)
    table, survie, var_somme = [], 1.0, 0.0
    for tt in temps_evt:
        a_risque = int(np.sum(t >= tt))
        d = int(np.sum((t == tt) & (e == 1)))
        c = int(np.sum((t == tt) & (e == 0)))
        if a_risque > d:
            var_somme += d / (a_risque * (a_risque - d))
        survie *= 1.0 - d / a_risque
        if 0.0 < survie < 1.0 and var_somme > 0:
            sigma = math.sqrt(var_somme) / abs(math.log(survie))
            bas = survie ** math.exp(z * sigma)
            haut = survie ** math.exp(-z * sigma)
        elif survie == 0.0:
            bas, haut = 0.0, None
        else:
            bas, haut = survie, survie
        table.append({
            "temps": float(tt), "a_risque": a_risque,
            "evenements": d, "censures": c, "survie": float(survie),
            "ic_bas": _fini_ou_none(bas), "ic_haut": _fini_ou_none(haut),
            "queue_fragile_moins_10_a_risque": bool(a_risque < 10)})
    mediane = next((r["temps"] for r in table if r["survie"] <= 0.5),
                   None)

    def s_a(x):
        """S(x) en escalier, None au-delà du suivi maximal."""
        if x > float(np.max(t)):
            return None
        s = 1.0
        for r in table:
            if r["temps"] <= x:
                s = r["survie"]
            else:
                break
        return float(s)

    jalons = []
    if len(temps_evt):
        for q in (0.25, 0.5, 0.75):
            tq = float(np.quantile(t[e == 1], q))
            jalons.append({
                "quantile_durees_evenement": q, "temps": tq,
                "survie": s_a(tq),
                "a_risque": int(np.sum(t >= tq)),
                "queue_fragile_moins_10_a_risque":
                    bool(np.sum(t >= tq) < 10)})
    return {"table": table, "mediane": mediane,
            "mediane_statut": ("atteinte" if mediane is not None else
                               "non_atteinte_dans_le_suivi_observe"),
            "jalons_quantiles_evenement": jalons,
            "n": int(len(t)), "evenements": int(np.sum(e)),
            "censures": int(np.sum(1 - e)),
            "suivi_max": float(np.max(t)) if len(t) else None,
            "_s_a": s_a}


def _survie_rmst(km, tau):
    """Aire sous KM jusqu'à tau, sans extrapolation."""
    if tau is None or tau > km["suivi_max"]:
        return None
    aire, t_prec, s_prec = 0.0, 0.0, 1.0
    for r in km["table"]:
        if r["temps"] > tau:
            break
        aire += s_prec * (r["temps"] - t_prec)
        t_prec, s_prec = r["temps"], r["survie"]
    return float(aire + s_prec * (tau - t_prec))


def _survie_logrank(durees, evenements, groupes):
    """Log-rank k groupes : chi2 asymptotique, aucun verdict codé."""
    t = np.asarray(durees, dtype=float)
    e = np.asarray(evenements, dtype=int)
    modalites = sorted(set(groupes))
    k = len(modalites)
    idx = np.array([modalites.index(g) for g in groupes])
    temps_evt = np.sort(np.unique(t[e == 1]))
    n_g = np.zeros((k, len(temps_evt)))
    d_g = np.zeros((k, len(temps_evt)))
    for j in range(k):
        t_g = np.sort(t[idx == j])
        n_g[j] = len(t_g) - np.searchsorted(t_g, temps_evt,
                                            side="left")
        evt_g = t[(idx == j) & (e == 1)]
        pos = np.searchsorted(temps_evt, evt_g)
        np.add.at(d_g[j], pos, 1.0)
    n_r = n_g.sum(axis=0)
    d = d_g.sum(axis=0)
    valide = (n_r > 1) & (d > 0)
    n_g, d_g, n_r, d = n_g[:, valide], d_g[:, valide], \
        n_r[valide], d[valide]
    u = np.sum(d_g - d[None, :] * n_g / n_r[None, :], axis=1)
    facteur = d * (n_r - d) / (n_r ** 2 * (n_r - 1))
    v = np.diag(np.sum(facteur[None, :] * n_r[None, :] * n_g,
                       axis=1)) \
        - (n_g * facteur[None, :]) @ n_g.T
    u_red, v_red = u[:-1], v[:-1, :-1]
    try:
        chi2 = float(u_red @ np.linalg.solve(v_red, u_red))
    except np.linalg.LinAlgError:
        return None
    if not math.isfinite(chi2) or chi2 < 0:
        return None
    return {"statistique_chi2": chi2, "degres_liberte": k - 1,
            "p_asymptotique": _survie_chi2_sf(chi2, k - 1),
            "observes_moins_attendus": {
                modalites[j]: float(u[j]) for j in range(k)},
            "lecture": "association seulement, pas causalite, "
                       "aucun verdict d'effet au seuil"}


def _survie_cox(durees, evenements, X, noms, alpha=0.05):
    """Cox PH propre numpy : Newton, Efron, Breslow, Schoenfeld.

    Retourne dict ou None (abstention nommée par l'appelant).
    X standardisé en interne, coefficients par unité d'origine.
    """
    t = np.asarray(durees, dtype=float)
    e = np.asarray(evenements, dtype=int)
    X = np.asarray(X, dtype=float)
    n, p = X.shape
    moyennes, ecarts = X.mean(axis=0), X.std(axis=0)
    if np.any(ecarts <= 0) or not np.isfinite(X).all():
        return None
    Z = (X - moyennes) / ecarts
    ordre = np.argsort(-t, kind="stable")
    t_s, e_s, Z_s = t[ordre], e[ordre], Z[ordre]
    temps_evt = np.sort(np.unique(t[e == 1]))[::-1]
    # Bornes des ensembles à risque dans l'ordre décroissant.
    bornes = {float(tt): int(np.sum(t >= tt)) for tt in temps_evt}
    morts = {float(tt): np.flatnonzero((t_s == tt) & (e_s == 1))
             for tt in temps_evt}

    def loglik_grad_hess(beta):
        eta = np.clip(Z_s @ beta, -60.0, 60.0)
        w = np.exp(eta)
        cw = np.cumsum(w)
        cwx = np.cumsum(w[:, None] * Z_s, axis=0)
        cwxx = np.cumsum(w[:, None, None] * Z_s[:, :, None]
                         * Z_s[:, None, :], axis=0)
        ll, grad, hess = 0.0, np.zeros(p), np.zeros((p, p))
        for tt in temps_evt:
            b = bornes[float(tt)] - 1
            dm = morts[float(tt)]
            d = len(dm)
            ll += float(np.sum(eta[dm]))
            grad += np.sum(Z_s[dm], axis=0)
            w_d = float(np.sum(w[dm]))
            wx_d = np.sum(w[dm, None] * Z_s[dm], axis=0)
            wxx_d = np.sum(w[dm, None, None] * Z_s[dm, :, None]
                           * Z_s[dm, None, :], axis=0)
            for l in range(d):
                frac = l / d
                denom = cw[b] - frac * w_d
                moy = (cwx[b] - frac * wx_d) / denom
                cov = (cwxx[b] - frac * wxx_d) / denom \
                    - np.outer(moy, moy)
                ll -= math.log(denom)
                grad -= moy
                hess -= cov
        return ll, grad, hess

    beta = np.zeros(p)
    ll, grad, hess = loglik_grad_hess(beta)
    converge = False
    for _ in range(100):
        try:
            pas = np.linalg.solve(-hess, grad)
        except np.linalg.LinAlgError:
            return None
        if not np.isfinite(pas).all():
            return None
        facteur = 1.0
        for _ in range(50):
            candidat = beta + facteur * pas
            if np.max(np.abs(candidat)) > 20.0:
                return None  # séparation probable, abstention
            ll_c, grad_c, hess_c = loglik_grad_hess(candidat)
            if math.isfinite(ll_c) and ll_c >= ll - 1e-9:
                break
            facteur /= 2.0
        else:
            return None
        delta = np.max(np.abs(candidat - beta))
        beta, ll, grad, hess = candidat, ll_c, grad_c, hess_c
        # Gradient somme sur les evenements : plateau flottant
        # ~1e-6 observe, seuil 1e-4 + pas beta standardise 1e-8.
        if delta < 1e-8 and np.max(np.abs(grad)) < 1e-4:
            converge = True
            break
    if not converge:
        return None
    try:
        cov_beta = np.linalg.inv(-hess)
    except np.linalg.LinAlgError:
        return None
    se_std = np.sqrt(np.maximum(np.diag(cov_beta), 0.0))
    z = _survie_z(alpha)
    parametres = []
    for j, nom in enumerate(noms):
        b_orig = float(beta[j] / ecarts[j])
        se_orig = float(se_std[j] / ecarts[j])
        parametres.append({
            "parametre": nom, "beta_par_unite_origine": b_orig,
            "erreur_type": se_orig,
            "rapport_risque": float(math.exp(b_orig)),
            "ic_bas": float(math.exp(b_orig - z * se_orig)),
            "ic_haut": float(math.exp(b_orig + z * se_orig)),
            "z_wald": _fini_ou_none(b_orig / se_orig)
            if se_orig > 0 else None})
    # Hazard de base de Breslow (covariables à leur moyenne).
    eta = np.clip(Z @ beta, -60.0, 60.0)
    w = np.exp(eta)
    base, cumul = [], 0.0
    for tt in np.sort(np.unique(t[e == 1])):
        d = int(np.sum((t == tt) & (e == 1)))
        denom = float(np.sum(w[t >= tt]))
        cumul += d / denom
        base.append({"temps": float(tt),
                     "hazard_cumule_base": float(cumul),
                     "survie_base_moyenne_covariables":
                         float(math.exp(-cumul))})
    # Schoenfeld mis à l'échelle, approximation nommée.
    residus, temps_res = [], []
    for tt in np.sort(np.unique(t[e == 1])):
        risque = t >= tt
        moy = np.sum(w[risque, None] * Z[risque], axis=0) \
            / np.sum(w[risque])
        for i in np.flatnonzero((t == tt) & (e == 1)):
            residus.append(Z[i] - moy)
            temps_res.append(tt)
    residus = np.asarray(residus)
    m = len(residus)
    echelles = beta[None, :] + m * (residus @ cov_beta.T)
    rangs = np.argsort(np.argsort(temps_res)).astype(float)
    tests_ph, chi2_global = [], 0.0
    for j, nom in enumerate(noms):
        if np.std(echelles[:, j]) == 0:
            rho, chi2_j = 0.0, 0.0
        else:
            rho = float(np.corrcoef(echelles[:, j], rangs)[0, 1])
            chi2_j = float((m - 1) * rho ** 2)
        chi2_global += chi2_j
        tests_ph.append({"parametre": nom,
                         "correlation_rang_temps": rho,
                         "chi2_approx": chi2_j,
                         "p_approx": _survie_chi2_sf(chi2_j, 1)})
    p_global = _survie_chi2_sf(chi2_global, p)
    return {"parametres": parametres, "log_vraisemblance_partielle":
            float(ll), "n": int(n), "evenements": int(np.sum(e)),
            "egalites": "Efron", "hazard_base": "Breslow",
            "table_base": base,
            "schoenfeld": {
                "par_parametre": tests_ph,
                "chi2_global_approx": float(chi2_global),
                "degres_liberte": p, "p_global_approx": p_global,
                "methode": "residus de Schoenfeld mis a l'echelle, "
                           "correlation au rang du temps, "
                           "approximation chi2 nommee"},
            "risques_proportionnels_non_tenus_au_seuil_declare":
                bool(p_global is not None and p_global < alpha),
            "_beta_std": beta, "_moyennes": moyennes,
            "_ecarts": ecarts, "_base": base}


def _survie_risque_et_survie(cox, X, horizon):
    """Risque relatif et S(horizon|x) depuis un Cox entraîné."""
    X = np.asarray(X, dtype=float)
    Z = (X - cox["_moyennes"]) / cox["_ecarts"]
    eta = np.clip(Z @ cox["_beta_std"], -60.0, 60.0)
    risque = np.exp(eta)
    h0 = 0.0
    for r in cox["_base"]:
        if r["temps"] <= horizon:
            h0 = r["hazard_cumule_base"]
        else:
            break
    return risque, np.exp(-h0 * risque)


def _survie_concordance(durees, evenements, risques, seed=0):
    """Concordance de Harrell, définition des paires nommée."""
    t = np.asarray(durees, dtype=float)
    e = np.asarray(evenements, dtype=int)
    r = np.asarray(risques, dtype=float)
    n = len(t)
    if n <= 4000:
        evt = np.flatnonzero(e == 1)
        score, total = 0.0, 0
        for debut in range(0, len(evt), 256):
            bloc = evt[debut:debut + 256]
            comparable = t[None, :] > t[bloc, None]
            score += float(np.sum(comparable
                                  & (r[bloc, None] > r[None, :])))
            score += 0.5 * float(np.sum(comparable
                                        & (r[bloc, None]
                                           == r[None, :])))
            total += int(np.sum(comparable))
        if not total:
            return None, 0
        return float(score / total), total
    rng = np.random.default_rng(seed)
    evt = np.flatnonzero(e == 1)
    paires = []
    for _ in range(2000000):
        i = int(rng.choice(evt))
        j = int(rng.integers(0, n))
        if t[j] > t[i]:
            paires.append((i, j))
    if not paires:
        return None, 0
    score = 0.0
    for i, j in paires:
        score += 1.0 if r[i] > r[j] else 0.5 if r[i] == r[j] else 0.0
    return float(score / len(paires)), len(paires)


def _survie_brier_ipcw(t_test, e_test, s_pred, km_censure_train,
                       horizon):
    """Brier IPCW (Graf) à l'horizon, G estimé sur l'apprentissage."""
    def g_a(x, strict=False):
        s = 1.0
        for r in km_censure_train["table"]:
            if r["temps"] < x or (not strict and r["temps"] <= x):
                s = r["survie"]
            else:
                break
        return s
    g_h = g_a(horizon)
    if g_h < 0.05:
        return None
    total = 0.0
    for ti, ei, si in zip(t_test, e_test, s_pred):
        if ti <= horizon and ei == 1:
            g = g_a(ti, strict=True)
            if g < 0.05:
                return None
            total += (0.0 - si) ** 2 / g
        elif ti > horizon:
            total += (1.0 - si) ** 2 / g_h
        # censuré avant horizon : terme IPCW nul, dénominateur n
    return float(total / len(t_test))


def _survie_qualifier(header, lignes, duree, evenement, groupe,
                      id_col, covariables):
    """Qualification avant mesure : raisons ou données parsées."""
    raisons = []
    roles = [duree, evenement] + ([groupe] if groupe else []) \
        + ([id_col] if id_col else []) + list(covariables)
    if len(set(roles)) != len(roles):
        raisons.append("colonnes_declarees_reutilisees_pour_deux_roles")
    for col in roles:
        if col not in header:
            raisons.append("colonne_declaree_absente:%s" % col)
    if raisons:
        return raisons, None
    idx = {c: header.index(c) for c in roles}
    n = len(lignes)
    if n < SURVIE_N_MIN:
        raisons.append("n_inferieur_au_minimum:%d<%d"
                       % (n, SURVIE_N_MIN))
    if n > SURVIE_N_MAX:
        raisons.append("n_superieur_au_maximum_calcul:%d>%d"
                       % (n, SURVIE_N_MAX))
    durees, evenements, groupes, ids = [], [], [], []
    X = [[] for _ in covariables]
    vus_id, lignes_vues, doublons_lignes = set(), set(), 0
    for num, ligne in enumerate(lignes, start=2):
        if not ligne or all(not c.strip() for c in ligne):
            raisons.append("ligne_vide_non_compactee:%d" % num)
            continue
        if len(ligne) != len(header):
            raisons.append("colonnes_incoherentes_ligne:%d" % num)
            continue
        cellules = {c: ligne[idx[c]].strip() for c in roles}
        if any(v == "" for v in cellules.values()):
            raisons.append("cellule_requise_vide_ligne:%d" % num)
            continue
        cle = tuple(cellules[c] for c in roles)
        if cle in lignes_vues:
            doublons_lignes += 1
        lignes_vues.add(cle)
        try:
            d = float(cellules[duree])
            if not math.isfinite(d):
                raise ValueError
        except ValueError:
            raisons.append("duree_non_numerique_ou_non_finie_ligne:%d"
                           % num)
            continue
        if d < 0:
            raisons.append("duree_negative_ligne:%d" % num)
            continue
        try:
            ev = float(cellules[evenement])
        except ValueError:
            ev = None
        if ev not in (0.0, 1.0):
            raisons.append("evenement_hors_0_1_ligne:%d" % num)
            continue
        if id_col:
            if cellules[id_col] in vus_id:
                raisons.append("doublon_id:%s" % cellules[id_col])
                continue
            vus_id.add(cellules[id_col])
            ids.append(cellules[id_col])
        cov_ok = True
        for j, col in enumerate(covariables):
            try:
                v = float(cellules[col])
                if not math.isfinite(v):
                    raise ValueError
            except ValueError:
                raisons.append(
                    "covariable_non_numerique_ou_non_finie:%s_ligne:%d"
                    % (col, num))
                cov_ok = False
                break
            X[j].append(v)
        if not cov_ok:
            for j in range(len(covariables)):
                if len(X[j]) > len(durees):
                    X[j].pop()
            continue
        durees.append(d)
        evenements.append(int(ev))
        if groupe:
            groupes.append(cellules[groupe])
    if raisons:
        return sorted(set(raisons))[:50], None
    durees = np.asarray(durees, dtype=float)
    evenements = np.asarray(evenements, dtype=int)
    if int(np.sum(evenements)) < SURVIE_EVENEMENTS_MIN:
        raisons.append("evenements_inferieurs_au_minimum:%d<%d"
                       % (int(np.sum(evenements)),
                          SURVIE_EVENEMENTS_MIN))
    for j, col in enumerate(covariables):
        if float(np.std(X[j])) == 0.0:
            raisons.append("covariable_constante_refusee:%s" % col)
    modalites = sorted(set(groupes)) if groupe else []
    if groupe and len(modalites) < 2:
        raisons.append("groupe_moins_de_2_modalites")
    if raisons:
        return raisons, None
    details = {
        "n": int(n), "evenements": int(np.sum(evenements)),
        "censures_droite": int(np.sum(1 - evenements)),
        "taux_censure": float(np.mean(1 - evenements)),
        "durees_zero": int(np.sum(durees == 0)),
        "doublons_lignes_exactes_declares": int(doublons_lignes),
        "doublons_individus": ("verifies_par_id_aucun"
                               if id_col else
                               "non_verifiables_sans_id_declare"),
        "modalites_groupe": modalites,
        "censure": "a_droite_explicite_evenement_0",
        "hypothese_censure_independante":
            "declaree_non_verifiable_par_la_route",
        "hors_perimetre": ["censure_gauche_intervalle",
                           "risques_concurrents", "entree_tardive",
                           "evenements_recurrents"]}
    data = {"durees": durees, "evenements": evenements,
            "groupes": groupes if groupe else None,
            "X_cov": (np.asarray(X, dtype=float).T
                      if covariables else None),
            "details": details}
    return [], data


def _survie_matrice_modele(data, covariables, groupe_dans_cox,
                           modalites_ref=None):
    """Matrice Cox : covariables + indicatrices groupe si demandé."""
    blocs, noms = [], []
    if data["X_cov"] is not None:
        blocs.append(data["X_cov"])
        noms.extend(covariables)
    reference = None
    if groupe_dans_cox and data["groupes"] is not None:
        modalites = modalites_ref or sorted(set(data["groupes"]))
        reference = modalites[0]
        for mod in modalites[1:]:
            blocs.append(np.array(
                [1.0 if g == mod else 0.0
                 for g in data["groupes"]])[:, None])
            noms.append("groupe[%s vs %s]" % (mod, reference))
    if not blocs:
        return None, [], reference
    return np.hstack(blocs), noms, reference


def _survie_analyser(data, covariables=(), groupe_dans_cox=False,
                     alpha=0.05, horizon=None, tau=None, folds=5,
                     n_perm=0, seed=0, exchangeability="undeclared"):
    """Analyse descriptive complète depuis données qualifiées."""
    t, e = data["durees"], data["evenements"]
    groupes = data["groupes"]
    n = len(t)
    km_global = _survie_km(t, e, alpha)
    tau_eff = float(tau) if tau is not None else float(
        np.max(t[e == 1]))
    sortie = {
        "version": VERSION, "route": "--survie",
        "statut": "SURVIE_DESCRIPTIVE_NON_CERTIFIEE",
        "certification": "NON_CERTIFIE", "diagnostic": None,
        "verdict_regime": None, "prediction": "NON_DEMONTREE",
        "prediction_raison": "aucune porte hors echantillon a "
                             "domaine nomme dans cette route",
        "qualification": {"qualifie": True, **data["details"]},
        "alpha_intervalles": alpha,
        "kaplan_meier_global": {
            k: v for k, v in km_global.items() if not k.startswith("_")},
        "rmst": {"tau": tau_eff,
                 "tau_source": ("declare" if tau is not None else
                                "plus_grand_temps_evenement_observe"),
                 "valeur": _survie_rmst(km_global, tau_eff)},
        "baseline_exponentielle_constante": {
            "hazard": float(np.sum(e) / np.sum(t)) if np.sum(t) > 0
            else None,
            "lecture": "evenements_par_personne_temps, baseline "
                       "simple, pas un modele retenu"},
    }
    # Groupes : KM par modalité, anti-bord nommé.
    seuil_groupe = max(SURVIE_GROUPE_N_MIN,
                       int(math.ceil(SURVIE_GROUPE_FRAC_MIN * n)))
    groupes_qualifies = True
    if groupes is not None:
        par_groupe = {}
        for mod in sorted(set(groupes)):
            m = np.array([g == mod for g in groupes])
            km_g = _survie_km(t[m], e[m], alpha)
            petit = bool(np.sum(m) < seuil_groupe
                         or np.sum(e[m]) < SURVIE_EVENEMENTS_MIN)
            groupes_qualifies = groupes_qualifies and not petit
            par_groupe[mod] = {
                "n": int(np.sum(m)),
                "evenements": int(np.sum(e[m])),
                "petit_groupe_anti_bord": petit,
                "seuil_anti_bord_n": seuil_groupe,
                "kaplan_meier": {k: v for k, v in km_g.items()
                                 if not k.startswith("_")},
                "rmst_tau_commun": _survie_rmst(km_g, tau_eff)}
        sortie["par_groupe"] = par_groupe
        if groupes_qualifies:
            lr = _survie_logrank(t, e, groupes)
            if lr is None:
                sortie["logrank"] = {
                    "statut": "ABSTENTION_LOG_RANK_NON_ESTIMABLE"}
            else:
                if n_perm > 0:
                    if exchangeability != "iid":
                        lr["permutation"] = {
                            "statut": "NON_CALCULEE_SANS_IID_DECLARE"}
                    else:
                        rng = np.random.default_rng(seed)
                        etiquettes = np.asarray(groupes)
                        depasse = 0
                        for _ in range(n_perm):
                            perm = rng.permutation(etiquettes)
                            lr_p = _survie_logrank(
                                t, e, list(perm))
                            if lr_p and lr_p["statistique_chi2"] \
                                    >= lr["statistique_chi2"]:
                                depasse += 1
                        lr["permutation"] = {
                            "n_perm": int(n_perm), "seed": int(seed),
                            "p_permutation": (1 + depasse)
                            / (1 + n_perm),
                            "echangeabilite": "iid_declaree"}
                sortie["logrank"] = {"statut": "CALCULE", **lr}
        else:
            sortie["logrank"] = {
                "statut": "ABSTENTION_PETIT_GROUPE_ANTI_BORD",
                "seuil_anti_bord_n": seuil_groupe,
                "lecture": "KM par groupe descriptif etiquete, "
                           "aucun test sur groupe trop petit"}
    # Cox seulement si paramètres demandés explicitement.
    X, noms, reference = _survie_matrice_modele(
        data, list(covariables),
        groupe_dans_cox and groupes_qualifies)
    cox = None
    if groupe_dans_cox and groupes is not None \
            and not groupes_qualifies:
        sortie["cox"] = {
            "statut": "ABSTENTION_PETIT_GROUPE_ANTI_BORD"}
    elif X is None:
        sortie["cox"] = {
            "statut": "NON_DEMANDE",
            "lecture": "aucune covariable declaree et groupe non "
                       "entre dans Cox sans --groupe-dans-cox"}
    elif X.shape[1] > SURVIE_PARAMETRES_MAX:
        sortie["cox"] = {"statut": "ABSTENTION_TROP_DE_PARAMETRES",
                         "parametres": int(X.shape[1])}
    elif int(np.sum(e)) < SURVIE_EVENEMENTS_PAR_PARAMETRE * X.shape[1]:
        sortie["cox"] = {
            "statut": "ABSTENTION_EVENEMENTS_PAR_PARAMETRE",
            "evenements": int(np.sum(e)),
            "parametres": int(X.shape[1]),
            "garde": "evenements >= 10 par parametre, garde "
                     "descriptive classique, provenance nommee, "
                     "pas une constante de domaine"}
    else:
        cox = _survie_cox(t, e, X, noms, alpha)
        if cox is None:
            sortie["cox"] = {
                "statut": "ABSTENTION_COX_NON_CONVERGE_OU_SEPARATION"}
        else:
            sortie["cox"] = {
                "statut": "CALCULE",
                "reference_groupe": reference,
                **{k: v for k, v in cox.items()
                   if not k.startswith("_")},
                "lecture": "rapports de risque descriptifs, non "
                           "certifies, jamais diagnostic ; si "
                           "risques proportionnels non tenus, "
                           "moyenne temporelle descriptive"}
    # Hors échantillon : plis stratifiés événement.
    sortie["hors_echantillon"] = _survie_hors_echantillon(
        data, list(covariables),
        groupe_dans_cox and groupes_qualifies, alpha, horizon,
        folds, seed)
    return sortie


def _survie_hors_echantillon(data, covariables, groupe_dans_cox,
                             alpha, horizon, folds, seed):
    """Concordance + Brier IPCW modèle vs baselines, mêmes plis."""
    t, e = data["durees"], data["evenements"]
    n = len(t)
    rng = np.random.default_rng(seed)
    plis = [[] for _ in range(folds)]
    for classe in (0, 1):
        idx = np.flatnonzero(e == classe)
        rng.shuffle(idx)
        for k, part in enumerate(np.array_split(idx, folds)):
            plis[k].extend(part.tolist())
    risques_oos = np.full(n, np.nan)
    brier = {"modele_cox": [], "baseline_km_global": [],
             "baseline_exponentielle": []}
    poids = []
    horizons, plis_ok, abstentions = [], 0, []
    for k in range(folds):
        test = np.array(sorted(plis[k]), dtype=int)
        train = np.array([i for i in range(n) if i not in set(plis[k])],
                         dtype=int)
        if not len(test) or np.sum(e[train]) < SURVIE_EVENEMENTS_MIN:
            abstentions.append("pli_%d_sans_evenements" % k)
            continue
        h = float(horizon) if horizon is not None else float(
            np.median(t[train][e[train] == 1]))
        horizons.append(h)
        km_train = _survie_km(t[train], e[train], alpha)
        km_cens = _survie_km(t[train], 1 - e[train], alpha)
        s_base = km_train["_s_a"](h)
        lam = np.sum(e[train]) / np.sum(t[train]) \
            if np.sum(t[train]) > 0 else None
        s_exp = float(math.exp(-lam * h)) if lam else None
        if s_base is None or s_exp is None:
            abstentions.append("pli_%d_horizon_hors_support" % k)
            continue
        b_km = _survie_brier_ipcw(
            t[test], e[test], np.full(len(test), s_base), km_cens, h)
        b_exp = _survie_brier_ipcw(
            t[test], e[test], np.full(len(test), s_exp), km_cens, h)
        if b_km is None or b_exp is None:
            abstentions.append("pli_%d_brier_queue_censure" % k)
            continue
        # Modèle du pli, entraîné sur l'apprentissage seulement.
        sous = {"durees": t[train], "evenements": e[train],
                "groupes": ([data["groupes"][i] for i in train]
                            if data["groupes"] else None),
                "X_cov": (data["X_cov"][train]
                          if data["X_cov"] is not None else None)}
        modalites = sorted(set(data["groupes"])) \
            if data["groupes"] else None
        X_train, noms, _ = _survie_matrice_modele(
            sous, covariables, groupe_dans_cox, modalites)
        b_mod = None
        if X_train is not None and int(np.sum(e[train])) >= \
                SURVIE_EVENEMENTS_PAR_PARAMETRE * X_train.shape[1]:
            cox = _survie_cox(t[train], e[train], X_train, noms,
                              alpha)
            if cox is not None:
                sous_test = {
                    "groupes": ([data["groupes"][i] for i in test]
                                if data["groupes"] else None),
                    "X_cov": (data["X_cov"][test]
                              if data["X_cov"] is not None else None)}
                X_test, _, _ = _survie_matrice_modele(
                    sous_test, covariables, groupe_dans_cox,
                    modalites)
                risque, s_pred = _survie_risque_et_survie(
                    cox, X_test, h)
                risques_oos[test] = risque
                b_mod = _survie_brier_ipcw(
                    t[test], e[test], s_pred, km_cens, h)
        brier["baseline_km_global"].append(b_km * len(test))
        brier["baseline_exponentielle"].append(b_exp * len(test))
        if b_mod is not None:
            brier["modele_cox"].append(b_mod * len(test))
        poids.append(len(test))
        plis_ok += 1
    if not plis_ok:
        return {"statut": "ABSTENTION_AUCUN_PLI_ESTIMABLE",
                "abstentions": abstentions,
                "prediction": "NON_DEMONTREE"}
    total_poids = float(sum(poids))
    resultat = {
        "statut": "CALCULE", "plis": int(folds),
        "plis_estimes": plis_ok, "abstentions": abstentions,
        "seed": int(seed), "stratification": "evenement",
        "horizon": (float(horizon) if horizon is not None else None),
        "horizon_source": ("declare" if horizon is not None else
                           "mediane_durees_evenement_pli_"
                           "apprentissage_sans_fuite"),
        "horizons_par_pli": horizons,
        "brier_ipcw": {
            "baseline_km_global":
                float(sum(brier["baseline_km_global"]) / total_poids),
            "baseline_exponentielle":
                float(sum(brier["baseline_exponentielle"])
                      / total_poids),
            "modele_cox": (float(sum(brier["modele_cox"])
                                 / total_poids)
                           if len(brier["modele_cox"]) == plis_ok
                           else None),
            "lecture": "plus bas meilleur, meme horizon memes "
                       "plis, G de censure sur apprentissage"},
        "prediction": "NON_DEMONTREE"}
    masque = np.isfinite(risques_oos)
    if np.sum(masque) >= SURVIE_N_MIN and np.sum(e[masque]) >= 5:
        conc, paires = _survie_concordance(
            t[masque], e[masque], risques_oos[masque], seed)
        resultat["concordance_harrell_hors_echantillon"] = {
            "valeur": conc, "paires_comparables": paires,
            "definition_paires": "i evenement, duree_j > duree_i, "
                                 "egalite de risque compte 0,5",
            "n_avec_risque": int(np.sum(masque))}
    else:
        resultat["concordance_harrell_hors_echantillon"] = {
            "valeur": None,
            "statut": "NON_APPLICABLE_SANS_MODELE_A_RISQUE"}
    return resultat


def route_survie(argv=None):
    """Route opt-in --survie, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Survie duree/evenement opt-in : KM, log-rank, "
                    "Cox propre, baselines, hors echantillon ; "
                    "descriptif non certifie, jamais diagnostic",
        allow_abbrev=False)
    ap.add_argument("--input", required=True)
    ap.add_argument("--duree", required=True)
    ap.add_argument("--evenement", required=True)
    ap.add_argument("--groupe")
    ap.add_argument("--id")
    ap.add_argument("--covariables")
    ap.add_argument("--groupe-dans-cox", action="store_true")
    ap.add_argument("--horizon", type=float)
    ap.add_argument("--tau", type=float)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--n-perm", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--exchangeability", default="undeclared",
                    choices=["undeclared", "iid"])
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    covariables = [c.strip() for c in q.covariables.split(",")
                   if c.strip()] if q.covariables else []
    refus = []
    if not (0.0 < q.alpha < 1.0):
        refus.append("alpha_hors_0_1")
    if not (2 <= q.folds <= 20):
        refus.append("folds_hors_2_20")
    if not (0 <= q.n_perm <= 100000):
        refus.append("n_perm_hors_0_100000")
    if q.n_perm > 0 and q.exchangeability != "iid":
        refus.append("permutation_sans_echangeabilite_iid_declaree")
    if q.groupe_dans_cox and not q.groupe:
        refus.append("groupe_dans_cox_sans_groupe_declare")
    try:
        with open(q.input, newline="", encoding="utf-8-sig") as f:
            lignes = list(csv.reader(f, strict=True))
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        refus.append("lecture_csv:%s" % exc)
        lignes = []
    header, corps = (lignes[0], lignes[1:]) if lignes else ([], [])
    if lignes and (not header or not all(h.strip() for h in header)
                   or len(set(header)) != len(header)):
        refus.append("entete_duplique_vide_ou_invalide")
    if len(lignes) < 2:
        refus.append("csv_trop_court")
    data = None
    if not refus:
        raisons, data = _survie_qualifier(
            header, corps, q.duree, q.evenement, q.groupe, q.id,
            covariables)
        refus.extend(raisons)
    if data is not None:
        suivi_max = float(np.max(data["durees"]))
        if q.horizon is not None and q.horizon > suivi_max:
            refus.append("horizon_hors_support_observe")
        if q.tau is not None and q.tau > suivi_max:
            refus.append("tau_hors_support_observe")
    input_sha = None
    try:
        input_sha = hashlib.sha256(
            pathlib.Path(q.input).read_bytes()).hexdigest()
    except OSError:
        pass
    if refus:
        out = {"version": VERSION, "route": "--survie",
               "statut": "NON_QUALIFIE", "qualifie": False,
               "qualification": {"qualifie": False,
                                 "raisons": refus},
               "raisons": refus, "source": q.input,
               "input_sha256": input_sha,
               "verdict_regime": None,
               "prediction": "NON_DEMONTREE",
               "diagnostic": None, "certification": "NON_CERTIFIE"}
        emettre(out, q.output)
        return 2
    out = _survie_analyser(
        data, covariables=covariables,
        groupe_dans_cox=q.groupe_dans_cox, alpha=q.alpha,
        horizon=q.horizon, tau=q.tau, folds=q.folds,
        n_perm=q.n_perm, seed=q.seed,
        exchangeability=q.exchangeability)
    out["source"] = q.input
    out["input_sha256"] = input_sha
    out["colonnes_declarees"] = {
        "duree": q.duree, "evenement": q.evenement,
        "groupe": q.groupe, "id": q.id,
        "covariables": covariables,
        "groupe_dans_cox": bool(q.groupe_dans_cox)}
    out["provenance"] = (
        "fichier fourni par l'appelant, hache ; nature des lignes "
        "et unite de duree a declarer par l'appelant, aucune "
        "donnee ni constante de domaine embarquee ; censure a "
        "droite explicite, hypothese d'independance declaree non "
        "verifiable")
    emettre(out, q.output)
    return 0


def survie_autotest():
    """Autotest logiciel survie, aucun verdict scientifique."""
    km = _survie_km([1, 2, 2, 3, 4, 5, 5, 6],
                    [1, 1, 0, 1, 0, 1, 1, 0])
    s = [r["survie"] for r in km["table"]]
    rng = np.random.default_rng(20261228)
    n = 300
    groupe = np.array(["a"] * 150 + ["b"] * 150)
    taux = np.where(groupe == "a", 0.03, 0.01)
    t_evt = rng.exponential(1.0 / taux)
    t_cens = rng.uniform(0, 120, n)
    durees = np.minimum(t_evt, t_cens)
    evenements = (t_evt <= t_cens).astype(int)
    data = {"durees": durees, "evenements": evenements,
            "groupes": list(groupe), "X_cov": None,
            "details": {"n": n}}
    out = _survie_analyser(data, groupe_dans_cox=True, folds=5,
                           seed=0)
    hr = out["cox"]["parametres"][0]["rapport_risque"] \
        if out["cox"]["statut"] == "CALCULE" else None
    raisons, _ = _survie_qualifier(
        ["id", "d", "e"], [["1", "5", "1"], ["1", "6", "0"]],
        "d", "e", None, "id", [])
    tests = {
        "km_main_exact": bool(
            len(s) == 4 and abs(s[0] - 0.875) < 1e-12
            and abs(s[1] - 0.75) < 1e-12
            and abs(s[2] - 0.6) < 1e-12
            and abs(s[3] - 0.2) < 1e-12
            and km["mediane"] == 5.0),
        "cox_hr_direction": bool(hr is not None and 0.15 < hr < 0.6),
        "logrank_calcule": out["logrank"]["statut"] == "CALCULE",
        "hors_echantillon_present":
            out["hors_echantillon"]["statut"] == "CALCULE",
        "doublon_id_refuse": any("doublon_id" in r for r in raisons),
        "verdict_prudent": out["verdict_regime"] is None
        and out["prediction"] == "NON_DEMONTREE"
        and out["diagnostic"] is None,
        "chi2_sf_connu": abs(_survie_chi2_sf(3.8414588, 1)
                             - 0.05) < 1e-6,
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests, "scope": "survie_logiciel_seulement"}
