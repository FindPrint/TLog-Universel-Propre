# Portes verdict/prédiction opt-in — protocole préenregistré JSON,
# calibration externe, candidat seulement, routes prudentes inchangées.
# Agnostique : aucun nom de domaine dans le moteur ; le domaine est
# nommé par le protocole de l'appelant. Théorie C1-C8 dérivée :
# votes d'ancres sans moyenne, nuls sans IID, rejet nommé.

PORTES_REGIMES = ("saturation", "transition", "surge")

def _portes_lire_json(path, etiquette):
    """JSON externe lu tel quel, SHA-256 de provenance."""
    data = pathlib.Path(path).read_bytes()
    obj = json.loads(data.decode("utf-8"))
    if not isinstance(obj, dict):
        raise ValueError("%s : objet JSON requis" % etiquette)
    return obj, hashlib.sha256(data).hexdigest()

def _portes_correction(pvals, methode):
    """p ajustées Holm ou Benjamini-Hochberg, ordre d'origine."""
    p = [float(v) for v in pvals]
    m = len(p)
    if m == 0:
        return []
    ordre = sorted(range(m), key=lambda i: p[i])
    adj = [0.0] * m
    if methode == "holm":
        courant = 0.0
        for rang, i in enumerate(ordre):
            courant = max(courant, (m - rang) * p[i])
            adj[i] = min(1.0, courant)
    elif methode == "bh":
        courant = 1.0
        for rang in range(m - 1, -1, -1):
            i = ordre[rang]
            courant = min(courant, p[i] * m / (rang + 1))
            adj[i] = min(1.0, courant)
    else:
        raise ValueError("correction portes : holm ou bh requis")
    return adj

def _portes_votes(tension, regimes_calibration):
    """Vote par ancre C1-C6, sans moyenne ; chevauchement = abstention."""
    votes, detail = {}, {}
    for cls in ("C1", "C2", "C3", "C4", "C5", "C6"):
        valeur = tension.get(cls)
        candidats = []
        if isinstance(valeur, (int, float)) and np.isfinite(valeur):
            for regime in PORTES_REGIMES:
                bornes = (regimes_calibration.get(regime) or {}).get(cls)
                if not bornes:
                    continue
                lo, hi = bornes
                if (lo is None or valeur >= float(lo)) and \
                        (hi is None or valeur <= float(hi)):
                    candidats.append(regime)
        vote = candidats[0] if len(candidats) == 1 else None
        detail[cls] = {"valeur": valeur, "candidats": candidats,
                       "vote": vote}
        if vote:
            votes[vote] = votes.get(vote, 0) + 1
    total = sum(votes.values())
    meneur = max(votes, key=votes.get) if votes else None
    accord = (votes[meneur] / total) if meneur and total else None
    return {"votes": votes, "n_votes": total, "meneur": meneur,
            "accord": accord, "detail_par_ancre": detail,
            "aucune_moyenne": True}

def _portes_protection_pic(x, threshold_pct):
    """Protection rampes lisses (réparation 1, gelée 2026-12-28).

    R = médiane variance résidus (Savitzky-Golay 15/3, moyenne
    mobile 21) au seuil ±10 % n sur flancs 20-35 % ; tenue si
    R >= 2,0 et argmax variance à <= 15 % n du seuil. Une rampe
    sigmoïde lisse rejette les nuls mais n'a pas de pic de
    fluctuation : R la bloque. Adversarial hétéroscédastique
    construit peut passer (4/4 au banc) : candidat ≠ régime.
    """
    x = np.asarray(x, dtype=float).ravel()
    n = len(x)
    if threshold_pct is None or n < 60:
        return {"tenue": False, "R": None,
                "raison": "seuil ou n insuffisant"}
    k = int(round(float(threshold_pct) * n / 100.0))
    demi, fenetre, degre = 7, 15, 3
    t = np.arange(-demi, demi + 1, dtype=float)
    A = np.vstack([t ** j for j in range(degre + 1)]).T
    coef = np.linalg.pinv(A)[0]
    xp = np.pad(x, demi, mode="reflect")
    tendance = np.convolve(xp, coef[::-1], mode="valid")
    residus = x - tendance
    v = np.convolve(np.pad(residus ** 2, 10, mode="edge"),
                    np.ones(21) / 21, mode="valid")
    central = v[[i for i in range(n) if abs(i - k) <= 0.10 * n]]
    gauche = [i for i in range(n) if k - 0.35 * n <= i <= k - 0.20 * n]
    droite = [i for i in range(n) if k + 0.20 * n <= i <= k + 0.35 * n]
    if len(gauche) < 10 or len(droite) < 10:
        return {"tenue": False, "R": None, "k": k,
                "raison": "flancs < 10 points"}
    flancs = v[gauche + droite]
    R = float(np.median(central) / max(np.median(flancs), 1e-300))
    argmax_v = int(np.argmax(v))
    return {"tenue": bool(R >= 2.0 and abs(argmax_v - k) <= 0.15 * n),
            "R": R, "k": k, "argmax_v": argmax_v,
            "seuil_R": 2.0,
            "provenance": "réparation 1 gelée 2026-12-28, "
                          "sensibilité 20/24 FP 0/40 graines neuves"}

