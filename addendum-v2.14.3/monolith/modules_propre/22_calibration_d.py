# Calibration auto de D opt-in — le code calibre lui-même la
# référence de dimension, formule sœur de T_log, sans
# calibration externe fournie et sans référence figée.
# Tension : T_log(D,b) = s·(D−R)·ln b.
# Flot : ln u = c_condition + s·(R−D)·ln b.
# Calibration inverse sur le bloc A déclaré seulement :
# ln u = c + alpha·ln b + beta·D·ln b, s = −beta, R = alpha/s.
# Inversion sur le bloc B jamais vu : D_estimé = R_A −
# pente_trajectoire/s_A. Découpage temporel/blocs déclaré par
# le protocole préenregistré ; le code fait le découpage, il ne
# choisit ni les blocs, ni le domaine, ni les seuils.
# Agnostique : aucun nom de domaine, aucun 4 codé ; R est la
# dimension où la tension s'annule, apprise par domaine nommé.
# Statut gradué B (voir 20_conditions_tlog.py, protocole gelé
# PROTOCOLE_B_GELE.md) : validée/fragile/non validée hors
# échantillon sur B, bootstrap R sur grappes conditions de A ;
# fuite ou refus = NON_VALIDEE. Verrous inchangés.

CALIBRATION_D_SEUILS_DEFAUT = {
    "min_dimensions": 3,
    "min_echelles": 4,
    "span_ln_b_min": 1.0,
    "tolerance_reference": 0.05,
    "tolerance_pente_s": 0.10,
    "s_abs_min": 0.2,
    "rmse_ratio_libre_pentes_libres_max": 2.0,
    "rmse_ratio_fixe_libre_max": 2.0,
    "erreur_D_moyenne_max": None,
}


def _calibration_d_hash_lignes(lignes):
    """SHA canonique d'un bloc, lignes déclarées triées."""
    texte = "\n".join(sorted(repr(tuple(ligne)) for ligne in lignes))
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def _calibration_d_jackknife_R(D, ln_b, ln_u, groupes, s_abs_min):
    """IC95 jackknife de R par condition, linéaire seulement."""
    libre = conditions_tlog_ajuster(D, ln_b, ln_u, groupes)
    if libre["R"] is None or abs(libre["s"]) < s_abs_min:
        return None
    valeurs = []
    for g in sorted(set(groupes.tolist())):
        masque = groupes != g
        if len(set(D[masque].tolist())) >= 3:
            essai = conditions_tlog_ajuster(
                D[masque], ln_b[masque], ln_u[masque],
                groupes[masque])
            if essai["R"] is not None \
                    and abs(essai["s"]) >= s_abs_min:
                valeurs.append(essai["R"])
    if len(valeurs) < 4:
        return None
    m = len(valeurs)
    se = float(np.sqrt((m - 1) * np.sum(
        (np.asarray(valeurs) - np.mean(valeurs)) ** 2)))
    return [float(libre["R"] - 1.96 * se),
            float(libre["R"] + 1.96 * se)]


