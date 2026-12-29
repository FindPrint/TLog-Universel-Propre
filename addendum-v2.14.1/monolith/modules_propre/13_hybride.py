# Hybride supervisé explicite — non certifié, jamais diagnostic, décision humaine.

HYBRIDE_LABELS = {
    "statut": "NON_CERTIFIE",
    "usage": "PROTOTYPE_RECHERCHE_SUPERVISION_HUMAINE_OBLIGATOIRE",
    "diagnostic_automatise": False,
    "conclusion_clinique": None,
}

def _hybride_sigmoid(z):
    """Sigmoïde logistique."""
    z = np.clip(np.asarray(z, dtype=float), -60.0, 60.0)
    return 1.0 / (1.0 + np.exp(-z))

def _hybride_auc(y, p):
    """AUC rang de Mann-Whitney."""
    y = np.asarray(y, dtype=int).ravel()
    p = np.asarray(p, dtype=float).ravel()
    pos, neg = p[y == 1], p[y == 0]
    if not len(pos) or not len(neg):
        return None
    ranks = np.argsort(np.argsort(p), kind="stable").astype(float) + 1.0
    # Rang moyen en cas d'égalités.
    order = np.argsort(p, kind="stable")
    sorted_p = p[order]
    i = 0
    avg = ranks.copy()
    while i < len(p):
        j = i
        while j + 1 < len(p) and sorted_p[j + 1] == sorted_p[i]:
            j += 1
        avg[order[i:j + 1]] = np.mean(ranks[order[i:j + 1]])
        i = j + 1
    return float((avg[y == 1].sum() - len(pos) * (len(pos) + 1) / 2.0)
                 / (len(pos) * len(neg)))

def _hybride_metrics(y, p, threshold):
    """Métriques au seuil : rappel, précision, coûts."""
    y = np.asarray(y, dtype=int).ravel()
    p = np.asarray(p, dtype=float).ravel()
    pred = (p >= float(threshold)).astype(int)
    tp = int(np.sum((pred == 1) & (y == 1)))
    tn = int(np.sum((pred == 0) & (y == 0)))
    fp = int(np.sum((pred == 1) & (y == 0)))
    fn = int(np.sum((pred == 0) & (y == 1)))
    def ratio(a, b):
        return float(a / b) if b else None
    bins = np.linspace(0.0, 1.0, 11)
    ece, table = 0.0, []
    for lo, hi in zip(bins[:-1], bins[1:]):
        m = (p >= lo) & (p < hi if hi < 1.0 else p <= hi)
        if np.any(m):
            gap = abs(float(np.mean(p[m])) - float(np.mean(y[m])))
            ece += float(np.mean(m)) * gap
            table.append({"bin": [float(lo), float(hi)], "n": int(np.sum(m)),
                          "prob_moyenne": float(np.mean(p[m])),
                          "taux_observe": float(np.mean(y[m]))})
    return {
        "n": int(len(y)), "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "exactitude": ratio(tp + tn, len(y)),
        "rappel_sensibilite": ratio(tp, tp + fn),
        "specificite": ratio(tn, tn + fp),
        "precision": ratio(tp, tp + fp),
        "taux_faux_positifs": ratio(fp, fp + tn),
        "auc": _hybride_auc(y, p),
        "brier": float(np.mean((p - y) ** 2)) if len(y) else None,
        "ece_10_bins": float(ece), "calibration_bins": table,
        "seuil": float(threshold),
    }

def _hybride_stratified_folds(y, n_folds=5, seed=0):
    """Plis stratifiés déterministes par graine."""
    y = np.asarray(y, dtype=int).ravel()
    rng = np.random.default_rng(seed)
    folds = [[] for _ in range(int(n_folds))]
    for cls in (0, 1):
        idx = np.flatnonzero(y == cls)
        rng.shuffle(idx)
        for k, part in enumerate(np.array_split(idx, int(n_folds))):
            folds[k].extend(part.tolist())
    return [np.array(sorted(f), dtype=int) for f in folds]