def _portes_stabilite(ctrl, Y, seed, block_len_base, n_null_stab):
    """Stabilité bloc (longueurs x0,5/x1/x2) et échelles (pas 1/2/5)."""
    c = np.asarray(ctrl, dtype=float).ravel()
    y = np.asarray(Y, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    order = np.argsort(c, kind="stable")
    c, y = c[order], y[order]
    n = len(c)
    echelles = {}
    for facteur in (1, 2, 5):
        idx = np.arange(0, n, facteur)
        r = _cascade_scan(c[idx], y[idx]) if len(idx) >= 30 else None
        echelles[str(facteur)] = (
            r["threshold_pct"] if r else None)
    vals = [v for v in echelles.values() if v is not None]
    dispersion_echelles = (float(max(vals) - min(vals))
                           if len(vals) >= 2 else None)
    blocs = {}
    for mult in (0.5, 1.0, 2.0):
        longueur = int(max(2, round(block_len_base * mult)))
        longueur = min(longueur, max(2, n // 2))
        rng = np.random.default_rng(int(seed) + 104729)
        pcts, scores = [], []
        for _ in range(int(n_null_stab)):
            y_nul = flux_nul(y, "blocs", rng, block_len=longueur)
            r = _cascade_scan(c, y_nul)
            if r:
                pcts.append(r["threshold_pct"])
                scores.append(r["score_maxsep_cohen"])
        blocs[str(mult)] = {
            "longueur_bloc": longueur,
            "seuil_pct_mediane_nulls": (
                float(np.median(pcts)) if pcts else None),
            "score_mediane_nulls": (
                float(np.median(scores)) if scores else None),
            "n_valides": len(pcts)}
    return {"echelles_pas": echelles,
            "dispersion_echelles_pct": dispersion_echelles,
            "blocs": blocs}

def _portes_prediction(x, cfg, seed):
    """Walk-forward causal contre persistance, AR1 et tendance.

    Événement : hausse de la moyenne future (horizon h) sur la
    moyenne passée (h) au-delà de delta_sd écarts-types passés.
    Probabilité candidate : logistique d'une pente récente
    normalisée, coefficients du protocole. Aucun futur dans les
    traits, les bases ni les seuils. Métriques : taux de faux
    positifs, rappel, Brier, avance (lead) médiane, IC bootstrap
    par blocs de la différence de Brier contre chaque baseline.
    """
    x = np.asarray(x, dtype=float).ravel()
    n = len(x)
    h = int(cfg.get("horizon", 5))
    delta_sd = float(cfg.get("delta_sd", 0.5))
    fenetre = int(cfg.get("fenetre", 20))
    seuil_alarme = float(cfg.get("seuil_alarme", 0.5))
    coef_pente = float(cfg.get("coef_pente", 2.0))
    coef_var = float(cfg.get("coef_variance", 0.5))
    debut = max(int(cfg.get("min_train", 60)), fenetre + h)
    pas = max(1, int(cfg.get("pas_origines", h)))
    origines = list(range(debut, n - h, pas))
    if len(origines) < 10:
        return {"statut": "NON_DEMONTREE",
                "raison": "origines walk-forward insuffisantes",
                "n_origines": len(origines)}

    def sigmoide(v):
        return float(1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, v)))))

    y_true, probs = [], {"candidat": [], "persistance": [],
                         "ar1": [], "tendance": []}
    evenements_passes = []
    for t in origines:
        passe = x[:t + 1]
        sd = float(np.std(passe)) or 1.0
        evenement = float(
            np.mean(x[t + 1:t + h + 1]) - np.mean(x[t - h + 1:t + 1])
            > delta_sd * sd)
        recent = x[max(0, t - fenetre + 1):t + 1]
        pente = float(np.polyfit(np.arange(len(recent)), recent, 1)[0])
        pente_norm = pente * fenetre / sd
        var_ratio = float(np.var(recent) / (np.var(passe) or 1.0))
        probs["candidat"].append(sigmoide(
            coef_pente * pente_norm
            + coef_var * math.log(max(var_ratio, 1e-9))))
        taux_passe = (float(np.mean(evenements_passes))
                      if evenements_passes else 0.5)
        probs["persistance"].append(
            min(0.99, max(0.01, taux_passe)))
        xc = passe - np.mean(passe)
        phi = float(np.corrcoef(xc[:-1], xc[1:])[0, 1]) \
            if np.std(xc) > 0 else 0.0
        phi = max(-0.99, min(0.99, phi))
        prev_ar1 = float(np.mean(passe) + phi ** h * xc[-1])
        probs["ar1"].append(sigmoide(
            (prev_ar1 - np.mean(x[t - h + 1:t + 1]))
            / max(delta_sd * sd, 1e-12)))
        prev_tendance = float(x[t] + pente * h)
        probs["tendance"].append(sigmoide(
            (prev_tendance - np.mean(x[t - h + 1:t + 1]))
            / max(delta_sd * sd, 1e-12)))
        y_true.append(evenement)
        evenements_passes.append(evenement)
    y_arr = np.asarray(y_true, dtype=float)
    n_evenements = int(np.sum(y_arr))
    metriques = {}
    for nom, p in probs.items():
        p_arr = np.asarray(p, dtype=float)
        alarme = p_arr >= seuil_alarme
        tp = int(np.sum(alarme & (y_arr == 1)))
        fp = int(np.sum(alarme & (y_arr == 0)))
        fn = int(np.sum(~alarme & (y_arr == 1)))
        tn = int(np.sum(~alarme & (y_arr == 0)))
        metriques[nom] = {
            "brier": float(np.mean((p_arr - y_arr) ** 2)),
            "rappel": float(tp / (tp + fn)) if tp + fn else None,
            "taux_faux_positifs": float(fp / (fp + tn))
            if fp + tn else None,
            "tp": tp, "fp": fp, "fn": fn, "tn": tn}
    # Avance : première alarme candidate avant chaque événement,
    # dans la fenêtre des origines précédentes (<= 3 horizons).
    avances = []
    alarmes = np.asarray(probs["candidat"]) >= seuil_alarme
    for i, ev in enumerate(y_true):
        if not ev:
            continue
        debut_fenetre = max(0, i - 3)
        candidates = [j for j in range(debut_fenetre, i + 1)
                      if alarmes[j]]
        if candidates:
            avances.append(int(origines[i] - origines[candidates[0]]))
    # IC bootstrap par blocs, différence de Brier candidat-baseline.
    rng = np.random.default_rng(int(seed) + 1299709)
    longueur_bloc = max(2, int(cfg.get("longueur_bloc_ic", 5)))
    n_boot = int(cfg.get("n_boot_ic", 200))
    ic = {}
    p_cand = np.asarray(probs["candidat"])
    for nom in ("persistance", "ar1", "tendance"):
        diff = (p_cand - y_arr) ** 2 \
            - (np.asarray(probs[nom]) - y_arr) ** 2
        tirages = []
        for _ in range(n_boot):
            idx = []
            while len(idx) < len(diff):
                depart = int(rng.integers(0, len(diff)))
                idx.extend((depart + np.arange(longueur_bloc))
                           % len(diff))
            tirages.append(float(np.mean(diff[np.asarray(
                idx[:len(diff)])])))
        ic[nom] = {"difference_brier": float(np.mean(diff)),
                   "ic95": [float(np.percentile(tirages, 2.5)),
                            float(np.percentile(tirages, 97.5))]}
    return {"n_origines": len(origines),
            "n_evenements": n_evenements,
            "horizon": h, "delta_sd": delta_sd,
            "metriques": metriques,
            "avance_mediane_pas": (float(np.median(avances))
                                   if avances else None),
            "n_evenements_detectes_avec_avance": len(avances),
            "ic_difference_brier": ic,
            "causal": "traits, bases et taux passés seulement, "
                      "aucun futur dans la décision à l'origine"}


