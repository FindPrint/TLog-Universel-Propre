# Qualification unique avant mesure — un verdict qualifié/non, raisons, intégrité source.

def _qualification_entier(value, name, low, high):
    """Entier de qualification borné ou refus."""
    if (isinstance(value, (bool, np.bool_))
            or not isinstance(value, (int, np.integer))
            or not low <= int(value) <= high):
        raise ValueError(f"{name}: integer between {low} and {high} required")
    return int(value)

def _qualification_fini(value, name, low, high):
    """Flottant fini de qualification ou refus."""
    if isinstance(value, (bool, np.bool_)):
        raise ValueError(f"{name}: numeric parameter required")
    try:
        v = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValueError(f"{name}: numeric parameter required") from None
    if not math.isfinite(v) or not low <= v <= high:
        raise ValueError(
            f"{name}: finite value between {low} and {high} required")
    return v

def qualification(header, mat, column=None, order="undeclared",
                     dt=None, clock_provenance=None, cutoff=None,
                     theiler_samples=None, n_null=0, seed=0,
                     alpha=0.05, exchangeability="undeclared",
                     null_kinds=None):
    """Un seul verdict qualifie/non + raisons, avant C1-C5.

    Contrôles, dans l'ordre : support, intégrité source (avertissement),
    contrat de nul, temps et unités, sélection prospective sans fuite,
    fenêtre Theiler, support D2 (avertissement). Les avertissements
    qualifient la source ou un champ, pas le droit de mesurer.
    """
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim == 1:
        mat = mat[:, None]
    if mat.ndim != 2 or mat.shape[1] != len(header):
        raise ValueError("qualification : matrice 2D alignée sur l'en-tête")
    if len(set(header)) != len(header):
        raise ValueError("qualification : en-têtes dupliqués refusés")
    if column is not None:
        idx = header.index(column)
    else:
        idx = 1 if len(header) > 1 and header[0] in ("step", "index", "t") else 0
    x = mat[:, idx]
    checks, raisons = [], []

    def add(nom, ok, detail, bloquant=True):
        checks.append({"contrat": nom, "ok": ok,
                       "bloquant": bloquant, "detail": detail})
        if bloquant and not ok:
            raisons.append("%s: %s" % (nom, detail))

    # 1. Support : assez de points, tous finis.
    n = int(len(x))
    n_finite = int(np.count_nonzero(np.isfinite(x)))
    n_finite_all = int(np.count_nonzero(np.isfinite(mat)))
    _res = contrat_resolution(x) if n_finite == n and n else {}
    add("support", n >= 30 and n_finite == n
        and n_finite_all == mat.size
        and not _res.get("unresolved"),
        {"n": n, "n_finis": n_finite, "colonne": header[idx],
         "n_finis_toutes_colonnes": n_finite_all,
         "n_cellules": int(mat.size),
         "colonnes_non_finies": [header[j] for j in range(len(header))
                                  if not np.isfinite(mat[:, j]).all()],
         "constant": bool(n and np.ptp(x[np.isfinite(x)]) == 0)
         if n_finite else None,
         "resolution": _res,
         "resolution_statut": ("unresolved_resolution"
                               if _res.get("unresolved")
                               else "resolved_or_constant")})

    # 2. Intégrité de la source, avertissement nommé.
    try:
        seal = integrite_source()
        add("integrite_source", bool(seal.get("verified")), seal,
            bloquant=False)
    except Exception as exc:
        add("integrite_source", False,
            "%s: %s" % (type(exc).__name__, exc), bloquant=False)

    # 3. Contrat de nul : permutation seulement si échangeabilité déclarée.
    try:
        nn = _qualification_entier(n_null, "n_null", 0, 199)
        sd = _qualification_entier(seed, "seed", 0, 2**63 - 1)
        al = _qualification_fini(alpha, "alpha", np.nextafter(0.0, 1.0),
                         np.nextafter(1.0, 0.0))
        if exchangeability not in ("undeclared", "iid"):
            raise ValueError("exchangeability must be undeclared or iid")
        kinds = ([str(k).lower() for k in null_kinds]
                 if null_kinds is not None else ["permutation"])
        # Permutation brute seulement : blocs/résidus structurés
        # préservent une structure déclarée, pas d'IID exigé.
        if nn and any(k in NULLS_PERMUTATION_BRUTE for k in kinds)\
                and exchangeability != "iid":
            raise ValueError(
                "Permutation needs explicit IID exchangeability; "
                "refuse rather than assume it.")
        add("contrat_nul", True, {
            "family": "private_qualification" if nn else "none",
            "n_requested": nn, "seed": sd, "alpha": al,
            "exchangeability": exchangeability, "null_kinds": kinds,
            "exchangeability_empirically_verified": False,
            "scope": "Model-relative evidence under stated assumption, "
                     "not a physical regime test",
            "p_resolution": 1.0 / (nn + 1) if nn else None})
    except Exception as exc:
        add("contrat_nul", False, "%s: %s" % (type(exc).__name__, exc))

    # 4. Temps et unités : dt exige ordre temporel et provenance.
    try:
        if order not in ("undeclared", "ordered_time", "unordered"):
            raise ValueError("order: undeclared, ordered_time or unordered")
        dtv = None
        if dt is not None:
            dtv = _qualification_fini(dt, "dt", np.nextafter(0.0, 1.0),
                              np.finfo(float).max)
            if (order != "ordered_time"
                    or not isinstance(clock_provenance, str)
                    or not clock_provenance.strip()):
                raise ValueError(
                    "dt requires ordered_time and explicit clock provenance")
        add("temps_unites", True, {
            "order": order, "dt": dtv,
            "clock_provenance": clock_provenance,
            "clock_verified": False,
            "physical_qualification": "NOT_ESTABLISHED"})
    except Exception as exc:
        add("temps_unites", False, "%s: %s" % (type(exc).__name__, exc))

    # 5. Sélection prospective : coupure explicite, pas de fuite du futur.
    try:
        if cutoff is not None:
            if order != "ordered_time":
                raise ValueError("cutoff requires ordered_time")
            end = _qualification_entier(cutoff, "cutoff", 1, n)
            scope = "EXPLICIT_CUTOFF"
        else:
            end, scope = n, "RETROSPECTIVE_FULL_INPUT"
        if end > 1000000:
            raise ValueError("selected support exceeds 1000000 slots")
        add("selection_prospective", True, {
            "scope": scope, "start_index": 0, "end_index_exclusive": end,
            "n_selected_slots": end,
            "suffix_numeric_conversion":
                "NOT_PERFORMED" if cutoff is not None else "NOT_APPLICABLE",
            "interpretation":
                "PREPROCESSING_RESTRICTED_TO_SELECTED_PREFIX"
                if cutoff is not None
                else "RETROSPECTIVE_NO_FUTURE_EXCLUSION",
            "causal_qualification": "NOT_ESTABLISHED",
            "physical_qualification": "NOT_ESTABLISHED"})
    except Exception as exc:
        add("selection_prospective", False,
            "%s: %s" % (type(exc).__name__, exc))

    # 6. Fenêtre Theiler en échantillons, seulement en temps ordonné.
    try:
        if theiler_samples is None:
            detail = {"mode": "HISTORICAL_DEFAULT_UNCHANGED", "samples": None}
        else:
            if order != "ordered_time":
                raise ValueError("explicit Theiler requires ordered_time")
            count = _qualification_entier(theiler_samples, "theiler_samples", 0, 10**18)
            detail = {"mode": "EXPLICIT_SAMPLE_STEPS", "samples": count,
                      "exclusion": "abs_start_index_difference <= samples",
                      "clock_verified": False}
        add("fenetre_theiler", True, detail)
    except Exception as exc:
        add("fenetre_theiler", False, "%s: %s" % (type(exc).__name__, exc))

    # 7. Support D2, avertissement : paires éligibles hors fenêtre.
    try:
        cloud = mat[np.isfinite(mat).all(axis=1)]
        w = 2 if theiler_samples is None else int(theiler_samples)
        m = len(cloud)
        excl = 2 * sum(m - d for d in range(1, min(w, m - 1) + 1))
        pairs = int(m * (m - 1) - excl) if m > 1 else 0
        ok = m >= 24 and pairs > 0
        add("support_D2", ok,
            {"status": "AVAILABLE_DESCRIPTIVE" if ok
             else "NON_ESTIMABLE_SUPPORT",
             "value": None, "pairs_eligible_directed": pairs},
            bloquant=False)
    except Exception as exc:
        add("support_D2", False, "%s: %s" % (type(exc).__name__, exc),
            bloquant=False)

    return {
        "version": VERSION,
        "lieu_logique": "avant C1-C5, apres la donnee",
        "qualifie": not raisons,
        "raisons": raisons,
        "avertissements": [c["contrat"] for c in checks
                           if not c["bloquant"] and not c["ok"]],
        "checks": checks,
        "anciens_contrats_dormants": [
            "--s55-axis", "--s55-spectrum", "--qualified-battery",
            "--qualified-growth", "--s57-multiflux", "--prospective"],
        "aucun_verdict_regime": True,
    }

