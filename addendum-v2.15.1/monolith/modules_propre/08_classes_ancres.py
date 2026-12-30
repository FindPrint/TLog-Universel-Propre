# Classes C1-C8, ancres, garde m — C1 confinement, C4 ralentissement, champs C2/C3/C5/C6, C7 nulls simples, C8 IAAFT seul, garde anti-artefact m.

ROLES_CLASSES = {
    "C1": "confinement", "C2": "saturation-rugosite",
    "C3": "criticite-transition", "C4": "criticite-ralentissement",
    "C5": "dynamique-complexite", "C6": "chaos", "C7": "nulls",
}

CHAMPS_PAR_CLASSE = {"C2": "rugosite", "C3": "transition", "C5": "complexite", "C6": "chaos"}

def c1_confinement(x):
    """C1 confinement, mesures directes (formules dev8 gelées)."""
    x = np.asarray(x, dtype=float).ravel()
    n = len(x)
    q, h = max(1, n // 4), max(1, n // 2)
    std_first = float(np.std(x[:q])); std_last = float(np.std(x[-q:]))
    # Excursion invariante par translation : écart maximal à la
    # médiane de chaque moitié. L'origine n'a pas à être déclarée.
    med_first = float(np.median(x[:h]))
    med_last = float(np.median(x[h:])) if n > h else med_first
    maxabs_first = float(np.max(np.abs(x[:h] - med_first)))
    maxabs_last = (float(np.max(np.abs(x[h:] - med_last)))
                   if n > h else maxabs_first)
    sd = float(np.std(x))
    return {
        "ratio_ecart_type_dernier_premier_quart":
            std_last / std_first if std_first > 0 else None,
        "ratio_excursion_mediane_deuxieme_premiere_moitie_invariante_translation":
            maxabs_last / maxabs_first if maxabs_first > 0 else None,
        "moins_log_ratio_ecart_type": float(-np.log(
            max(std_last, 1e-300) / max(std_first, 1e-300))),
        "moins_log_ratio_etendue": float(-np.log(
            max(maxabs_last, 1e-300) / max(maxabs_first, 1e-300))),
        "derive_moyenne_normalisee":
            float((np.mean(x[h:]) - np.mean(x[:h])) / sd) if sd > 0 else None,
    }

def c4_ralentissement(x):
    """C4 ralentissement : lag-1, tau intégré, susceptibilité (variance)."""
    x = np.asarray(x, dtype=float).ravel()
    xc = x - np.mean(x); var = float(np.var(x))
    lag1 = float(np.corrcoef(x[:-1], x[1:])[0, 1]) if var > 0 and len(x) > 2 else None
    tau = None
    if var > 0:
        ac = np.correlate(xc, xc, "full")[len(xc) - 1:] / (len(xc) * var)
        wmax = min(500, len(ac) - 1)
        neg = np.where(ac[1:wmax] < 0)[0]
        w = int(neg[0]) + 1 if len(neg) else wmax
        tau = float(0.5 + np.sum(ac[1:w]))
    return {"lag1": lag1, "tau_integre": tau,
            "log_tau_integre": float(np.log(tau)) if tau and tau > 0 else None,
            "susceptibilite_variance": var}

def _entree_classe(role, champs):
    """Entrée de classe : champs, indice descriptif."""
    nums = [float(v) for v in champs.values()
            if isinstance(v, (int, float)) and np.isfinite(v)]
    entry = {"role": role, "champs": champs, "n_numeriques": len(nums)}
    if nums:
        entry["indice_descriptif_non_commensurable"] = float(np.median(nums))
        entry["note_indice"] = ("médiane de champs hétérogènes, "
            "composition variable si un champ est absent ; pas une "
            "dimension, ne pas comparer entre classes")
        entry["dispersion_iqr"] = [float(np.percentile(nums, 25)),
                                    float(np.percentile(nums, 75))]
    return entry

def ancres_classes_base(x, n_null=0, seed=0, nulls=NULLS_DEFAUT,
                        block_len=None):
    """Lecture C1-C7 d'une série, sans verdict de régime.

    Qualification faite par la route avant cet appel. C7 rang contre
    nul seulement si n_null > 0. Aucune moyenne globale.
    """
    x = np.asarray(x, dtype=float).ravel()
    if not np.isfinite(x).all():
        raise ValueError("non-finis refusés, aucun filtrage silencieux")
    n = len(x)
    if n < 30:
        raise ValueError("série trop courte pour la batterie")
    battery = batterie_champs(x)
    classes = {}
    classes["C1"] = _entree_classe(
        ROLES_CLASSES["C1"], c1_confinement(x))
    for new_cls, old_cls in CHAMPS_PAR_CLASSE.items():
        champs = {}
        for f in CHAMPS_BATTERIE_PAR_GROUPE[old_cls]:
            v = battery.get(f)
            champs[f] = float(v) if isinstance(v, (int, float))\
                and np.isfinite(v) else v
        classes[new_cls] = _entree_classe(ROLES_CLASSES[new_cls], champs)
        if new_cls == "C3":
            classes["C4"] = _entree_classe(
                ROLES_CLASSES["C4"], c4_ralentissement(x))
    # ordre C1..C6
    classes = {k: classes[k] for k in ("C1", "C2", "C3", "C4", "C5", "C6")}
    c7 = {"role": ROLES_CLASSES["C7"], "n_null_par_nul": int(n_null),
          "nulls": list(nulls) if int(n_null) > 0 else [],
          "note": "référence transversale, qualifie les relations, "
                  "pas une ancre d, aucun verdict"}
    if int(n_null) > 0:
        rng = np.random.default_rng(int(seed))
        rang = {}
        for kind in nulls:
            null_series = [serie_nulle(x, kind, rng,
                                       block_len=block_len)
                           for _ in range(int(n_null))]
            null_batt = [batterie_champs(y) for y in null_series]
            null_c1 = [c1_confinement(y) for y in null_series]
            null_c4 = [c4_ralentissement(y) for y in null_series]
            per_class = {}
            sources = {"C1": null_c1, "C4": null_c4}
            for cls in ("C1", "C2", "C3", "C4", "C5", "C6"):
                champs_rang = {}
                for f, real in classes[cls]["champs"].items():
                    if cls in sources:
                        vals = [d.get(f) for d in sources[cls]]
                    else:
                        vals = [b.get(f) for b in null_batt]
                    champs_rang[f] = _rang_contre_nul(
                        real if isinstance(real, float) else None, vals)
                per_class[cls] = champs_rang
            rang[kind] = per_class
        c7["rang_contre_nul_par_classe"] = rang
        c7["cout_batteries"] = 1 + len(nulls) * int(n_null)
    classes["C7"] = c7
    # C1/C4 : mesures hétérogènes, score nommé, pas de médiane mélangée.
    c1 = classes["C1"]["champs"]; c4 = classes["C4"]["champs"]
    classes["C1"]["score_confinement"] = float(np.mean([
        c1["moins_log_ratio_ecart_type"], c1["moins_log_ratio_etendue"]]))
    classes["C1"].pop("indice_descriptif_non_commensurable", None)
    classes["C4"]["score_ralentissement_log_tau"] = c4["log_tau_integre"]
    classes["C4"].pop("indice_descriptif_non_commensurable", None)
    tension = {cls: classes[cls].get("indice_descriptif_non_commensurable")
               for cls in ("C2", "C3", "C5", "C6")}
    tension["C1"] = classes["C1"]["score_confinement"]
    tension["C4"] = classes["C4"]["score_ralentissement_log_tau"]
    tension = {k: tension[k] for k in ("C1", "C2", "C3", "C4", "C5", "C6")}
    tension["C7"] = None
    return {
        "version": VERSION, "n": int(n),
        "theorie_sha256": THEORIE_C1_C8_SHA256,
        "classes": classes, "vecteur_tension_c1_c8_base": tension,
        "note_vecteur_tension": ("composantes non commensurables : "
            "score confinement log-ratio, log tau C4, indices "
            "descriptifs médians C2/C3/C5/C6 ; ne pas comparer "
            "entre classes"),
        "aucune_moyenne_globale": True, "verdict_regime": None,
        "note": ("réseau non linéaire, coexistence possible, "
                 "référence 4 et T_log non démontrés"),
    }

GARDE_M_DEFAUT = (2, 3, 4, 5, 6, 7, 8)

GARDE_M_PENTE_SUIT = (0.7, 1.3)   # pente d vs m « proche de 1 »

GARDE_M_CORR_MIN = 0.9

GARDE_M_INTERVALLE_SEUIL4 = (3.5, 4.5)

GARDE_M_ESTIMATEURS = ("TwoNN", "LevinaBickel")

GARDE_M_NULS_C7 = ("blanc", "iaaft")

def _garde_m_parse(m_declared):
    """m déclaré : entier ou itérable d'entiers, 2..32, trié unique."""
    if isinstance(m_declared, (int, np.integer)) and not isinstance(
            m_declared, (bool, np.bool_)):
        vals = [int(m_declared)]
    else:
        try:
            vals = list(m_declared)
        except TypeError:
            raise ValueError(
                "m_declared: entier ou itérable d'entiers requis") from None
    out = []
    for v in vals:
        if (isinstance(v, (bool, np.bool_))
                or not isinstance(v, (int, np.integer))
                or not 2 <= int(v) <= 32):
            raise ValueError("m_declared: chaque m entier entre 2 et 32")
        out.append(int(v))
    out = sorted(set(out))
    if not out:
        raise ValueError("m_declared: au moins un m requis")
    return out

def _garde_m_cloud(x, m, retard, n_vecteurs):
    """Nuage plongé pour la garde m."""
    idx = (np.arange(n_vecteurs)[:, None]
           + retard * np.arange(m)[None, :])
    return x[idx]

def _garde_m_d_par_m(x, m_list, retard=1):
    """d(m) TwoNN/LB delay, nombre de vecteurs constant quel que soit m."""
    x = np.asarray(x, dtype=float).ravel()
    if not np.isfinite(x).all():
        raise ValueError("non-finis refusés, aucun filtrage silencieux")
    retard = _qualification_entier(retard, "retard", 1, 1000)
    # Vecteurs constants quel que soit m, construction dev8 :
    # n - retard*max(m) départs (1016 pour n=1024, m<=8, retard 1).
    n_vecteurs = len(x) - retard * max(m_list)
    if n_vecteurs < 30:
        raise ValueError(
            "série trop courte pour le balayage m déclaré "
            "(vecteurs delay < 30)")
    d = {est: {} for est in GARDE_M_ESTIMATEURS}
    for m in m_list:
        cloud = _garde_m_cloud(x, m, retard, n_vecteurs)
        d["TwoNN"][str(m)] = two_nn_points(cloud)
        d["LevinaBickel"][str(m)] = levina_bickel_cloud(cloud, k=10)
    return d, int(n_vecteurs)

def _garde_m_normalise_d(d_par_m, m_list):
    """Accepte {est:{m:d}} ou le format dev8 {m:{est:d}}."""
    if not isinstance(d_par_m, dict):
        raise ValueError("d_par_m: dict requis")
    out = {est: {} for est in GARDE_M_ESTIMATEURS}
    if any(est in d_par_m for est in GARDE_M_ESTIMATEURS):
        for est in GARDE_M_ESTIMATEURS:
            src = d_par_m.get(est) or {}
            for m in m_list:
                v = src.get(str(m), src.get(m))
                out[est][str(m)] = (float(v) if isinstance(
                    v, (int, float)) and np.isfinite(v) else None)
    else:
        for m in m_list:
            src = d_par_m.get(str(m), d_par_m.get(m)) or {}
            for est in GARDE_M_ESTIMATEURS:
                v = src.get(est)
                out[est][str(m)] = (float(v) if isinstance(
                    v, (int, float)) and np.isfinite(v) else None)
    return out

def _garde_m_pente(d_est, m_list):
    """Pente OLS d vs m, corrélation, verdict suit_m (None si non testable)."""
    pts = [(float(m), float(d_est[str(m)])) for m in m_list
           if d_est.get(str(m)) is not None]
    base = {"n_m_finis": len(pts), "pente_d_vs_m": None,
            "ordonnee_origine": None, "correlation": None,
            "suit_m": None, "testable": False}
    if len(pts) < 3:
        base["raison"] = ("balayage m non testable : moins de 3 valeurs "
                          "d(m) finies, la pente ne peut pas être lue")
        return base
    mv = np.asarray([p[0] for p in pts])
    dv = np.asarray([p[1] for p in pts])
    if np.ptp(mv) == 0:
        base["raison"] = "un seul m distinct : pente non testable"
        return base
    pente, ordonnee = np.polyfit(mv, dv, 1)
    corr = (float(np.corrcoef(mv, dv)[0, 1])
            if np.ptp(dv) > 0 else 0.0)
    lo, hi = GARDE_M_PENTE_SUIT
    suit = bool(lo <= float(pente) <= hi and corr >= GARDE_M_CORR_MIN)
    base.update({"pente_d_vs_m": float(pente),
                 "ordonnee_origine": float(ordonnee),
                 "correlation": corr, "suit_m": suit, "testable": True,
                 "critere_suit_m": {
                     "pente_entre": [lo, hi],
                     "correlation_min": GARDE_M_CORR_MIN}})
    return base

def garde_m_declaration(x=None, m_declared=GARDE_M_DEFAUT,
                           retard=1, d_par_m=None):
    """Déclaration m + pente d(m) par estimateur, sans alerte ni verdict.

    x : série (d(m) calculé delay, retard déclaré, vecteurs constants,
    valeurs brutes, TwoNN trim 0,10 et LevinaBickel k=10 du monolithe),
    ou d_par_m fourni tel quel (relecture de checkpoints).
    """
    m_list = _garde_m_parse(m_declared)
    retard = _qualification_entier(retard, "retard", 1, 1000)
    n = n_vecteurs = None
    if d_par_m is not None:
        d = _garde_m_normalise_d(d_par_m, m_list)
        source = "d_par_m_fourni"
    elif x is not None:
        xv = np.asarray(x, dtype=float).ravel()
        if not np.isfinite(xv).all():
            raise ValueError("non-finis refusés, aucun filtrage silencieux")
        n = int(len(xv))
        d, n_vecteurs = _garde_m_d_par_m(xv, m_list, retard)
        source = "serie_delay"
    else:
        raise ValueError("garde_m_declaration: x ou d_par_m requis")
    pentes = {est: _garde_m_pente(d[est], m_list)
              for est in GARDE_M_ESTIMATEURS}
    suit = [est for est in GARDE_M_ESTIMATEURS
            if pentes[est]["suit_m"] is True]
    non_testable = [est for est in GARDE_M_ESTIMATEURS
                    if not pentes[est]["testable"]]
    if suit:
        statut = "ARTEFACT_M_SUSPECT"
    elif non_testable:
        statut = "NON_TESTABLE_M"
    else:
        statut = "D_NE_SUIT_PAS_M"
    return {
        "version": VERSION,
        "m_declares": m_list, "retard": retard, "n": n,
        "n_vecteurs_delay_constant": n_vecteurs, "source_d": source,
        "estimateurs": list(GARDE_M_ESTIMATEURS),
        "d_par_m": d, "pentes": pentes,
        "estimateurs_suivant_m": suit,
        "estimateurs_non_testables": non_testable,
        "statut": statut,
        "avertissement": (
            "d suit m (pente proche de 1) pour %s : d≈4 à m=4 est un "
            "artefact de reconstruction, alerte seuil 4 refusée pour "
            "cet estimateur" % ", ".join(suit) if suit else
            "balayage m non testable pour %s : alerte seuil 4 refusée "
            "tant que la pente d(m) n'est pas lue"
            % ", ".join(non_testable) if non_testable else None),
        "aucun_verdict_regime": True,
        "reference4_demontree": False,
    }

def _garde_m_hors_nul(rank):
    """Rang hors nul, deux côtés."""
    if isinstance(rank, bool):
        return rank
    if isinstance(rank, dict):
        if rank.get("qualification") == "hors_nul":
            return True
        if rank.get("qualification") in ("dans_le_nul", "bord_du_nul",
                                         "dans_nul"):
            return False
        if isinstance(rank.get("hors_nul"), bool):
            return rank["hors_nul"]
    return None

def _garde_m_c7_lookup(c7_rangs, est, m):
    """Rang C7 d'une composante : {est:{m:{nul:rang}}} ou héritage
    dev8 {est:{nul:rang}} qui ne vaut que pour m=4. None si absent."""
    if not isinstance(c7_rangs, dict) or est not in c7_rangs:
        return None
    src = c7_rangs[est]
    if not isinstance(src, dict):
        return None
    if str(m) in src or m in src:
        return src.get(str(m), src.get(m))
    if any(k in src for k in GARDE_M_NULS_C7):
        return src if int(m) == 4 else None
    return None

def _garde_m_c7_calcule(x, m_list, retard, n_null, seed, nulls,
                        block_len=None):
    """Lecture C7 rang nul des composantes d(m), blanc et IAAFT."""
    rng = np.random.default_rng(int(seed))
    rangs = {est: {} for est in GARDE_M_ESTIMATEURS}
    d_reel, _ = _garde_m_d_par_m(x, m_list, retard)
    for kind in nulls:
        vals = {est: {str(m): [] for m in m_list}
                for est in GARDE_M_ESTIMATEURS}
        for _ in range(int(n_null)):
            xs = serie_nulle(x, kind, rng, block_len=block_len)
            d_nul, _ = _garde_m_d_par_m(xs, m_list, retard)
            for est in GARDE_M_ESTIMATEURS:
                for m in m_list:
                    vals[est][str(m)].append(d_nul[est][str(m)])
        for est in GARDE_M_ESTIMATEURS:
            for m in m_list:
                rangs[est].setdefault(str(m), {})[kind] = _rang_contre_nul(
                    d_reel[est][str(m)], vals[est][str(m)])
    return rangs

def alerte_seuil4_gardee(x=None, m_declared=GARDE_M_DEFAUT,
                            retard=1, d_par_m=None, c7_rangs=None,
                            n_null=0, seed=0,
                            nulls=GARDE_M_NULS_C7,
                            intervalle=GARDE_M_INTERVALLE_SEUIL4,
                            block_len=None):
    """Alerte seuil 4 gardée : artefact m d'abord, C7 obligatoire ensuite.

    Composante candidate : d(m) dans l'intervalle déclaré, par
    estimateur et par m déclaré. Elle ne devient alerte que si
    (1) la pente d(m) de son estimateur est testable et ne suit pas m,
    et (2) une lecture C7 la place hors nul blanc ET hors nul IAAFT
    (c7_rangs fourni, ou calculée si n_null > 0 et x fourni).
    Sans C7, avec C7 dans le nul, si d suit m, ou sans balayage m
    testable : refus nommé, jamais d'alerte silencieuse.
    """
    m_list = _garde_m_parse(m_declared)
    lo = _qualification_fini(intervalle[0], "intervalle[0]", -1e9, 1e9)
    hi = _qualification_fini(intervalle[1], "intervalle[1]", -1e9, 1e9)
    if not lo < hi:
        raise ValueError("intervalle seuil 4: borne basse < borne haute")
    declaration = garde_m_declaration(
        x=x, m_declared=m_list, retard=retard, d_par_m=d_par_m)
    c7_source = "fourni" if c7_rangs is not None else None
    if c7_rangs is None and int(n_null) > 0:
        if x is None:
            raise ValueError(
                "C7 à calculer (n_null > 0) exige la série x")
        nulls = parse_nulls_cascade(list(nulls))
        for kind in nulls:
            if kind not in NULLS_CASCADE_AUTORISES:
                raise ValueError("nul C7 inconnu : %r" % (kind,))
        xv = np.asarray(x, dtype=float).ravel()
        if not np.isfinite(xv).all():
            raise ValueError("non-finis refusés, aucun filtrage silencieux")
        c7_rangs = _garde_m_c7_calcule(
            xv, m_list, retard, int(n_null), seed, nulls,
            block_len=block_len)
        c7_source = "calcule_n_null_%d" % int(n_null)
    composantes = []
    for est in GARDE_M_ESTIMATEURS:
        pente = declaration["pentes"][est]
        for m in m_list:
            v = declaration["d_par_m"][est][str(m)]
            if v is None or not lo <= v <= hi:
                continue
            rang = _garde_m_c7_lookup(c7_rangs, est, m)
            hors = {}
            if isinstance(rang, dict):
                for kind in GARDE_M_NULS_C7:
                    hors[kind] = _garde_m_hors_nul(rang.get(kind))
            if not pente["testable"]:
                statut_c, raison = (
                    "REFUSEE_NON_TESTABLE_M",
                    "pente d(m) non lue (balayage m insuffisant)")
            elif pente["suit_m"]:
                statut_c, raison = (
                    "REFUSEE_ARTEFACT_M",
                    "d suit m (pente %.3f, corrélation %.3f) : "
                    "d≈4 à m=4 par construction"
                    % (pente["pente_d_vs_m"], pente["correlation"]))
            elif rang is None or any(
                    hors.get(k) is None for k in GARDE_M_NULS_C7):
                statut_c, raison = (
                    "REFUSEE_SANS_C7",
                    "lecture C7 rang nul blanc+IAAFT absente ou "
                    "incomplète pour cette composante")
            elif not all(hors[k] for k in GARDE_M_NULS_C7):
                statut_c, raison = (
                    "REFUSEE_C7_DANS_NUL",
                    "composante dans son nul C7 (blanc=%s, iaaft=%s)"
                    % (hors.get("blanc"), hors.get("iaaft")))
            else:
                statut_c, raison = (
                    "ALERTE_GARDEE",
                    "d dans l'intervalle, pente d(m) ne suit pas m, "
                    "hors nul C7 blanc et IAAFT")
            composantes.append({
                "estimateur": est, "m": m, "d": v,
                "dans_intervalle": True, "statut": statut_c,
                "raison": raison, "c7_hors_nul": hors or None,
                "pente_d_vs_m": pente["pente_d_vs_m"]})
    brute = bool(composantes)
    gardee = any(c["statut"] == "ALERTE_GARDEE" for c in composantes)
    if gardee:
        statut = "ALERTE_SEUIL4_GARDEE"
    elif not brute:
        statut = "AUCUNE_ALERTE"
    elif any(c["statut"] == "REFUSEE_ARTEFACT_M" for c in composantes):
        statut = "REFUSEE_ARTEFACT_M"
    elif any(c["statut"] == "REFUSEE_NON_TESTABLE_M"
             for c in composantes):
        statut = "REFUSEE_NON_TESTABLE_M"
    elif any(c["statut"] == "REFUSEE_SANS_C7" for c in composantes):
        statut = "REFUSEE_SANS_C7"
    else:
        statut = "REFUSEE_C7_DANS_NUL"
    return {
        "version": VERSION,
        "intervalle_seuil4": [lo, hi],
        "m_declares": m_list, "retard": int(retard),
        "garde_m": declaration,
        "c7_exige": True, "c7_nuls_requis": list(GARDE_M_NULS_C7),
        "c7_nuls_calcules": (list(nulls) if c7_source and
                             str(c7_source).startswith("calcule")
                             else None),
        "c7_source": c7_source, "c7_rangs": c7_rangs,
        "alerte_brute": brute, "alerte_gardee": bool(gardee),
        "statut": statut, "composantes_candidates": composantes,
        "aucun_verdict_regime": True, "reference4_demontree": False,
        "note": ("alerte gardée = candidate qui survit à la garde m "
                 "et à C7 ; ni verdict de régime, ni preuve du seuil 4"),
    }

def qualification_garde_m(header, mat, column=None,
                            m_declared=GARDE_M_DEFAUT, retard=1,
                            **qual_kwargs):
    """Qualification unique + déclaration m, avant C1-C7.

    Le verdict qualifie/non de qualification est inchangé : la
    garde m avertit (check non bloquant) et bloque seulement
    l'alerte seuil 4, pas le droit de mesurer.
    """
    m_list = _garde_m_parse(m_declared)
    out = qualification(header, mat, column=column, **qual_kwargs)
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim == 1:
        mat = mat[:, None]
    if column is not None:
        idx = header.index(column)
    else:
        idx = 1 if len(header) > 1 and header[0] in (
            "step", "index", "t") else 0
    declaration = None
    if out.get("qualifie"):
        try:
            declaration = garde_m_declaration(
                x=mat[:, idx], m_declared=m_list, retard=retard)
        except Exception as exc:
            declaration = {"statut": "NON_TESTABLE_M",
                           "erreur": "%s: %s" % (type(exc).__name__, exc)}
    ok = bool(declaration and declaration.get("statut")
              == "D_NE_SUIT_PAS_M")
    out["checks"] = list(out["checks"]) + [{
        "contrat": "garde_m_declaration", "ok": ok, "bloquant": False,
        "detail": declaration if declaration is not None else {
            "m_declares": m_list,
            "raison": "non qualifié : déclaration m non calculée"}}]
    if not ok and "garde_m_declaration" not in out["avertissements"]:
        out["avertissements"] = list(out["avertissements"]) + [
            "garde_m_declaration"]
    out["m_declares"] = m_list
    out["garde_m"] = declaration
    out["alerte_seuil4_sans_c7"] = "REFUSEE_SANS_C7"
    return out

def garde_m_autotest():
    """Autotest logiciel garde m, aucun verdict scientifique."""
    rng = np.random.default_rng(1000)
    blanc = rng.normal(size=512)
    x = 0.37
    logi = []
    for _ in range(512 + 500):
        x = 4.0 * x * (1.0 - x)
        logi.append(x)
    logi = np.asarray(logi[500:])
    decl_blanc = garde_m_declaration(blanc)
    decl_logi = garde_m_declaration(logi)
    # Plateau fabriqué d≈4 : pente faible, candidate à m=4.
    plateau = {"TwoNN": {str(m): v for m, v in zip(
        GARDE_M_DEFAUT, (1.9, 3.0, 3.9, 4.0, 4.05, 4.1, 4.1))},
        "LevinaBickel": {str(m): 1.0 for m in GARDE_M_DEFAUT}}
    c7_hors = {"TwoNN": {"blanc": {"qualification": "hors_nul"},
                         "iaaft": {"qualification": "hors_nul"}}}
    c7_dans = {"TwoNN": {str(m): {
        "blanc": {"qualification": "dans_le_nul"},
        "iaaft": {"qualification": "hors_nul"}}
        for m in GARDE_M_DEFAUT}}
    suit = {"TwoNN": {str(m): float(m) for m in GARDE_M_DEFAUT},
            "LevinaBickel": {str(m): 1.0 for m in GARDE_M_DEFAUT}}
    mat = np.column_stack([np.arange(512, dtype=float), blanc])
    qualif = qualification_garde_m(
        ["t", "x"], mat, column="x", order="ordered_time")
    tests = {
        "blanc_suit_m": decl_blanc["statut"] == "ARTEFACT_M_SUSPECT"
        and set(decl_blanc["estimateurs_suivant_m"])
        == set(GARDE_M_ESTIMATEURS),
        "logistique_ne_suit_pas_m":
            decl_logi["statut"] == "D_NE_SUIT_PAS_M",
        "plateau_avec_c7_alerte": alerte_seuil4_gardee(
            d_par_m=plateau, c7_rangs=c7_hors)["alerte_gardee"] is True,
        "plateau_sans_c7_refusee": alerte_seuil4_gardee(
            d_par_m=plateau)["statut"] == "REFUSEE_SANS_C7",
        "plateau_c7_dans_nul_refusee": alerte_seuil4_gardee(
            d_par_m=plateau, c7_rangs=c7_dans)["statut"]
            == "REFUSEE_C7_DANS_NUL",
        "suit_m_meme_avec_c7_refusee": alerte_seuil4_gardee(
            d_par_m=suit, c7_rangs=c7_hors)["statut"]
            == "REFUSEE_ARTEFACT_M",
        "m_unique_non_testable": alerte_seuil4_gardee(
            d_par_m={"TwoNN": {"4": 4.0}, "LevinaBickel": {"4": 4.0}},
            m_declared=4, c7_rangs=c7_hors)["statut"]
            == "REFUSEE_NON_TESTABLE_M",
        "qualification_declare_m": qualif["m_declares"]
        == list(GARDE_M_DEFAUT)
        and qualif["garde_m"]["statut"] == "ARTEFACT_M_SUSPECT"
        and "garde_m_declaration" in qualif["avertissements"]
        and qualif["qualifie"] is True,
        "pas_de_verdict": decl_blanc["aucun_verdict_regime"] is True
        and decl_blanc["reference4_demontree"] is False,
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests, "scope": "garde_m_logiciel_seulement"}

C7_NULLS = ("blanc", "permutation", "fbm_h05")

C8_NULLS = ("iaaft",)

def ancres_c1_c8(x, n_null=0, seed=0, nulls=None, block_len=None):
    """Lecture C1-C8, sans verdict de régime. Qualification par la route.

    nulls=None : sélection historique C7+C8, ordre RNG inchangé.
    nulls fourni : sélection explicite (cascade), iaaft reste C8,
    les autres C7 ; ordre déclaré = ordre de génération des ancres.
    """
    selection = (C7_NULLS + C8_NULLS if nulls is None
                 else parse_nulls_cascade(list(nulls)))
    c7_nulls = tuple(k for k in selection if k != "iaaft")
    c8_nulls = tuple(k for k in selection if k == "iaaft")
    base = ancres_classes_base(
        x, n_null=n_null if selection else 0, seed=seed,
        nulls=selection, block_len=block_len)
    classes = dict(base["classes"])
    rang = classes["C7"].get("rang_contre_nul_par_classe", {})
    classes["C7"] = {
        "role": "nulls-simples", "n_null_par_nul": int(n_null),
        "nulls": list(c7_nulls) if int(n_null) > 0 else [],
        "reference_pour": ["C1","C2","C3","C4"],
        "note": "références C1-C4 sans le spectre de la série, aucun verdict"}
    classes["C8"] = {
        "role": "null-spectral-iaaft", "n_null_par_nul": int(n_null),
        "nulls": list(c8_nulls) if int(n_null) > 0 else [],
        "reference_pour": ["C5","C6"],
        "separation_c7_c8": "non démontrée au critère gelé 2026-12-27",
        "note": "spectre et distribution gardés, dynamique non linéaire "
                "cassée, référence C5/C6 seulement, aucun verdict"}
    if int(n_null) > 0:
        classes["C7"]["rang_contre_nul_par_classe"] = {
            k: rang[k] for k in c7_nulls if k in rang}
        classes["C8"]["rang_contre_nul_par_classe"] = {
            k: rang[k] for k in c8_nulls if k in rang}
        classes["C7"]["cout_batteries_partage"] = (
            1 + len(selection) * int(n_null))
    tension = dict(base["vecteur_tension_c1_c8_base"])
    tension["C8"] = None
    return {"version": VERSION, "n": base["n"],
            "theorie_sha256": THEORIE_C1_C8_SHA256, "classes": classes,
            "vecteur_tension_c1_c8": tension,
            "aucune_moyenne_globale": True, "verdict_regime": None,
            "note": ("réseau non linéaire, C7 référence C1-C4, C8 IAAFT "
                     "référence C5/C6, séparation C7/C8 non démontrée, "
                     "référence 4 et T_log non démontrés")}

def route_ancres(argv=None):
    """Route canonique --ancres, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Ancres C1-C6, C7 nulls simples, C8 IAAFT seul")
    ap.add_argument("--input", required=True)
    ap.add_argument("--column")
    ap.add_argument("--n-null", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--order", default="undeclared",
                    choices=["undeclared", "ordered_time", "unordered"])
    ap.add_argument("--exchangeability", default="undeclared",
                    choices=["undeclared", "iid"])
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    if q.column:
        idx = list(header).index(q.column)
    else:
        idx = 1 if len(header) > 1 and header[0] in ("step", "index", "t") else 0
    qualif = qualification(
        header, mat, column=header[idx], order=q.order,
        n_null=q.n_null, seed=q.seed,
        exchangeability=q.exchangeability,
        null_kinds=list(C7_NULLS) + list(C8_NULLS)
        if q.n_null else [])
    out = {"qualification": qualif, "source": q.input, "column": header[idx]}
    if qualif.get("qualifie"):
        out.update(ancres_c1_c8(mat[:, idx], n_null=q.n_null, seed=q.seed))
    else:
        out["verdict_regime"] = None
        out["note"] = "non qualifié : classes non calculées"
    emettre(out, q.output)
    return 0 if qualif.get("qualifie") else 2

def ancres_c1_c8_autotest():
    """Autotest logiciel ancres c1 c8, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    t = np.arange(300)
    sine = np.sin(2.0 * np.pi * t / 25.0) + 0.05 * rng.normal(size=300)
    a = ancres_c1_c8(sine, n_null=2, seed=7)
    tests = {
        "huit_classes": list(a["classes"]) == [f"C{i}" for i in range(1, 9)],
        "theorie_verbatim_sha": hashlib.sha256(
            THEORIE_C1_C8.encode("utf-8")).hexdigest() == THEORIE_C1_C8_SHA256,
        "c7_sans_iaaft": set(a["classes"]["C7"]["rang_contre_nul_par_classe"])
            == set(C7_NULLS),
        "c8_iaaft_seul": set(a["classes"]["C8"]["rang_contre_nul_par_classe"])
            == {"iaaft"},
        "pas_de_verdict": a["verdict_regime"] is None,
        "c8_restreinte_c5_c6": a["classes"]["C8"]["reference_pour"] == ["C5", "C6"],
        "c7_reference_c1_c4": a["classes"]["C7"]["reference_pour"] == ["C1", "C2", "C3", "C4"],
    }
    return {"all_passed": all(tests.values()), "passed": sum(tests.values()),
            "total": len(tests), "checks": tests,
            "scope": "c1c8_logiciel_seulement"}