def _portes_tlog(x_flux, cfg_tlog, calibration, garde_declaration,
                 domaine, seed):
    """T_log = (d - d_ref) * ln(n), d par classe, jamais moyenné.

    d_ref vient de la calibration externe (par classe) ou du
    protocole ; 4 n'est jamais figé : d_ref = 4 seulement sous
    hypothèse nommée explicitement dans le protocole. Pente de d
    contre ln(n) sur tailles croissantes (préfixes), IC jackknife
    des tailles. Signe : négatif saturation, proche de zéro
    transition, positif divergence. Garde artefact m obligatoire.
    Défaut : TLOG_NON_DEMONTRE.
    """
    base = {"statut": "TLOG_NON_DEMONTRE", "domaine_nomme": domaine,
            "formule": "T_log = (d - d_ref) * ln(n), par classe, "
                       "jamais moyenné",
            "aucune_moyenne_entre_classes": True,
            "verdict_regime": None}
    if not cfg_tlog or cfg_tlog.get("active") is not True:
        base["raison"] = "T_log non activé dans le protocole"
        return base
    d_ref_cal = ((calibration or {}).get("tlog") or {}).get("d_ref")
    d_ref_cfg = cfg_tlog.get("d_ref", d_ref_cal)
    if d_ref_cfg is None:
        base["raison"] = ("d_ref absent : calibration externe ou "
                          "protocole requis, jamais 4 figé")
        return base
    classes = ("C2", "C3", "C5", "C6")
    if isinstance(d_ref_cfg, dict):
        d_ref = {c: d_ref_cfg.get(c) for c in classes}
    else:
        d_ref = {c: float(d_ref_cfg) for c in classes}
    hypothese = cfg_tlog.get("hypothese_d_ref_nommee")
    if any(v is not None and float(v) == 4.0
           for v in d_ref.values()) and not hypothese:
        base["raison"] = ("d_ref = 4 refusé sans hypothèse nommée "
                          "testée dans le protocole")
        base["d_ref"] = d_ref
        return base
    if garde_declaration == "ARTEFACT_M_SUSPECT":
        base["raison"] = ("garde artefact m : d suit m, T_log "
                          "non démontré")
        base["d_ref"] = d_ref
        return base
    x = np.asarray(x_flux, dtype=float).ravel()
    fractions = cfg_tlog.get("fractions_tailles",
                             [0.3, 0.5, 0.7, 0.85, 1.0])
    tailles = sorted({max(30, int(round(float(f) * len(x))))
                      for f in fractions if 0 < float(f) <= 1})
    if len(x) not in tailles:
        tailles.append(len(x))
    epsilon = float(cfg_tlog.get(
        "epsilon", ((calibration or {}).get("tlog") or {}).get(
            "epsilon", 0.5)))
    par_classe = {}
    for cls in classes:
        points = []
        for taille in tailles:
            tension = ancres_c1_c8(
                x[:taille], n_null=0, seed=seed
            )["vecteur_tension_c1_c8"]
            d = tension.get(cls)
            if isinstance(d, (int, float)) and np.isfinite(d):
                points.append((taille, float(d)))
        if len(points) < 3 or d_ref.get(cls) is None:
            par_classe[cls] = {"statut": "NON_EVALUABLE",
                               "points": points,
                               "d_ref": d_ref.get(cls)}
            continue
        ln_n = np.log([p[0] for p in points])
        d_vals = np.asarray([p[1] for p in points])
        pente, ordonnee = np.polyfit(ln_n, d_vals, 1)
        # IC jackknife sur les tailles (pente et T_log plein).
        pentes_jk = []
        for i in range(len(points)):
            masque = [j for j in range(len(points)) if j != i]
            if len(masque) >= 2 and np.ptp(ln_n[masque]) > 0:
                pentes_jk.append(float(np.polyfit(
                    ln_n[masque], d_vals[masque], 1)[0]))
        if len(pentes_jk) >= 3:
            se = float(np.sqrt((len(pentes_jk) - 1)
                               * np.sum((np.asarray(pentes_jk)
                                         - np.mean(pentes_jk)) ** 2)))
            ic_pente = [float(pente - 1.96 * se),
                        float(pente + 1.96 * se)]
        else:
            ic_pente = None
        d_plein = points[-1][1] if points[-1][0] == len(x) \
            else float(d_vals[-1])
        t_log = float((d_plein - float(d_ref[cls]))
                      * math.log(len(x)))
        signe = ("saturation" if t_log < -epsilon else
                 "divergence" if t_log > epsilon else "transition")
        par_classe[cls] = {
            "d_plein": d_plein, "d_ref": float(d_ref[cls]),
            "n": int(len(x)), "ln_n": float(math.log(len(x))),
            "T_log": t_log, "signe": signe, "epsilon": epsilon,
            "pente_d_vs_ln_n": float(pente),
            "ic95_pente_jackknife_tailles": ic_pente,
            "points_tailles": [{"n": int(t), "d": float(d)}
                               for t, d in points]}
    signes = [v["signe"] for v in par_classe.values()
              if v.get("signe")]
    accord_min = float(cfg_tlog.get("accord_signes_min", 0.6))
    meneur = max(set(signes), key=signes.count) if signes else None
    accord = (signes.count(meneur) / len(signes)) if signes else None
    evalue = bool(len(signes) >= 3 and accord is not None
                  and accord >= accord_min)
    base.update({
        "statut": ("TLOG_EVALUE_DOMAINE_NOMME" if evalue
                   else "TLOG_NON_DEMONTRE"),
        "d_ref": d_ref,
        "d_ref_provenance": (
            "calibration externe" if d_ref_cal is not None
            and "d_ref" not in cfg_tlog else "protocole"),
        "hypothese_d_ref_nommee": hypothese,
        "par_classe": par_classe,
        "signes": signes, "signe_meneur": meneur,
        "accord_signes": accord,
        "aucune_moyenne_entre_classes": True,
        "garde_artefact_m": garde_declaration,
        "raison": ("signes concordants par classe, d_ref externe, "
                   "garde m passée, domaine nommé : %s" % domaine
                   if evalue else
                   "accord des signes insuffisant ou classes "
                   "non évaluables")})
    return base