def _hybride_fit_logistic(X, y, l2=1.0, max_iter=100):
    """Régression logistique L2 propre, Newton, intercept non pénalisé."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float).ravel()
    mu, sd = X.mean(axis=0), X.std(axis=0)
    sd = np.where(sd > 0, sd, 1.0)
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    w = np.zeros(Z.shape[1])
    penalty = np.eye(Z.shape[1]) * float(l2)
    penalty[0, 0] = 0.0
    for _ in range(int(max_iter)):
        p = _hybride_sigmoid(Z @ w)
        grad = Z.T @ (p - y) + penalty @ w
        s = np.clip(p * (1.0 - p), 1e-9, None)
        hess = (Z.T * s) @ Z + penalty + np.eye(Z.shape[1]) * 1e-9
        step = np.linalg.solve(hess, grad)
        w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return {"mu": mu, "sd": sd, "w": w, "l2": float(l2)}

def _hybride_predict_logit(model, X):
    """Logits du modèle logistique entraîné."""
    X = np.asarray(X, dtype=float)
    Z = np.column_stack([np.ones(len(X)), (X - model["mu"]) / model["sd"]])
    return Z @ model["w"]

def _hybride_fit_platt(logits, y):
    """Calibration de Platt sur logits."""
    z = np.asarray(logits, dtype=float).ravel()
    yy = np.asarray(y, dtype=float).ravel()
    a, b = 1.0, 0.0
    for _ in range(100):
        p = _hybride_sigmoid(a * z + b)
        r = p - yy
        s = np.clip(p * (1.0 - p), 1e-9, None)
        grad = np.array([np.sum(r * z), np.sum(r)])
        hess = np.array([[np.sum(s * z * z), np.sum(s * z)],
                         [np.sum(s * z), np.sum(s)]]) + np.eye(2) * 1e-9
        step = np.linalg.solve(hess, grad)
        a, b = a - step[0], b - step[1]
        if np.max(np.abs(step)) < 1e-12:
            break
    return {"methode": "platt", "a": float(a), "b": float(b)}

def _hybride_fit_isotonic(p, y):
    """Régression isotonique PAVA sur probabilités hors pli."""
    p = np.asarray(p, dtype=float).ravel()
    y = np.asarray(y, dtype=float).ravel()
    order = np.argsort(p, kind="stable")
    xs, ys = p[order], y[order]
    vals, weights, starts = [], [], []
    for i, v in enumerate(ys):
        vals.append(float(v)); weights.append(1.0); starts.append(i)
        while len(vals) > 1 and vals[-2] > vals[-1]:
            w = weights[-2] + weights[-1]
            v2 = (vals[-2] * weights[-2] + vals[-1] * weights[-1]) / w
            vals[-2:] = [v2]; weights[-2:] = [w]; starts.pop()
    fitted = np.empty(len(ys))
    bounds = starts + [len(ys)]
    for k, v in enumerate(vals):
        fitted[bounds[k]:bounds[k + 1]] = v
    return {"methode": "isotonique", "x": xs.tolist(),
            "y": np.clip(fitted, 0.0, 1.0).tolist()}

def _hybride_calibrate(calibrator, logits):
    """Probabilité calibrée depuis un logit."""
    logits = np.asarray(logits, dtype=float)
    if calibrator is None or calibrator.get("methode") == "aucune":
        return _hybride_sigmoid(logits)
    if calibrator["methode"] == "platt":
        return _hybride_sigmoid(calibrator["a"] * logits + calibrator["b"])
    p = _hybride_sigmoid(logits)
    return np.interp(p, calibrator["x"], calibrator["y"])

def _hybride_choose_threshold(y, p, target_recall=0.98, cost_fn=20.0):
    """Seuil coût asymétrique : rappel cible d'abord, sinon coût minimal."""
    y = np.asarray(y, dtype=int).ravel()
    p = np.asarray(p, dtype=float).ravel()
    candidates = np.unique(np.concatenate([[0.0], p, [1.0]]))
    rows = []
    for t in candidates:
        m = _hybride_metrics(y, p, float(t))
        rows.append((float(t), m))
    ok = [(t, m) for t, m in rows
          if (m["rappel_sensibilite"] or 0.0) >= float(target_recall)]
    if ok:
        # Plus haut seuil atteignant le rappel : moins de faux positifs.
        t, m = max(ok, key=lambda r: r[0])
        regle = "rappel_cible_atteint_seuil_maximal"
    else:
        t, m = min(rows, key=lambda r: float(cost_fn) * r[1]["fn"] + r[1]["fp"])
        regle = "rappel_cible_non_atteint_cout_minimal"
    return {"seuil": float(t), "regle": regle,
            "rappel_cible": float(target_recall), "cout_fn": float(cost_fn),
            "cout_fp": 1.0, "metriques_calibration": m}