def route_qualification(argv=None):
    """Route canonique --qualification, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Qualification unique avant C1-C5, un seul verdict")
    ap.add_argument("--input", required=True)
    ap.add_argument("--column")
    ap.add_argument("--order", default="undeclared",
                    choices=["undeclared", "ordered_time", "unordered"])
    ap.add_argument("--dt", type=float)
    ap.add_argument("--clock-provenance")
    ap.add_argument("--cutoff", type=int)
    ap.add_argument("--theiler-samples", type=int)
    ap.add_argument("--n-null", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--exchangeability", default="undeclared",
                    choices=["undeclared", "iid"])
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    out = qualification(
        header, mat, column=q.column, order=q.order, dt=q.dt,
        clock_provenance=q.clock_provenance, cutoff=q.cutoff,
        theiler_samples=q.theiler_samples, n_null=q.n_null,
        seed=q.seed, alpha=q.alpha, exchangeability=q.exchangeability)
    out["source"] = q.input
    emettre(out, q.output)
    return 0 if out["qualifie"] else 2

def qualification_autotest():
    """Autotest logiciel qualification, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    x = np.cumsum(rng.normal(size=200))
    header = ["t", "x"]
    mat = np.column_stack([np.arange(200, dtype=float), x])
    ok = qualification(header, mat, column="x",
                          order="ordered_time", dt=1.0,
                          clock_provenance="autotest")
    bad = qualification(header, mat[:10], column="x")
    bad_time = qualification(header, mat, column="x", dt=1.0)
    tests = {
        "serie_qualifiee": bool(ok["qualifie"]),
        "serie_courte_refusee": not bad["qualifie"] and bool(bad["raisons"]),
        "refus_temps": not bad_time["qualifie"],
        "contrats_presents": len(ok["checks"]) == 7,
        "aucun_verdict_regime": ok["aucun_verdict_regime"] is True,
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests, "scope": "qualification_logiciel_seulement"}

def integrite_source():
    """Intégrité propre : sceau section 38, pas l'ancien sceau parent."""
    here = pathlib.Path(__file__).read_bytes()
    import re
    m = re.search(rb"(?m)^SCEAU_SHA256 = '([0-9a-f]{64})'$", here)
    if not m:
        return {"verified": False, "reason": "SCEAU_ABSENT"}
    a, b = m.span(1)
    got = hashlib.sha256(here[:a] + b"0" * 64 + here[b:]).hexdigest()
    return {"verified": got == m.group(1).decode() == SCEAU_SHA256,
            "expected": SCEAU_SHA256, "canonical_sha256": got,
            "canonicalization": "only SCEAU_SHA256 digits zeroed",
            "authenticity": "EXTERNAL_RAW_SHA256_REQUIRED"}