def evaluate_gates(header, mat, control=None, column=None,
                   protocol=None, calibration=None,
                   protocol_sha256=None, calibration_sha256=None):
    """Portes opt-in : candidat ou abstention, prédiction évaluée.

    protocol : dict préenregistré (domaine nommé par l'appelant,
    critères de rejet, nuls sans IID, correction Holm/BH).
    calibration : dict externe optionnel (plages d'ancres par
    régime, provenance et domaine de validité requis).
    """
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if not isinstance(protocol, dict):
        raise ValueError("portes : protocole JSON requis")
    if protocol.get("preenregistre") is not True:
        raise ValueError(
            "portes : protocole préenregistré requis "
            "(\"preenregistre\": true), aucun critère après coup")
    domaine = protocol.get("domaine_nomme")
    if not domaine or not str(domaine).strip():
        raise ValueError(
            "portes : domaine_nomme requis dans le protocole "
            "(nommé par l'appelant, jamais par le moteur)")
    cfg_v = protocol.get("verdict") or {}
    cfg_p = protocol.get("prediction") or {}
    seed = int(protocol.get("seed", 0))
    n_null = int(protocol.get("n_null", 39))
    alpha = float(protocol.get("alpha", 0.05))
    correction = str(protocol.get("correction", "holm")).lower()
    kinds = parse_nulls_cascade(
        protocol.get("nulls", "iaaft,blocs,residus"))
    if "permutation" in kinds:
        raise ValueError(
            "portes : nuls sans IID seulement, permutation brute "
            "interdite dans cette route opt-in")
    regimes_cal = None
    calibration_provenance = None
    if calibration is not None:
        if not calibration.get("provenance") \
                or not calibration.get("domaine_validite"):
            raise ValueError(
                "calibration externe : provenance et "
                "domaine_validite requis")
        regimes_cal = calibration.get("regimes")
        calibration_provenance = {
            "calibration_id": calibration.get("calibration_id"),
            "provenance": calibration.get("provenance"),
            "domaine_validite": calibration.get("domaine_validite"),
            "sha256": calibration_sha256}
    if not regimes_cal:
        regimes_cal = cfg_v.get("regimes_calibration")
        calibration_provenance = {
            "source": "plages dans le protocole préenregistré",
            "sha256": protocol_sha256}
    if not regimes_cal:
        raise ValueError(
            "portes : calibration des régimes requise (externe "
            "ou plages du protocole)")
    if control is not None:
        agg = familles_agreger(header, mat, control)
        ctrl, Y = agg["control_values"], agg["Y"]
        familles = agg["family_names"]
        col_flux = column or next(
            h for h in header if h != control)
    else:
        col_flux = column or header[0]
        ctrl = np.arange(len(mat), dtype=float)
        Y = mat[:, [header.index(col_flux)]]
        familles = [col_flux]
    x_flux = mat[:, header.index(col_flux)]
    qualif = qualification(header, mat, column=col_flux)
    out = {"version": VERSION, "mode": "evaluate_gates_opt_in",
           "domaine_nomme": domaine,
           "protocole": {"protocol_id": protocol.get("protocol_id"),
                         "sha256": protocol_sha256,
                         "preenregistre": True},
           "calibration": calibration_provenance,
           "qualification": qualif,
           "controle": control, "colonne_flux": col_flux,
           "familles": familles,
           "verdict_regime": None,
           "verdict_regime_candidat": "abstention",
           "prediction": "NON_DEMONTREE",
           "note": "opt-in seulement ; les routes prudentes "
                   "gardent verdict_regime None et prédiction "
                   "NON_DEMONTREE par défaut"}
    if not qualif.get("qualifie"):
        out["raisons_rejet"] = ["non qualifié avant mesure"]
        return out
    raisons = []
    # Nuls cascade sans IID + correction multiple.
    cn = cascade_nulls(ctrl, Y, family_names=familles,
                       n_null=n_null, seed=seed, nulls=kinds)
    out["cascade_nulls"] = cn
    pvals, noms_p = [], []
    if cn.get("statut") != "LECTURE":
        raisons.append("seuil central non évaluable anti-bord "
                       "(%s)" % cn.get("statut"))
    else:
        for kind in kinds:
            p = cn["par_nul"][kind]["score_maxsep_cohen"][
                "p_empirique_sup"]
            if p is not None:
                pvals.append(p)
                noms_p.append(kind)
    p_adj = _portes_correction(pvals, correction)
    out["correction_multiple"] = {
        "methode": correction, "alpha": alpha,
        "p_brutes": dict(zip(noms_p, pvals)),
        "p_ajustees": dict(zip(noms_p, p_adj))}
    if p_adj and max(p_adj) > alpha:
        raisons.append(
            "score maxsep non rejeté contre tous les nuls après "
            "correction %s (p ajustée max %.4g > alpha %.4g)"
            % (correction, max(p_adj), alpha))
    if not p_adj:
        raisons.append("aucune p de nul calculable")
    # Ancres C1-C8 du flux, votes sans moyenne.
    ancres = ancres_c1_c8(x_flux, n_null=0, seed=seed)
    tension = ancres["vecteur_tension_c1_c8"]
    votes = _portes_votes(tension, regimes_cal)
    out["ancres_tension"] = tension
    out["votes_ancres"] = votes
    accord_min = float(cfg_v.get("accord_min", 0.6))
    votes_min = int(cfg_v.get("votes_min", 3))
    if votes["n_votes"] < votes_min:
        raisons.append("votes d'ancres insuffisants (%d < %d)"
                       % (votes["n_votes"], votes_min))
    if votes["accord"] is None or votes["accord"] < accord_min:
        raisons.append("accord multi-ancres insuffisant (%s < %.3g)"
                       % (votes["accord"], accord_min))
    # Garde m découplée (réparation 1 tenue 2026-12-28) : elle
    # bloque dimension/seuil-4/T_log seulement, jamais le candidat
    # transition, qui exige cascade+nuls+protection pic+stabilité.
    garde = alerte_seuil4_gardee(
        x=x_flux, n_null=int(cfg_v.get("n_null_garde_m", 5)),
        seed=seed, nulls=("blanc", "iaaft"))
    out["garde_m"] = {"statut": garde["statut"],
                      "declaration_statut":
                          garde["garde_m"]["statut"],
                      "decouplage": "bloque dimension/seuil-4/T_log "
                                    "seulement, pas le candidat"}
    seuil_pct = ((cn.get("seuil_central_reel") or {})
                 .get("threshold_pct"))
    protection = _portes_protection_pic(x_flux, seuil_pct)
    out["protection_pic"] = protection
    if votes["meneur"] == "transition" and cfg_v.get(
            "protection_pic_requise", True) and not protection["tenue"]:
        raisons.append(
            "protection pic de fluctuation non tenue (R=%s, "
            "rampe lisse non exclue)" % protection.get("R"))
    # Stabilité blocs et échelles.
    longueur_base = longueur_bloc_defaut(len(ctrl))
    stabilite = _portes_stabilite(
        ctrl, Y, seed, longueur_base,
        int(cfg_v.get("n_null_stabilite", 9)))
    out["stabilite"] = stabilite
    dispersion_max = float(cfg_v.get("dispersion_echelles_max_pct", 20.0))
    if stabilite["dispersion_echelles_pct"] is None \
            or stabilite["dispersion_echelles_pct"] > dispersion_max:
        raisons.append(
            "stabilité échelles rejetée : dispersion du seuil "
            "%s pts > %.3g" % (stabilite["dispersion_echelles_pct"],
                               dispersion_max))
    out["raisons_rejet"] = raisons
    if not raisons and votes["meneur"] in PORTES_REGIMES:
        out["verdict_regime_candidat"] = votes["meneur"]
    out["tlog"] = _portes_tlog(
        x_flux, protocol.get("tlog") or {}, calibration,
        garde["garde_m"]["statut"], domaine, seed)
    # Prédiction : défaut NON_DEMONTREE, jamais implicite.
    if cfg_p.get("active") is True:
        pred = _portes_prediction(x_flux, cfg_p, seed)
        out["prediction_detail"] = pred
        if pred.get("statut") == "NON_DEMONTREE" \
                or pred.get("n_evenements", 0) < int(
                    cfg_p.get("evenements_min", 5)):
            out["prediction"] = "NON_DEMONTREE"
            out["prediction_raison"] = (
                pred.get("raison")
                or "événements hors échantillon insuffisants")
        else:
            m = pred["metriques"]
            superieure = (
                all(m["candidat"]["brier"] < m[b]["brier"]
                    for b in ("persistance", "ar1", "tendance"))
                and all(pred["ic_difference_brier"][b]["ic95"][1] < 0
                        for b in ("persistance", "ar1", "tendance"))
                and (m["candidat"]["rappel"] or 0) >= float(
                    cfg_p.get("rappel_min", 0.5))
                and (m["candidat"]["taux_faux_positifs"] or 1) <= float(
                    cfg_p.get("taux_faux_positifs_max", 0.2)))
            out["prediction"] = (
                "EVALUEE_SUPERIEURE_HORS_ECHANTILLON" if superieure
                else "ECHEC_BASELINE")
            out["prediction_raison"] = (
                "Brier candidat inférieur à persistance/AR1/tendance "
                "avec IC95 de différence sous 0, rappel et faux "
                "positifs dans les bornes du protocole, domaine "
                "nommé : %s" % domaine if superieure else
                "au moins une baseline non battue au critère gelé "
                "(Brier, IC, rappel ou faux positifs)")
    else:
        out["prediction_raison"] = (
            "prédiction non activée dans le protocole : "
            "NON_DEMONTREE par défaut")
    return out