def _hybride_audit(header, X, y, feature_names):
    """Couche 1 : qualification, dual zscore, dérive d'échelles."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=int).ravel()
    mat = np.column_stack([X, y.astype(float)])
    qual = qualification(list(feature_names) + ["label"], mat,
                            column=feature_names[0], order="unordered")
    dual = cascade_dual_zscore(list(feature_names) + ["label"], mat, "label")
    const = [feature_names[j] for j in range(X.shape[1])
             if np.ptp(X[:, j]) == 0]
    dup = []
    for j in range(X.shape[1]):
        for k in range(j):
            if np.array_equal(X[:, j], X[:, k]):
                dup.append([feature_names[k], feature_names[j]])
    return {
        "qualification": qual, "dual_zscore": dual,
        "colonnes_constantes": const, "colonnes_dupliquees": dup,
        "n": int(len(y)), "prevalence_label": float(np.mean(y)),
        "valeurs_finies": bool(np.isfinite(X).all()),
        "note": "audit agnostique avant modèle ; dual zscore diagnostic, "
                "pas verdict ; stabilité à lire en unités brutes",
    }

def _hybride_subgroup_bias(y, p, threshold, groups):
    """Métriques par sous-groupe, descriptif."""
    if groups is None:
        return {"statut": "NON_EVALUE", "raison": "aucune colonne groupe fournie"}
    groups = np.asarray(groups).ravel()
    out = {}
    for g in sorted(set(groups.tolist()), key=str):
        m = groups == g
        met = _hybride_metrics(y[m], p[m], threshold)
        met["avertissement_petit_n"] = bool(np.sum(m) < 30)
        out[str(g)] = met
    recalls = [v["rappel_sensibilite"] for v in out.values()
               if v["rappel_sensibilite"] is not None]
    fprs = [v["taux_faux_positifs"] for v in out.values()
            if v["taux_faux_positifs"] is not None]
    return {"statut": "DESCRIPTIF_NON_CONCLUANT", "par_groupe": out,
            "ecart_rappel_max": (float(max(recalls) - min(recalls))
                                 if len(recalls) > 1 else None),
            "ecart_fpr_max": (float(max(fprs) - min(fprs))
                              if len(fprs) > 1 else None),
            "note": "écarts descriptifs ; aucune conclusion d'équité "
                    "sans protocole, effectifs et revue humaine"}

def hybride_certification_checklist():
    """Dossier SaMD : checklist seulement, jamais une certification."""
    items = [
        ("usage_prevu_et_population", "A_DEFINIR_PAR_RESPONSABLE_QUALIFIE"),
        ("gestion_risque_iso_14971", "NON_FAIT"),
        ("systeme_qualite_iso_13485", "NON_FAIT"),
        ("cycle_vie_logiciel_iec_62304", "NON_FAIT"),
        ("aptitude_utilisation_iec_62366", "NON_FAIT"),
        ("evaluation_clinique_multicentrique", "NON_FAIT"),
        ("biais_sous_groupes_protocole", "NON_FAIT"),
        ("gouvernance_donnees_et_consentement", "NON_FAIT"),
        ("cybersecurite_et_journalisation", "NON_FAIT"),
        ("surveillance_post_commercialisation", "NON_FAIT"),
        ("supervision_medecin", "OBLIGATOIRE_DANS_INTERFACE"),
        ("juridiction_et_autorite_reglementaire", "NON_DETERMINEES"),
    ]
    return {"statut": "NON_CERTIFIE", "certification": None,
            "checklist": [{"item": k, "etat": v} for k, v in items],
            "note": "le code ne certifie rien ; certification = processus "
                    "externe, autorité compétente et responsable qualifié"}

def hybride_decision_humaine(probability, threshold,
                                clinician_id=None, decision=None,
                                rationale=None):
    """Interface médecin : sortie en attente, jamais un diagnostic."""
    base = {"probabilite_modele": float(probability),
            "seuil": float(threshold),
            "drapeau_revue_humaine": bool(probability >= threshold),
            "diagnostic": None, "statut": "EN_ATTENTE_DECISION_HUMAINE",
            "etiquettes": dict(HYBRIDE_LABELS)}
    if decision is None:
        return base
    if not clinician_id or not str(clinician_id).strip():
        raise ValueError("clinician_id requis pour enregistrer une décision")
    if decision not in ("revue_supplementaire", "pas_de_revue",
                        "donnees_insuffisantes"):
        raise ValueError("decision humaine hors vocabulaire contrôlé")
    base.update({"statut": "DECISION_HUMAINE_ENREGISTREE",
                 "clinician_id": str(clinician_id),
                 "decision_humaine": decision,
                 "justification": rationale,
                 "note": "décision de revue, pas diagnostic du logiciel"})
    return base

def hybride_train(X, y, feature_names=None, groups=None, enabled=False,
                     l2=1.0, n_folds=5, seed=0, calibration="platt",
                     target_recall=0.98, cost_fn=20.0, n_boot=200,
                     descriptive_bord=False):
    """Couches 1+2 : audit puis logistique L2 calibrée, si activée."""
    if not enabled:
        return {"statut": "NON_ACTIVE_EXPLICITE_REQUIS", "active": False,
                "etiquettes": dict(HYBRIDE_LABELS),
                "note": "couche hybride non active par défaut ; cœur "
                        "C1-C8 agnostique inchangé"}
    if not math.isfinite(float(l2)) or float(l2) < 0:
        raise ValueError("l2 fini >= 0 requis")
    if not math.isfinite(float(target_recall)) or \
            not (0.0 < float(target_recall) <= 1.0):
        raise ValueError("target_recall dans (0,1] requis")
    if not math.isfinite(float(cost_fn)) or float(cost_fn) <= 0:
        raise ValueError("cost_fn fini > 0 requis")
    if int(n_folds) < 2 or int(n_boot) < 0:
        raise ValueError("n_folds >= 2 et n_boot >= 0 requis")
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=int).ravel()
    if X.ndim != 2 or len(X) != len(y) or len(y) < 40:
        raise ValueError("X 2D, y aligné, n>=40 requis")
    if set(np.unique(y)) != {0, 1} or not np.isfinite(X).all():
        raise ValueError("labels binaires 0/1 et X fini requis")
    feature_names = list(feature_names or
                         ["x%d" % j for j in range(X.shape[1])])
    audit = _hybride_audit(feature_names, X, y, feature_names)
    if not audit["qualification"].get("qualifie"):
        return {"statut": "REFUSE_QUALIFICATION", "active": True,
                "audit": audit, "etiquettes": dict(HYBRIDE_LABELS),
                "diagnostic": None}
    folds = _hybride_stratified_folds(y, n_folds=n_folds, seed=seed)
    oof_logits = np.empty(len(y))
    for test in folds:
        train = np.setdiff1d(np.arange(len(y)), test)
        model = _hybride_fit_logistic(X[train], y[train], l2=l2)
        oof_logits[test] = _hybride_predict_logit(model, X[test])
    if calibration == "platt":
        calibrator = _hybride_fit_platt(oof_logits, y)
    elif calibration == "isotonique":
        calibrator = _hybride_fit_isotonic(_hybride_sigmoid(oof_logits), y)
    elif calibration == "aucune":
        calibrator = {"methode": "aucune"}
    else:
        raise ValueError("calibration: platt, isotonique ou aucune")
    oof_p = _hybride_calibrate(calibrator, oof_logits)
    choice = _hybride_choose_threshold(y, oof_p, target_recall, cost_fn)
    threshold = choice["seuil"]
    final = _hybride_fit_logistic(X, y, l2=l2)
    # Bootstrap des métriques hors pli, lignes appariées.
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(int(n_boot)):
        idx = rng.integers(0, len(y), len(y))
        if len(np.unique(y[idx])) < 2:
            continue
        mm = _hybride_metrics(y[idx], oof_p[idx], threshold)
        boots.append([mm["auc"], mm["rappel_sensibilite"],
                      mm["specificite"]])
    boots = np.array([[np.nan if v is None else v for v in r]
                      for r in boots], dtype=float)
    def ci(col):
        v = boots[:, col][np.isfinite(boots[:, col])]
        return ([float(np.percentile(v, 2.5)),
                 float(np.percentile(v, 97.5))] if len(v) else None)
    # Walk-forward supervisé seulement si ordre fourni par l'appelant :
    # ici axe = score hors pli, lecture cascade descriptive sans fuite.
    wf = cascade_walk_forward(oof_p, X)
    boot_axis = cascade_bootstrap_ci(oof_p, X, n_boot=min(100, n_boot),
                                   seed=seed)
    anti_bord = anti_bord_hybride(y, threshold, groups=groups, descriptive_bord=descriptive_bord)
    if not anti_bord["evaluable"] and not descriptive_bord:
        return {"statut": "BORD_NON_EVALUABLE", "active": True,
                "anti_bord": anti_bord, "audit_couche1": audit,
                "choix_seuil": dict(choice, seuil=None,
                                    masquage_reel=True),
                "modele": None,
                "etiquettes": dict(HYBRIDE_LABELS),
                "diagnostic": None, "conclusion_clinique": None,
                "note": "seuil ou effectifs au bord : aucun modèle "
                        "rapporté sauf lecture descriptive explicite"}
    return {
        "statut": "ENTRAINE_PROTOTYPE_NON_CERTIFIE", "active": True,
        "anti_bord": anti_bord,
        "lecture_descriptive_bord": bool(
            descriptive_bord and not anti_bord["evaluable"]),
        "version": VERSION,
        "etiquettes": dict(HYBRIDE_LABELS),
        "audit_couche1": audit,
        "modele": {"type": "regression_logistique_L2_numpy",
                   "feature_names": feature_names,
                   "mu": final["mu"].tolist(), "sd": final["sd"].tolist(),
                   "w": final["w"].tolist(), "l2": float(l2),
                   "calibrator": calibrator, "seuil": threshold},
        "choix_seuil": choice,
        "validation_croisee_stratifiee": {
            "n_folds": int(n_folds), "seed": int(seed),
            "metriques_hors_pli": _hybride_metrics(y, oof_p, threshold),
            "bootstrap_ic95": {"auc": ci(0), "rappel": ci(1),
                               "specificite": ci(2)},
            "bootstrap_axe_v62": boot_axis, "walk_forward_v62": wf},
        "biais_sous_groupes": _hybride_subgroup_bias(
            y, oof_p, threshold, groups),
        "certification": hybride_certification_checklist(),
        "supervision": "decision_humaine_obligatoire",
        "diagnostic": None, "conclusion_clinique": None,
    }

def hybride_predict(trained, X, groups=None):
    """Probabilités + drapeaux de revue ; jamais un diagnostic."""
    if not trained.get("active") or "modele" not in trained:
        return {"statut": "NON_ACTIVE_OU_NON_ENTRAINE", "diagnostic": None,
                "etiquettes": dict(HYBRIDE_LABELS)}
    m = trained["modele"]
    model = {"mu": np.array(m["mu"]), "sd": np.array(m["sd"]),
             "w": np.array(m["w"])}
    logits = _hybride_predict_logit(model, np.asarray(X, dtype=float))
    p = _hybride_calibrate(m["calibrator"], logits)
    return {"statut": "EN_ATTENTE_DECISION_HUMAINE",
            "probabilites": p.tolist(), "seuil": m["seuil"],
            "drapeaux_revue_humaine": (p >= m["seuil"]).tolist(),
            "diagnostic": None, "etiquettes": dict(HYBRIDE_LABELS)}

def hybride_validation_multicentrique(cohorts, enabled=False, **kw):
    """Leave-one-center-out : cohorte externe jamais dans l'entraînement."""
    if not enabled:
        return {"statut": "NON_ACTIVE_EXPLICITE_REQUIS", "active": False,
                "etiquettes": dict(HYBRIDE_LABELS)}
    names = list(cohorts)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            xa, ya = np.asarray(cohorts[a][0], float), np.asarray(
                cohorts[a][1], float)
            xb, yb = np.asarray(cohorts[b][0], float), np.asarray(
                cohorts[b][1], float)
            if xa.shape == xb.shape and ya.shape == yb.shape and \
                    np.array_equal(xa, xb) and np.array_equal(ya, yb):
                raise ValueError(
                    "cohortes DEV/HELD identiques refusées : %r %r"
                    % (a, b))
    if len(names) < 2:
        raise ValueError("au moins deux cohortes/centres requis")
    results = {}
    for held in names:
        Xtr = np.vstack([np.asarray(cohorts[n][0], float)
                         for n in names if n != held])
        ytr = np.concatenate([np.asarray(cohorts[n][1], int).ravel()
                              for n in names if n != held])
        Xte = np.asarray(cohorts[held][0], float)
        yte = np.asarray(cohorts[held][1], int).ravel()
        gte = cohorts[held][2] if len(cohorts[held]) > 2 else None
        trained = hybride_train(Xtr, ytr, enabled=True, **kw)
        pred = hybride_predict(trained, Xte)
        p = np.array(pred["probabilites"])
        results[str(held)] = {
            "n_externe": int(len(yte)),
            "metriques_externes": _hybride_metrics(
                yte, p, trained["modele"]["seuil"]),
            "biais_sous_groupes": _hybride_subgroup_bias(
                yte, p, trained["modele"]["seuil"], gte),
            "cohorte_dans_entrainement": False,
            "independence": "NOT_ESTABLISHED_BY_DISTINCT_FILES"}
    return {"statut": "VALIDATION_EXTERNE_DESCRIPTIVE_NON_CERTIFIEE",
            "protocole": "leave-one-center-out, cohortes jamais mélangées "
                         "avec la cohorte testée, seuil figé hors cohorte",
            "par_centre": results,
            "certification": hybride_certification_checklist(),
            "diagnostic": None, "conclusion_clinique": None,
            "etiquettes": dict(HYBRIDE_LABELS)}

