# Direction du rang effectif opt-in — candidate V4.8.0
# (d_erank / d_pr) testée 2026-12-29 protocole gelé
# aa18d806… : signe confinement/divergence tenu 72/72 par
# famille sur systèmes réservés forts. Réécriture propre,
# formules spectrales publiques, aucun code externe copié.
# Lecture descriptive seulement : deux familles, un vote
# chacune, jamais moyennées, jamais verdict régime.
# Delta = moyenne dernier tiers de fenêtres - premier tiers.
# Étiquette par famille : expansion si delta >= 0.15,
# compression si delta <= -0.15, neutre sinon (bande V4.8.0).
# Lien théorie : C1 confinement contre C5 dynamique-
# complexité, en mouvement ; aucun lien démontré avec la
# référence 4 ni T_log loi.

DIRECTION_RANG_BANDE_NEUTRE = 0.15


def _direction_erank_pr(X):
    """Rang effectif (entropie spectrale) et ratio de
    participation d'un nuage, colonnes standardisées."""
    X = np.asarray(X, dtype=float)
    ecarts = np.std(X, axis=0)
    if np.any(ecarts <= 1e-12):
        return None, None
    Xs = (X - np.mean(X, axis=0)) / ecarts
    svals = np.linalg.svd(Xs, compute_uv=False)
    lam = svals * svals
    total = float(np.sum(lam))
    if total <= 1e-15:
        return None, None
    p_i = lam / total
    p_pos = p_i[p_i > 1e-15]
    erank = float(math.exp(-np.sum(p_pos * np.log(p_pos))))
    pr = float(total * total / np.sum(lam * lam))
    return erank, pr


def _direction_etiquette(delta):
    if delta is None:
        return "ABSTENTION"
    if delta >= DIRECTION_RANG_BANDE_NEUTRE:
        return "EXPANSION"
    if delta <= -DIRECTION_RANG_BANDE_NEUTRE:
        return "COMPRESSION"
    return "NEUTRE"