def calibration_d(header, mat, protocol=None, protocol_sha256=None,
                  input_sha256=None, column=None, seed=0,
                  explicite=False):
    """Calibration auto de D/R, découpage déclaré, refus de fuite.

    Opt-in explicite requis. Le bloc A apprend (R, s), le bloc B
    jamais vu évalue ; l'ajustement libre sur B est un garde-fou
    d'évaluation, il ne réajuste jamais la calibration.
    """
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if not isinstance(protocol, dict) \
            or protocol.get("preenregistre") is not True:
        raise ValueError(
            "calibration D : protocole préenregistré requis")
    domaine = protocol.get("domaine_nomme")
    if not domaine or not str(domaine).strip():
        raise ValueError(
            "calibration D : domaine_nomme requis (nommé par "
            "l'appelant, jamais par le moteur)")
    cfg = protocol.get("calibration_d")
    cfg = cfg if isinstance(cfg, dict) else {}
    base = {
        "version": VERSION, "mode": "calibration_d_opt_in",
        "domaine_nomme": domaine,
        "protocole": {"protocol_id": protocol.get("protocol_id"),
                      "sha256": protocol_sha256,
                      "preenregistre": True},
        "formule": "T_log(D,b) = s(D-R) ln b ; calibration "
                   "inverse sur A : ln u = c + alpha ln b + "
                   "beta D ln b, s = -beta, R = alpha/s ; "
                   "inversion sur B : D_estime = R_A - "
                   "pente_trajectoire/s_A",
        "verdict_regime": None, "prediction": "NON_DEMONTREE",
        "calibration": None, "tension_par_dimension": None,
        "statut_calibration_hors_echantillon": "NON_VALIDEE",
        "calibration_hors_echantillon":
            _bloc_calibration_non_validee(
                "évaluation hors échantillon non établie"),
        "note": "référence apprise sur le bloc A déclaré, "
                "évaluée sur le bloc B jamais vu, domaine "
                "nommé seulement ; jamais de référence figée, "
                "calibration tenue n'est ni un régime ni une "
                "prédiction supérieure"}
    raisons = []
    if not explicite:
        raisons.append(
            "opt-in explicite absent : --enable-calibration-d "
            "requis, la calibration auto ne démarre jamais seule")
    if cfg.get("active") is not True:
        raisons.append("calibration_d non activée/déclarée "
                       "dans le protocole")
    for cle in ("reference", "d_ref", "R", "pente_s", "s",
                "operateur"):
        if cfg.get(cle) is not None:
            raisons.append(
                "réponse fournie dans le protocole (%s) : la "
                "calibration auto doit apprendre R et s sur A, "
                "pas les recevoir" % cle)
    colonnes = cfg.get("colonnes") or {}
    noms = {cle: colonnes.get(cle) for cle in
            ("dimension", "echelle_b", "observable", "condition",
             "bloc", "serie")}
    for cle in ("dimension", "echelle_b", "observable", "bloc"):
        if not noms[cle]:
            raisons.append("colonne %s non déclarée" % cle)
        elif noms[cle] not in header:
            raisons.append("colonne %s déclarée absente du "
                           "tableau : %r" % (cle, noms[cle]))
    for cle in ("condition", "serie"):
        if noms[cle] and noms[cle] not in header:
            raisons.append("colonne %s déclarée absente : %r"
                           % (cle, noms[cle]))
    if column and noms["observable"] and column != noms["observable"]:
        raise ValueError(
            "--column %r différent de l'observable déclaré %r"
            % (column, noms["observable"]))
    seuils = dict(CALIBRATION_D_SEUILS_DEFAUT)
    seuils.update(cfg.get("seuils") or {})
    if seuils.get("erreur_D_moyenne_max") is None:
        seuils["erreur_D_moyenne_max"] = float(
            seuils["tolerance_reference"])
    base["seuils_protocole"] = seuils
    base["colonnes_declarees"] = noms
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
        raisons.append("blocs d'apprentissage/test non déclarés "
                       "explicitement")
        blocs_a, blocs_b = [], []
    try:
        blocs_a = [float(v) for v in blocs_a]
        blocs_b = [float(v) for v in blocs_b]
    except (TypeError, ValueError):
        raisons.append("blocs déclarés illisibles")
        blocs_a, blocs_b = [], []
    if set(blocs_a) & set(blocs_b):
        raisons.append("blocs A et B recouvrants : %s, jamais le "
                       "même jeu des deux côtés"
                       % sorted(set(blocs_a) & set(blocs_b)))
    embargo = decoupage.get("embargo", 0)
    try:
        embargo = float(embargo)
    except (TypeError, ValueError):
        raisons.append("embargo illisible")
        embargo = 0.0
    if type_dec == "temporel" and blocs_a and blocs_b:
        if max(blocs_a) >= min(blocs_b):
            raisons.append(
                "découpage temporel non croissant : max A %g >= "
                "min B %g, le test ne précède jamais "
                "l'apprentissage" % (max(blocs_a), min(blocs_b)))
        elif min(blocs_b) - max(blocs_a) <= embargo:
            raisons.append(
                "embargo temporel violé : écart B-A %g <= "
                "embargo déclaré %g"
                % (min(blocs_b) - max(blocs_a), embargo))
    base["decoupage_declare"] = {
        "type": type_dec or None,
        "colonne_bloc": noms["bloc"],
        "blocs_apprentissage_A": blocs_a,
        "blocs_test_B": blocs_b,
        "embargo": embargo,
        "conditions_partagees_autorisees": bool(
            decoupage.get("conditions_partagees_autorisees")),
        "provenance": decoupage.get("provenance")}
    if raisons:
        base["calibration_hors_echantillon"] = \
            _bloc_calibration_non_validee(
                "refus fuite/découpage : " + " ; ".join(raisons))
        base.update({"statut": "REFUSE_FUITE_OU_DECOUPAGE",
                     "raisons_refus": raisons})
        return base
    D = mat[:, header.index(noms["dimension"])]
    b = mat[:, header.index(noms["echelle_b"])]
    u = mat[:, header.index(noms["observable"])]
    bloc = mat[:, header.index(noms["bloc"])]
    groupes = (mat[:, header.index(noms["condition"])]
               if noms["condition"] else D.copy())
    masque_a = np.isin(bloc, blocs_a)
    masque_b = np.isin(bloc, blocs_b)
    defauts = []
    if not (masque_a | masque_b).all():
        defauts.append(
            "lignes non assignées par le découpage déclaré : "
            "blocs présents %s, aucun abandon silencieux"
            % sorted(set(bloc[~(masque_a | masque_b)].tolist())))
    if not masque_a.any() or not masque_b.any():
        defauts.append("bloc A ou B vide après découpage déclaré")
    for etiquette, masque in (("A", masque_a), ("B", masque_b)):
        if not masque.any():
            continue
        if not (np.isfinite(D[masque]).all()
                and np.isfinite(b[masque]).all()
                and np.isfinite(u[masque]).all()):
            defauts.append("valeurs non finies dans le bloc %s"
                           % etiquette)
        if (b[masque] <= 0).any():
            defauts.append("échelles b <= 0 dans le bloc %s"
                           % etiquette)
        if (u[masque] <= 0).any():
            defauts.append("observable <= 0 dans le bloc %s"
                           % etiquette)
        n_dim = len(set(D[masque].tolist()))
        n_ech = len(set(b[masque].tolist()))
        span = (float(np.log(b[masque].max() / b[masque].min()))
                if (b[masque] > 0).all() else None)
        if n_dim < int(seuils["min_dimensions"]):
            defauts.append(
                "bloc %s : axe dimension insuffisant, %d "
                "valeurs distinctes < %d (sans axe, seul R-D "
                "existe)" % (etiquette, n_dim,
                             int(seuils["min_dimensions"])))
        if n_ech < int(seuils["min_echelles"]):
            defauts.append("bloc %s : multi-échelles "
                           "insuffisantes, %d < %d"
                           % (etiquette, n_ech,
                              int(seuils["min_echelles"])))
        if span is None or span < float(seuils["span_ln_b_min"]):
            defauts.append("bloc %s : span ln b insuffisant, "
                           "%s < %.3g" % (etiquette, span,
                                          float(seuils[
                                              "span_ln_b_min"])))
    # Fuite : lignes identiques, contenu identique, conditions
    # partagées non autorisées. Distinct ne prouve pas
    # indépendance, nommé dans la sortie.
    # Identité de mesure (D, b, u) seulement : renommer la
    # condition ne doit pas masquer une ligne dupliquée.
    cols_lignes = [D, b, u]
    lignes_a = [tuple(float(c[i]) for c in cols_lignes)
                for i in np.where(masque_a)[0]]
    lignes_b = [tuple(float(c[i]) for c in cols_lignes)
                for i in np.where(masque_b)[0]]
    sha_a = _calibration_d_hash_lignes(lignes_a)
    sha_b = _calibration_d_hash_lignes(lignes_b)
    communes = set(lignes_a) & set(lignes_b)
    if communes:
        defauts.append(
            "fuite : %d ligne(s) identique(s) entre A et B, "
            "jamais le même jeu des deux côtés" % len(communes))
    if sha_a == sha_b:
        defauts.append("fuite : contenu A identique au contenu B "
                       "(même SHA canonique)")
    if noms["condition"] and not decoupage.get(
            "conditions_partagees_autorisees"):
        partagees = (set(groupes[masque_a].tolist())
                     & set(groupes[masque_b].tolist()))
        if partagees:
            defauts.append(
                "fuite possible : conditions partagées entre A "
                "et B %s sans autorisation déclarée"
                % sorted(partagees))
    base["qualification"] = qualification(
        header, mat, column=noms["observable"])
    if not base["qualification"].get("qualifie"):
        defauts.append("non qualifié avant mesure")
    # Garde m : obligatoire si série déclarée, sur le bloc test.
    if noms["serie"]:
        garde = alerte_seuil4_gardee(
            x=mat[masque_b, header.index(noms["serie"])],
            n_null=int(cfg.get("n_null_garde_m", 5)),
            seed=int(protocol.get("seed", seed)),
            nulls=("blanc", "iaaft"))
        base["garde_m"] = {
            "applicable": True, "colonne_serie": noms["serie"],
            "bloc": "B_test",
            "statut": garde["statut"],
            "declaration_statut": garde["garde_m"]["statut"]}
        if garde["garde_m"]["statut"] != "D_NE_SUIT_PAS_M":
            base["calibration_hors_echantillon"] = \
                _bloc_calibration_non_validee(
                    "garde m bloque : gradué non établi")
            base.update({
                "statut": "CALIBRATION_D_NON_DEMONTREE",
                "echecs": ["garde artefact m : %s, calibration "
                           "D bloquée"
                           % garde["garde_m"]["statut"]],
                "raison": "garde m bloque la calibration D"})
            return base
    else:
        base["garde_m"] = {
            "applicable": False,
            "statut": "NON_APPLICABLE_OBSERVABLE_FLOT_DECLARE",
            "raison": "aucune série déclarée, d n'est pas "
                      "estimé par reconstruction ; déclarer "
                      "colonnes.serie pour appliquer la garde m"}
    if defauts:
        base["calibration_hors_echantillon"] = \
            _bloc_calibration_non_validee(
                "refus fuite/découpage : " + " ; ".join(defauts))
        base.update({"statut": "REFUSE_FUITE_OU_DECOUPAGE",
                     "raisons_refus": defauts,
                     "sha_canonique_A": sha_a,
                     "sha_canonique_B": sha_b})
        return base
    ln_b, ln_u = np.log(b), np.log(u)
    appris = conditions_tlog_ajuster(
        D[masque_a], ln_b[masque_a], ln_u[masque_a],
        groupes[masque_a])
    libre_b = conditions_tlog_ajuster(
        D[masque_b], ln_b[masque_b], ln_u[masque_b],
        groupes[masque_b])
    rmse_pentes_a = _conditions_pentes_libres(
        D[masque_a], ln_b[masque_a], ln_u[masque_a],
        groupes[masque_a])
    rmse_pentes_b = _conditions_pentes_libres(
        D[masque_b], ln_b[masque_b], ln_u[masque_b],
        groupes[masque_b])
    s_abs_min = float(seuils["s_abs_min"])
    echecs = []
    if abs(appris["s"]) < s_abs_min:
        echecs.append(
            "pente s apprise sur A %.4g sous le plancher %.3g : "
            "référence non identifiable dès l'apprentissage, "
            "leurre sans axe possible" % (appris["s"], s_abs_min))
    if abs(libre_b["s"]) < s_abs_min:
        echecs.append(
            "pente s libre sur B %.4g sous le plancher %.3g : "
            "référence non identifiable sur le test"
            % (libre_b["s"], s_abs_min))
    ratio_a = appris["rmse"] / max(rmse_pentes_a, 1e-300)
    if ratio_a > float(
            seuils["rmse_ratio_libre_pentes_libres_max"]):
        echecs.append(
            "RMSE apprentissage A %.4f = %.2f fois les pentes "
            "libres par D (max %.3g) : le flot A ne suit pas "
            "s(R-D)" % (appris["rmse"], ratio_a, float(seuils[
                "rmse_ratio_libre_pentes_libres_max"])))
    ratio_b = libre_b["rmse"] / max(rmse_pentes_b, 1e-300)
    if ratio_b > float(
            seuils["rmse_ratio_libre_pentes_libres_max"]):
        echecs.append(
            "RMSE libre B %.4f = %.2f fois les pentes libres "
            "par D (max %.3g) : le flot B ne suit pas s(R-D)"
            % (libre_b["rmse"], ratio_b, float(seuils[
                "rmse_ratio_libre_pentes_libres_max"])))
    fixe_b = None
    ratio_fixe = None
    if abs(appris["s"]) >= s_abs_min and appris["R"] is not None:
        fixe_b = conditions_tlog_ajuster(
            D[masque_b], ln_b[masque_b], ln_u[masque_b],
            groupes[masque_b], R_fixe=appris["R"],
            s_fixe=appris["s"])
        ratio_fixe = fixe_b["rmse"] / max(libre_b["rmse"], 1e-300)
        if ratio_fixe > float(seuils["rmse_ratio_fixe_libre_max"]):
            echecs.append(
                "RMSE calibration A fixée sur B %.2f fois le "
                "libre B (max %.3g)"
                % (ratio_fixe, float(
                    seuils["rmse_ratio_fixe_libre_max"])))
        if libre_b["R"] is not None and abs(
                libre_b["R"] - appris["R"]) > float(
                seuils["tolerance_reference"]):
            echecs.append(
                "R libre B %.4f hors tolérance %.3g de R "
                "calibré sur A %.4f"
                % (libre_b["R"],
                   float(seuils["tolerance_reference"]),
                   appris["R"]))
        if abs(libre_b["s"] - appris["s"]) > float(
                seuils["tolerance_pente_s"]):
            echecs.append(
                "pente s libre B %.4f hors tolérance %.3g de s "
                "calibré sur A %.4f"
                % (libre_b["s"],
                   float(seuils["tolerance_pente_s"]),
                   appris["s"]))
    # Inversion D par trajectoire B : pente sur ln b à D déclaré
    # constant, D_estimé = R_A − pente/s_A.
    trajectoires = []
    if abs(appris["s"]) >= s_abs_min and appris["R"] is not None:
        cles = sorted(set(zip(groupes[masque_b].tolist(),
                              D[masque_b].tolist())))
        for cond, d_decl in cles:
            masque = masque_b & (groupes == cond) & (D == d_decl)
            if len(set(b[masque].tolist())) < int(
                    seuils["min_echelles"]):
                trajectoires.append({
                    "condition": float(cond),
                    "D_declare": float(d_decl),
                    "D_estime": None,
                    "raison": "échelles insuffisantes"})
                continue
            x = ln_b[masque]
            if float(x.max() - x.min()) < float(
                    seuils["span_ln_b_min"]):
                trajectoires.append({
                    "condition": float(cond),
                    "D_declare": float(d_decl),
                    "D_estime": None,
                    "raison": "span ln b insuffisant"})
                continue
            X = np.column_stack([np.ones(int(masque.sum())), x])
            coef, rmse_traj = _conditions_ols(X, ln_u[masque])
            pente = float(coef[1])
            d_est = float(appris["R"] - pente / appris["s"])
            trajectoires.append({
                "condition": float(cond),
                "D_declare": float(d_decl),
                "D_estime": d_est,
                "erreur": float(d_est - d_decl),
                "pente_trajectoire": pente,
                "rmse_trajectoire": rmse_traj,
                "n": int(masque.sum())})
    erreurs = [abs(t["erreur"]) for t in trajectoires
               if t.get("erreur") is not None]
    erreur_moyenne = float(np.mean(erreurs)) if erreurs else None
    if not erreurs:
        echecs.append("aucune trajectoire B évaluable pour "
                      "l'inversion D")
    elif erreur_moyenne > float(seuils["erreur_D_moyenne_max"]):
        echecs.append(
            "erreur D moyenne sur B %.4f > %.3g déclarée"
            % (erreur_moyenne,
               float(seuils["erreur_D_moyenne_max"])))
    tenu = not echecs
    span_b = float(ln_b[masque_b].max() - ln_b[masque_b].min())
    domaine_validite = {
        "domaine_nomme": domaine,
        "decoupage": base["decoupage_declare"],
        "plage_D_apprentissage": [
            float(D[masque_a].min()), float(D[masque_a].max())],
        "plage_b_apprentissage": [
            float(b[masque_a].min()), float(b[masque_a].max())],
        "n_apprentissage_A": int(masque_a.sum()),
        "n_test_B": int(masque_b.sum()),
        "sha_canonique_A": sha_a,
        "sha_canonique_B": sha_b,
        "separation": "blocs déclarés disjoints, SHA canoniques "
                      "distincts ; distinct ne prouve pas "
                      "indépendance",
        "portee": "domaine nommé et construction constante "
                  "seulement ; transfert entre domaines non "
                  "démontré par cette route"}
    base.update({
        "statut": ("CALIBRATION_D_TENUE_DOMAINE_NOMME" if tenu
                   else "CALIBRATION_D_NON_DEMONTREE"),
        "calibration": {
            "R_calibre_A": (float(appris["R"])
                            if abs(appris["s"]) >= s_abs_min
                            and appris["R"] is not None else None),
            "s_calibre_A": float(appris["s"]),
            "ic95_R_jackknife_conditions_A":
                _calibration_d_jackknife_R(
                    D[masque_a], ln_b[masque_a], ln_u[masque_a],
                    groupes[masque_a], s_abs_min),
            "appris_sur": "bloc A déclaré seulement",
            "evalue_sur": "bloc B jamais vu, ajustement libre "
                          "garde-fou seulement",
            "domaine_validite": domaine_validite},
        "ajustement_apprentissage_A": appris,
        "ajustement_libre_B_garde_fou": (
            dict(libre_b, R=None, R_non_identifiable=True)
            if abs(libre_b["s"]) < s_abs_min else libre_b),
        "ajustement_calibration_fixee_B": fixe_b,
        "rmse_ratio_A_pentes_libres": float(ratio_a),
        "rmse_ratio_B_pentes_libres": float(ratio_b),
        "rmse_ratio_fixe_libre_B": (float(ratio_fixe)
                                    if ratio_fixe is not None
                                    else None),
        "D_estime_trajectoires_B": trajectoires,
        "erreur_D_moyenne_B": erreur_moyenne,
        "erreur_D_max_B": (float(max(erreurs)) if erreurs
                           else None),
        "echecs": echecs,
        "n_lignes": int(len(D))})
    if tenu:
        base["tension_par_dimension"] = {
            str(d): {
                "D": float(d),
                "tension": float(appris["s"]
                                 * (d - appris["R"]) * span_b),
                "signe": ("saturation" if d < appris["R"] else
                          "divergence" if d > appris["R"] else
                          "transition"),
                "ln_b_span_B": span_b}
            for d in sorted(set(D[masque_b].tolist()))}
        base["raison"] = (
            "calibration apprise sur A tenue sur B jamais vu, "
            "inversion D dans la tolérance déclarée ; "
            "procédure universelle, référence du domaine "
            "nommé seulement")
    else:
        base["raison"] = (
            "calibration apprise sur A non tenue sur B aux "
            "garde-fous gelés : D calibré non démontré ici")
    # Statut gradué B : métriques sur B jamais vu, bootstrap R
    # sur grappes conditions de A, zéro fuite déjà établi ici
    # (SHA A/B distincts, aucune ligne identique, refus sinon).
    graine = int(protocol.get("seed", seed)) + 20261228
    bloc_gradue = statut_calibration_hors_echantillon(
        tenu=tenu, zero_fuite=True,
        R_cal=(float(appris["R"]) if appris["R"] is not None
               and abs(appris["s"]) >= s_abs_min else None),
        s_cal=float(appris["s"]), D_test=D[masque_b],
        ln_b_test=ln_b[masque_b], ln_u_test=ln_u[masque_b],
        groupes_test=groupes[masque_b],
        trajectoires=trajectoires,
        D_nul_moyenne=float(np.mean(
            sorted(set(D[masque_a].tolist())))),
        rmse_fixe_test=(fixe_b["rmse"] if fixe_b else None),
        bootstrap_R=_bootstrap_R_grappes(
            D[masque_a], ln_b[masque_a], ln_u[masque_a],
            groupes[masque_a], s_abs_min, graine,
            n_boot=SEUILS_CALIBRATION_HORS_ECHANTILLON["n_boot"]),
        seed=graine,
        source="calibration apprise bloc A déclaré, évaluée "
               "bloc B jamais vu ; bootstrap R sur conditions A")
    base["calibration_hors_echantillon"] = bloc_gradue
    base["statut_calibration_hors_echantillon"] = bloc_gradue[
        "statut"]
    return base