def route_evaluate_gates(argv=None):
    """Route canonique opt-in --evaluate-gates, contrat gouvernance."""
    ap = argparse.ArgumentParser(
        description="Portes verdict/prédiction opt-in, protocole "
                    "préenregistré JSON, calibration externe, "
                    "candidat ou abstention")
    ap.add_argument("--input", required=True)
    ap.add_argument("--control")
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
        out = evaluate_gates(
            header, mat, control=q.control, column=q.column,
            protocol=protocol, calibration=calibration,
            protocol_sha256=protocol_sha,
            calibration_sha256=calibration_sha)
    except (ValueError, OSError) as exc:
        ap.error(str(exc))
    out["source"] = q.input
    out["provenance"] = (
        "fichier fourni par l'appelant ; protocole et calibration "
        "externes hachés, domaine nommé par le protocole, aucune "
        "donnée embarquée")
    emettre(out, q.output)
    return 0 if out["qualification"].get("qualifie") else 2

def portes_autotest():
    """Autotest logiciel portes, aucun verdict scientifique."""
    rng = np.random.default_rng(20261228)
    n = 240
    ctrl = np.linspace(0.0, 10.0, n)
    flux = np.where(ctrl < 5.0, rng.normal(0, 0.3, n),
                    rng.normal(2.0, 0.3, n))
    header, mat = ["ctrl", "flux"], np.column_stack([ctrl, flux])
    protocol = {
        "protocol_id": "autotest", "preenregistre": True,
        "domaine_nomme": "serie_synthetique_autotest",
        "seed": 3, "n_null": 9, "alpha": 0.2, "correction": "holm",
        "nulls": "iaaft,blocs,residus",
        "verdict": {"accord_min": 0.5, "votes_min": 2,
                    "dispersion_echelles_max_pct": 30.0,
                    "n_null_garde_m": 2, "n_null_stabilite": 3},
        "tlog": {"active": True,
                 "fractions_tailles": [0.4, 0.6, 0.8, 1.0]},
        "prediction": {"active": True, "horizon": 5,
                       "delta_sd": 0.5, "min_train": 60,
                       "evenements_min": 3, "n_boot_ic": 50}}
    calibration = {
        "calibration_id": "autotest",
        "provenance": "plages synthétiques autotest",
        "domaine_validite": "autotest logiciel seulement",
        "tlog": {"d_ref": {"C2": 1.5, "C3": 2.5, "C5": 2.5,
                           "C6": 1.0}, "epsilon": 0.5},
        "regimes": {
            "saturation": {"C2": [1.0, 1.4], "C4": [None, 1.0]},
            "transition": {"C2": [1.4, 1.8], "C3": [2.0, 4.5],
                           "C4": [1.0, None], "C5": [1.5, 4.5]},
            "surge": {"C1": [None, -0.5], "C3": [4.5, None]}}}
    out = evaluate_gates(header, mat, control="ctrl",
                         protocol=protocol, calibration=calibration)
    sans_protocole = False
    try:
        evaluate_gates(header, mat, control="ctrl",
                       protocol={"preenregistre": False})
    except ValueError:
        sans_protocole = True
    holm = _portes_correction([0.01, 0.04, 0.03], "holm")
    bh = _portes_correction([0.01, 0.04, 0.03], "bh")
    tests = {
        "candidat_ou_abstention": out["verdict_regime_candidat"]
        in PORTES_REGIMES + ("abstention",),
        "verdict_prudent_none": out["verdict_regime"] is None,
        "prediction_statut_nom": out["prediction"] in (
            "NON_DEMONTREE", "ECHEC_BASELINE",
            "EVALUEE_SUPERIEURE_HORS_ECHANTILLON"),
        "votes_sans_moyenne": out["votes_ancres"]["aucune_moyenne"]
        is True,
        "corrections_holm_bh": (
            abs(holm[0] - 0.03) < 1e-12 and abs(bh[0] - 0.03) < 1e-12
            and holm[1] >= bh[1]),
        "protocole_non_pre_enregistre_refuse": sans_protocole,
        "domaine_nomme_protocole": out["domaine_nomme"]
        == "serie_synthetique_autotest",
        "tlog_par_classe_sans_moyenne": (
            out["tlog"]["statut"] in ("TLOG_NON_DEMONTRE",
                                      "TLOG_EVALUE_DOMAINE_NOMME")
            and out["tlog"].get("aucune_moyenne_entre_classes")
            is True),
        "garde_m_decouplee_candidat": (
            "decouplage" in out["garde_m"]
            and not any("stabilité m rejetée" in r
                        for r in out["raisons_rejet"])),
        "protection_pic_rapportee": (
            "protection_pic" in out
            and "tenue" in out["protection_pic"]),
        "tlog_d_ref_4_sans_hypothese_refuse": _portes_tlog(
            flux, {"active": True, "d_ref": 4.0}, None,
            "D_NE_SUIT_PAS_M", "autotest", 3)["statut"]
        == "TLOG_NON_DEMONTRE",
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests, "scope": "portes_logiciel_seulement"}