def direction_rang(header, mat, columns=None, windows=6,
                   explicite=False, input_sha256=None):
    """Direction descriptive d_erank/d_pr, opt-in explicite.

    Refus nommé sans opt-in, moins de 3 colonnes, moins de
    30 lignes par fenêtre, colonne constante ou non finie.
    Familles rapportées séparément, jamais moyennées.
    """
    base = {"mode": "direction_rang_opt_in",
            "verdict_regime": None,
            "prediction": "NON_DEMONTREE",
            "lecture": "descriptive seulement, jamais verdict",
            "input_sha256": input_sha256,
            "provenance_candidate": (
                "candidate V4.8.0 d_erank/d_pr, testée "
                "2026-12-29 protocole gelé aa18d806…, signe "
                "tenu sur systèmes réservés forts ; "
                "généralisation faible/non testée nommée")}
    if not explicite:
        base.update({"statut": "REFUSE_SANS_OPTIN",
                     "raison": "--enable-direction-rang requis, "
                               "jamais automatique"})
        return base
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if columns:
        noms = [c.strip() for c in str(columns).split(",")
                if c.strip()]
        inconnues = [c for c in noms if c not in header]
        if inconnues:
            base.update({"statut": "REFUSE_COLONNES",
                         "raison": "colonnes inconnues : %r"
                                   % (inconnues,)})
            return base
    else:
        noms = [h for h in header if h not in _NOMS_INDEX]
    if len(noms) < 3:
        base.update({"statut": "REFUSE_COLONNES",
                     "raison": "au moins 3 colonnes flux requises, "
                               "%d déclarées" % len(noms)})
        return base
    if len(set(noms)) != len(noms):
        base.update({"statut": "REFUSE_COLONNES",
                     "raison": "colonnes dupliquées refusées"})
        return base
    idx = [header.index(c) for c in noms]
    X = mat[:, idx]
    windows = int(windows)
    if windows < 3 or windows > 12:
        base.update({"statut": "REFUSE_FENETRES",
                     "raison": "fenêtres entre 3 et 12 requises"})
        return base
    if len(X) < 30 * windows:
        base.update({"statut": "REFUSE_SUPPORT",
                     "raison": "au moins 30 lignes par fenêtre "
                               "requises : n=%d, fenêtres=%d"
                               % (len(X), windows)})
        return base
    if not np.all(np.isfinite(X)):
        base.update({"statut": "REFUSE_NON_FINIS",
                     "raison": "valeurs non finies refusées, "
                               "jamais compactées"})
        return base
    if np.any(np.std(X, axis=0) <= 1e-12):
        base.update({"statut": "REFUSE_CONSTANTE",
                     "raison": "colonne constante refusée"})
        return base
    fenetres = np.array_split(X, windows)
    eranks, prs = [], []
    for fen in fenetres:
        er, pr = _direction_erank_pr(fen)
        if er is None:
            base.update({"statut": "REFUSE_DEGENERE",
                         "raison": "fenêtre dégénérée refusée"})
            return base
        eranks.append(er)
        prs.append(pr)
    k = max(1, windows // 3)
    delta_er = float(np.mean(eranks[-k:]) - np.mean(eranks[:k]))
    delta_pr = float(np.mean(prs[-k:]) - np.mean(prs[:k]))
    fam_er = {"delta": delta_er,
              "etiquette": _direction_etiquette(delta_er),
              "trajectoire": [float(v) for v in eranks]}
    fam_pr = {"delta": delta_pr,
              "etiquette": _direction_etiquette(delta_pr),
              "trajectoire": [float(v) for v in prs]}
    base.update({
        "statut": "DIRECTION_RANG_DESCRIPTIVE",
        "colonnes": noms, "n_lignes": int(len(X)),
        "n_fenetres": windows,
        "familles": {"d_erank": fam_er, "d_pr": fam_pr},
        "accord_familles": bool(
            fam_er["etiquette"] == fam_pr["etiquette"]),
        "jamais_moyennees": True,
        "bande_neutre": DIRECTION_RANG_BANDE_NEUTRE,
        "lien_theorie": (
            "C1 confinement contre C5 dynamique-complexité "
            "en mouvement ; aucun lien démontré référence 4 "
            "ni T_log loi"),
        "limites": (
            "signe tenu 2026-12-29 sur systèmes réservés "
            "forts seulement ; systèmes faibles, réel et "
            "transfert non démontrés")})
    return base


def route_direction_rang(argv=None):
    """Route opt-in --direction-rang, lecture descriptive."""
    ap = argparse.ArgumentParser(
        description="Direction du rang effectif d_erank/d_pr : "
                    "deux familles séparées, jamais moyennées, "
                    "descriptif seulement",
        allow_abbrev=False)
    ap.add_argument("--input", required=True)
    ap.add_argument("--columns")
    ap.add_argument("--windows", type=int, default=6)
    ap.add_argument("--output")
    ap.add_argument("--enable-direction-rang",
                    action="store_true")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    input_sha = hashlib.sha256(
        pathlib.Path(q.input).read_bytes()).hexdigest()
    out = direction_rang(
        header, mat, columns=q.columns, windows=q.windows,
        explicite=bool(q.enable_direction_rang),
        input_sha256=input_sha)
    out["source"] = q.input
    out["provenance"] = (
        "fichier fourni par l'appelant ; colonnes flux "
        "déclarées ou toutes hors index ; aucune donnée "
        "embarquée")
    emettre(out, q.output)
    return 2 if str(out.get("statut", "")).startswith(
        "REFUSE") else 0


def direction_rang_autotest():
    """Autotest logiciel direction, aucun verdict scientifique."""
    rng = np.random.default_rng(20261229)
    n, p = 600, 6
    facteur = rng.normal(0, 1, n)[:, None]
    charge_monte = np.linspace(.15, 2.2, n)[:, None]
    X_comp = charge_monte * facteur + rng.normal(0, 1, (n, p))
    charge_desc = np.linspace(2.2, .15, n)[:, None]
    X_exp = charge_desc * facteur + rng.normal(0, 1, (n, p))
    header = ["f%d" % j for j in range(p)]
    comp = direction_rang(header, X_comp, explicite=True)
    exp = direction_rang(header, X_exp, explicite=True)
    sans = direction_rang(header, X_comp, explicite=False)
    court = direction_rang(header, X_comp[:60], explicite=True)
    tests = {
        "compression_signe_negatif_deux_familles": (
            comp["familles"]["d_erank"]["delta"] < 0
            and comp["familles"]["d_pr"]["delta"] < 0
            and comp["familles"]["d_erank"]["etiquette"]
            == "COMPRESSION"),
        "expansion_signe_positif_deux_familles": (
            exp["familles"]["d_erank"]["delta"] > 0
            and exp["familles"]["d_pr"]["delta"] > 0
            and exp["familles"]["d_pr"]["etiquette"]
            == "EXPANSION"),
        "sans_optin_refuse": sans["statut"]
        == "REFUSE_SANS_OPTIN",
        "support_court_refuse": court["statut"]
        == "REFUSE_SUPPORT",
        "jamais_moyennees_verrous": (
            comp["jamais_moyennees"] is True
            and comp["verdict_regime"] is None
            and comp["prediction"] == "NON_DEMONTREE"),
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests,
            "scope": "direction_rang_logiciel_seulement"}