def route_hybride_moteur(argv=None):
    """Moteur hybride : inactif sans activation explicite."""
    ap = argparse.ArgumentParser(
        description="Hybride supervisé explicite, NON CERTIFIÉ, "
                    "supervision humaine obligatoire")
    ap.add_argument("--input", required=True)
    ap.add_argument("--label", required=True)
    ap.add_argument("--group")
    ap.add_argument("--center")
    ap.add_argument("--enable-hybride", action="store_true",
                    help="activation explicite requise")
    ap.add_argument("--l2", type=float, default=1.0)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--calibration", default="platt",
                    choices=["platt", "isotonique", "aucune"])
    ap.add_argument("--target-recall", type=float, default=0.98)
    ap.add_argument("--cost-fn", type=float, default=20.0)
    ap.add_argument("--descriptive-bord", action="store_true")
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    if not q.enable_hybride:
        out = {"statut": "NON_ACTIVE_EXPLICITE_REQUIS", "active": False,
               "etiquettes": dict(HYBRIDE_LABELS),
               "note": "relancer avec --enable-hybride pour activer"}
        emettre(out, q.output)
        return 2
    header, mat = charger_tableau(q.input)
    li = header.index(q.label)
    gi = header.index(q.group) if q.group else None
    ci = header.index(q.center) if q.center else None
    feat = [j for j in range(len(header)) if j not in (li, gi, ci)]
    X, y = mat[:, feat], mat[:, li].astype(int)
    groups = mat[:, gi] if gi is not None else None
    out = hybride_train(
        X, y, feature_names=[header[j] for j in feat], groups=groups,
        enabled=True, l2=q.l2, n_folds=q.folds, seed=q.seed,
        calibration=q.calibration, target_recall=q.target_recall,
        cost_fn=q.cost_fn, descriptive_bord=q.descriptive_bord)
    if ci is not None and out.get("modele"):
        cohorts = {}
        for c in sorted(set(mat[:, ci].tolist())):
            m = mat[:, ci] == c
            cohorts[str(c)] = (X[m], y[m],
                               groups[m] if groups is not None else None)
        out["validation_multicentrique"] =\
            hybride_validation_multicentrique(
                cohorts, enabled=True, l2=q.l2, n_folds=q.folds,
                seed=q.seed, calibration=q.calibration,
                target_recall=q.target_recall, cost_fn=q.cost_fn)
    out["source"] = q.input
    out["provenance"] = ("fichier fourni par l'appelant ; nature des "
                         "lignes à déclarer par l'appelant, aucune "
                         "donnée embarquée")
    emettre(out, q.output)
    return 0