def route_calibration_d(argv=None):
    """Route opt-in --calibration-d, protocole JSON requis."""
    ap = argparse.ArgumentParser(
        description="Calibration auto de D : formule sœur de "
                    "T_log, découpage temporel/blocs déclaré, "
                    "apprend R et s sur A, évalue sur B, "
                    "refus de fuite",
        allow_abbrev=False)
    ap.add_argument("--input", required=True)
    ap.add_argument("--column")
    ap.add_argument("--protocol", required=True)
    ap.add_argument("--output")
    ap.add_argument("--enable-calibration-d", action="store_true")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    try:
        protocol, protocol_sha = _portes_lire_json(
            q.protocol, "protocole")
        input_sha = hashlib.sha256(
            pathlib.Path(q.input).read_bytes()).hexdigest()
        out = calibration_d(
            header, mat, protocol=protocol,
            protocol_sha256=protocol_sha,
            input_sha256=input_sha, column=q.column,
            explicite=bool(q.enable_calibration_d))
    except (ValueError, OSError) as exc:
        ap.error(str(exc))
    out["source"] = q.input
    out["input_sha256"] = input_sha
    out["provenance"] = (
        "fichier fourni par l'appelant ; protocole externe "
        "haché, découpage/domaine/seuils déclarés par "
        "l'appelant, calibration apprise par le code sur le "
        "bloc A déclaré, aucune donnée ni référence embarquée")
    emettre(out, q.output)
    if str(out.get("statut", "")).startswith("REFUSE"):
        return 2
    q_qualif = out.get("qualification") or {}
    return 0 if q_qualif.get("qualifie", True) else 2