def hybride_autotest():
    """Autotest logiciel hybride, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    # Synthétique étiqueté, aucun patient, aucune conclusion clinique.
    def cohort(n, shift):
        y = rng.integers(0, 2, n)
        X = rng.normal(0, 1, (n, 4)) + shift
        X[:, 0] += 1.6 * y
        X[:, 1] += 0.9 * y
        groups = rng.integers(0, 2, n)
        return X, y, groups
    X, y, groups = cohort(240, 0.0)
    inactif = hybride_train(X, y)
    trained = hybride_train(X, y, groups=groups, enabled=True,
                               n_boot=30)
    pred = hybride_predict(trained, X[:5])
    multi = hybride_validation_multicentrique(
        {"synthetique_A": cohort(160, 0.0),
         "synthetique_B": cohort(160, 0.25)},
        enabled=True, n_boot=10)
    attente = hybride_decision_humaine(0.9, 0.5)
    decide = hybride_decision_humaine(
        0.9, 0.5, clinician_id="clinicien-test",
        decision="revue_supplementaire", rationale="autotest synthétique")
    met = trained["validation_croisee_stratifiee"]["metriques_hors_pli"]
    tests = {
        "non_actif_par_defaut": inactif["statut"] == "NON_ACTIVE_EXPLICITE_REQUIS",
        "audit_qualification": trained["audit_couche1"]["qualification"]["qualifie"],
        "auc_synthetique": (met["auc"] or 0) > 0.75,
        "seuil_cout_asymetrique": trained["choix_seuil"]["cout_fn"] == 20.0,
        "calibration_presente": met["brier"] is not None,
        "sous_groupes": trained["biais_sous_groupes"]["statut"]
                        == "DESCRIPTIF_NON_CONCLUANT",
        "multicentrique_separe": all(
            not v["cohorte_dans_entrainement"]
            for v in multi["par_centre"].values()),
        "non_certifie": trained["certification"]["statut"] == "NON_CERTIFIE",
        "pas_de_diagnostic": pred["diagnostic"] is None
                             and attente["diagnostic"] is None,
        "decision_humaine": decide["statut"]
                            == "DECISION_HUMAINE_ENREGISTREE",
    }
    return {"all_passed": all(tests.values()), "passed": sum(tests.values()),
            "total": len(tests), "checks": tests,
            "scope": "hybride_synthetique_logiciel_non_certifie"}

def route_hybride(argv=None):
    """Hybride explicite seulement : inactif sans --enable-hybride,
    jamais diagnostic."""
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = route_hybride_moteur(argv)
    texte = buf.getvalue()
    try:
        out = json.loads(texte)
    except Exception:
        sys.stdout.write(texte)
        return int(rc or 0)
    if isinstance(out, dict) and out.get("statut") == "NON_ACTIVE_EXPLICITE_REQUIS":
        out["statut"] = "NON_ACTIVE_EXPLICITE_REQUIS"
        out["note"] = ("relancer avec --enable-hybride pour activer "
                       "explicitement ; non certifié, jamais diagnostic")
    # --output éventuel : réécrire le fichier avec l'étiquette propre.
    output = None
    argv = list(argv or [])
    for i, a in enumerate(argv):
        if a == "--output" and i + 1 < len(argv):
            output = argv[i + 1]
        elif a.startswith("--output="):
            output = a.split("=", 1)[1]
    emettre(out, output)
    return int(rc or 0)