def calibration_d_autotest():
    """Autotest logiciel calibration D, aucun verdict scientifique."""
    rng = np.random.default_rng(20261228)

    def table(R, s, leurre=False):
        lignes, cond = [], 0
        for bloc, u0s in ((0.0, (0.05, 0.8)), (1.0, (0.1, 0.5))):
            for D in (2.0, 3.0, 3.5, 4.0, 4.5, 5.0):
                for u0 in u0s:
                    cond += 1
                    for b in (1.0, 2.0, 4.0, 8.0, 16.0, 32.0):
                        exposant = 0.3 if leurre else s * (R - D)
                        u = u0 * b ** exposant * float(
                            np.exp(rng.normal(0, 0.02)))
                        lignes.append([D, b, u, cond, bloc])
        return np.asarray(lignes, dtype=float)

    header = ["D", "b", "u", "condition", "bloc"]
    protocole = {
        "protocol_id": "autotest", "preenregistre": True,
        "domaine_nomme": "flot_synthetique_autotest", "seed": 3,
        "calibration_d": {
            "active": True,
            "colonnes": {"dimension": "D", "echelle_b": "b",
                         "observable": "u",
                         "condition": "condition", "bloc": "bloc"},
            "decoupage": {"type": "temporel",
                          "blocs_apprentissage": [0],
                          "blocs_test": [1],
                          "provenance": "autotest logiciel"},
            "seuils": {"tolerance_reference": 0.05,
                       "tolerance_pente_s": 0.10}}}
    quartique = calibration_d(
        header, table(4.0, 1.0), protocol=protocole,
        input_sha256="b" * 64, column="u", explicite=True)
    sextique = calibration_d(
        header, table(3.0, 2.0), protocol=protocole,
        input_sha256="b" * 64, column="u", explicite=True)
    leurre = calibration_d(
        header, table(4.0, 1.0, leurre=True), protocol=protocole,
        input_sha256="b" * 64, column="u", explicite=True)
    sans_optin = calibration_d(
        header, table(4.0, 1.0), protocol=protocole,
        input_sha256="b" * 64, column="u", explicite=False)
    recouvrement = json.loads(json.dumps(protocole))
    recouvrement["calibration_d"]["decoupage"][
        "blocs_test"] = [0, 1]
    fuite_blocs = calibration_d(
        header, table(4.0, 1.0), protocol=recouvrement,
        input_sha256="b" * 64, column="u", explicite=True)
    reponse = json.loads(json.dumps(protocole))
    reponse["calibration_d"]["reference"] = 4.0
    fuite_reponse = calibration_d(
        header, table(4.0, 1.0), protocol=reponse,
        input_sha256="b" * 64, column="u", explicite=True)
    mat_dup = table(4.0, 1.0)
    lignes_a = mat_dup[mat_dup[:, 4] == 0.0].copy()
    lignes_b = lignes_a.copy()
    lignes_b[:, 3] += 100.0
    lignes_b[:, 4] = 1.0
    fuite_lignes = calibration_d(
        header, np.vstack([lignes_a, lignes_b]),
        protocol=protocole, input_sha256="b" * 64, column="u",
        explicite=True)
    # Fragile logiciel : dérive R A->B de +0,15 (pente B +0,15)
    # et bruit B sigma 0,20, tolérance protocole élargie nommée ;
    # tenu existant mais mae_D > 0,10 gelé validée.
    mat_fragile = table(4.0, 1.0)
    masque_b = mat_fragile[:, 4] == 1.0
    mat_fragile[masque_b, 2] *= (
        mat_fragile[masque_b, 1] ** 0.15
        * np.exp(rng.normal(0, 0.20, int(masque_b.sum()))))
    protocole_fragile = json.loads(json.dumps(protocole))
    protocole_fragile["calibration_d"]["seuils"][
        "tolerance_reference"] = 0.25
    fragile = calibration_d(
        header, mat_fragile, protocol=protocole_fragile,
        input_sha256="b" * 64, column="u", explicite=True)
    tests = {
        "lignes_dupliquees_renommees_refusees":
            fuite_lignes["statut"] == "REFUSE_FUITE_OU_DECOUPAGE",
        "quartique_tenu_R_appris": (
            quartique["statut"]
            == "CALIBRATION_D_TENUE_DOMAINE_NOMME"
            and abs(quartique["calibration"]["R_calibre_A"]
                    - 4.0) <= 0.05),
        "sextique_R_appris_3": (
            sextique["statut"]
            == "CALIBRATION_D_TENUE_DOMAINE_NOMME"
            and abs(sextique["calibration"]["R_calibre_A"]
                    - 3.0) <= 0.05),
        "inversion_D_dans_tolerance": (
            quartique["erreur_D_moyenne_B"] is not None
            and quartique["erreur_D_moyenne_B"] <= 0.05),
        "leurre_sans_reference_non_demontre": (
            leurre["statut"] == "CALIBRATION_D_NON_DEMONTREE"
            and leurre["calibration"]["R_calibre_A"] is None),
        "sans_optin_refuse": sans_optin["statut"]
        == "REFUSE_FUITE_OU_DECOUPAGE",
        "blocs_recouvrants_refuses": fuite_blocs["statut"]
        == "REFUSE_FUITE_OU_DECOUPAGE",
        "reponse_fournie_refusee": fuite_reponse["statut"]
        == "REFUSE_FUITE_OU_DECOUPAGE",
        "domaine_validite_sortie": bool(
            quartique["calibration"]["domaine_validite"][
                "sha_canonique_A"]
            != quartique["calibration"]["domaine_validite"][
                "sha_canonique_B"]),
        "verdict_prudent_none": quartique["verdict_regime"] is None,
        "gradue_quartique_validee": quartique[
            "statut_calibration_hors_echantillon"]
        == "CALIBREE_VALIDEE_HORS_ECHANTILLON",
        "gradue_sextique_validee_sans_forcer_4": sextique[
            "statut_calibration_hors_echantillon"]
        == "CALIBREE_VALIDEE_HORS_ECHANTILLON",
        "gradue_fragile_derive": (
            fragile["statut"]
            == "CALIBRATION_D_TENUE_DOMAINE_NOMME"
            and fragile["statut_calibration_hors_echantillon"]
            == "CALIBREE_FRAGILE"),
        "gradue_leurre_non_validee": leurre[
            "statut_calibration_hors_echantillon"] == "NON_VALIDEE",
        "gradue_fuite_non_validee": (
            fuite_lignes["statut_calibration_hors_echantillon"]
            == "NON_VALIDEE"
            and fuite_blocs[
                "statut_calibration_hors_echantillon"]
            == "NON_VALIDEE"),
        "gradue_verrous": (
            quartique["prediction"] == "NON_DEMONTREE"
            and "loi" not in quartique
            and "reference4" not in quartique),
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests,
            "scope": "calibration_d_logiciel_seulement"}
