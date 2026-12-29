# Aiguillage bruit — bruité scan / lisse pics familles / abstention.

AIGUILLAGE_SEUIL_BRUIT = 0.04206727548990689

def _pic_deriv(x, v, w=5):
    """Pic de dérivée locale (aiguillage lisse)."""
    n = len(x)
    lo, hi = int(0.15 * n), int(0.85 * n)
    vs = np.convolve(np.asarray(v, float), np.ones(w) / w, mode="same")
    d = np.abs(np.gradient(vs, x))
    return lo + int(np.argmax(d[lo:hi]))

def _wmedian(vals, w):
    """Médiane pondérée (aiguillage)."""
    o = np.argsort(vals)
    v = np.array(vals)[o]
    w = np.array(w, float)[o]
    return float(v[np.searchsorted(np.cumsum(w), 0.5 * np.sum(w))])

def aiguillage_moteur(header, mat, control=None):
    """Aiguillage bruit : scan, pics familles, abstention."""
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim == 1:
        mat = mat[:, None]
    if control is not None:
        ci = header.index(control)
        ctrl = mat[:, ci]
        flux_idx = [i for i in range(len(header)) if i != ci]
    else:
        ctrl = np.arange(len(mat), dtype=float)
        flux_idx = list(range(len(header)))
    order = np.argsort(ctrl, kind="stable")
    ctrl = ctrl[order]
    F = {header[i]: mat[order, i] for i in flux_idx}
    try:
        qualif = qualification(header, mat, column=header[flux_idx[0]])
    except Exception as exc:
        return {"version": VERSION,
                "qualification": {"qualifie": False,
                                  "raisons": ["%s: %s" % (type(exc).__name__, exc)]},
                "statut": "NON_QUALIFIE", "estimation": None,
                "abstention": True, "raison": "qualification",
                "verdict_regime": None, "prediction": "NON_DEMONTREE"}
    base = {"version": VERSION,
            "qualification": qualif,
            "seuil_bruit": AIGUILLAGE_SEUIL_BRUIT,
            "verdict_regime": None, "prediction": "NON_DEMONTREE"}
    if not qualif.get("qualifie"):
        return dict(base, statut="NON_QUALIFIE", estimation=None,
                    abstention=True, raison="qualification")
    # Ratio bruit médian sur colonnes.
    ratios = []
    for v in F.values():
        sd = np.median(np.abs(np.diff(v))) / 0.6745 / np.sqrt(2)
        ratios.append(sd / (v.std() + 1e-12))
    nr = float(np.median(ratios)) if ratios else float("nan")
    if not math.isfinite(nr):
        return dict(base, statut="NON_QUALIFIE", route="refus",
                    estimation=None, abstention=True,
                    raison="noise_ratio_non_fini")
    base["noise_ratio"] = nr
    # Familles |corr| > 0,90 avec représentant, un vote par famille.
    fams = []
    for k, v in F.items():
        placed = False
        for rep, members in fams:
            u = F[rep]
            c = (abs(np.corrcoef(u, v)[0, 1])
                 if u.std() > 0 and v.std() > 0 else 0.0)
            if np.isfinite(c) and c > 0.90:
                members.append(k)
                placed = True
                break
        if not placed:
            fams.append((k, [k]))
    rng_x = float(ctrl[-1] - ctrl[0]) or 1.0
    peaks = {k: float(ctrl[_pic_deriv(ctrl, v)]) for k, v in F.items()}
    fp, fstab = [], []
    for rep, members in fams:
        fp.append(float(np.median([peaks[m] for m in members])))
        st = []
        for m in members:
            pos = [(ctrl[_pic_deriv(ctrl, F[m], w)] - ctrl[0]) / rng_x
                   for w in (3, 5, 9, 15)]
            q = np.percentile(pos, [25, 75])
            st.append(np.exp(-(q[1] - q[0]) / 0.05))
        fstab.append(float(np.median(st)))
    fp = np.array(fp)
    scores = []
    for i in range(len(fp)):
        ds = [abs(fp[i] - fp[j]) / rng_x for j in range(len(fp)) if j != i]
        coh = (float(np.mean(np.exp(-(np.array(ds) / 0.10) ** 2)))
               if ds else 1.0)
        scores.append(float(np.sqrt(max(coh, 1e-12)
                                    * max(fstab[i], 1e-12))))
    est_pics = _wmedian(list(fp), scores)
    # Abstention pics.
    srt = np.sort((fp - ctrl[0]) / rng_x)
    groups = [[srt[0]]]
    for v in srt[1:]:
        if v - groups[-1][-1] > 0.10:
            groups.append([v])
        else:
            groups[-1].append(v)
    big = [g for g in groups if len(g) >= 2]
    abst, raison = False, None
    if len(big) >= 2 and np.median(big[-1]) - np.median(big[0]) > 0.15:
        abst, raison = True, "deux_groupes_coherents_opposes"
    iqr = (float(np.percentile(srt, 75) - np.percentile(srt, 25))
           if len(srt) > 1 else 0.0)
    if iqr > 0.20:
        abst, raison = True, raison or "non_convergence_iqr"
    base.update({
        "familles": [{"representant": r, "membres": m} for r, m in fams],
        "pics_par_colonne": peaks,
        "pics_famille": [float(v) for v in fp],
        "scores_famille": scores,
        "estimation_pics_familles": est_pics,
        "abstention_pics": abst, "raison_abstention_pics": raison})
    thr = AIGUILLAGE_SEUIL_BRUIT
    if thr / 1.5 <= nr <= thr * 1.5:
        return dict(base, statut="ABSTENTION", route="ambigu",
                    estimation=None, abstention=True,
                    raison="aiguillage_ambigu")
    if nr > thr:
        Y = np.column_stack([F[header[i]] for i in flux_idx])
        grille = grille_raffinee(ctrl, Y)
        meilleur = grille.get("grille_uniforme", {}).get("meilleur")
        est = (meilleur.get("threshold_control")
               if isinstance(meilleur, dict) else None)
        return dict(base, statut="LECTURE", route="bruite_scan",
                    estimation=est, abstention=est is None,
                    raison=None if est is not None
                    else "BORD_NON_EVALUABLE", scan=grille)
    return dict(base, statut="ABSTENTION" if abst else "LECTURE",
                route="lisse_pics",
                estimation=None if abst else est_pics,
                abstention=abst, raison=raison)

def route_aiguillage(argv=None):
    """Route canonique --aiguillage, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Aiguillage bruit : scan si bruité, pics "
                    "familles si lisse, abstention si ambigu/opposé")
    ap.add_argument("--input", required=True)
    ap.add_argument("--control")
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    try:
        out = aiguillage(header, mat, control=q.control)
    except ValueError as exc:
        ap.error(str(exc))
    out["source"] = q.input
    out["provenance"] = ("fichier fourni par l'appelant ; nature des "
                         "lignes et de l'axe à déclarer par l'appelant")
    emettre(out, q.output)
    return 0 if out["qualification"].get("qualifie") else 2

def aiguillage_autotest():
    """Autotest logiciel aiguillage, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    x = np.linspace(0, 10, 400)
    y = 1 / (1 + np.exp(-2 * (x - 5.0)))
    lisse = aiguillage(["x", "y", "y2"],
                          np.column_stack([x, y, 2 * y]),
                          control="x")
    bruite = aiguillage(
        ["x", "y", "bruit"],
        np.column_stack([x, y + rng.normal(0, 0.3, 400),
                         rng.normal(0, 1, 400)]), control="x")
    tests = {
        "lisse_route_pics": lisse["route"] == "lisse_pics"
        and lisse["estimation"] is not None
        and abs(lisse["estimation"] - 5.0) < 0.5,
        "bruite_route_scan": bruite["route"] == "bruite_scan",
        "familles_un_vote": any(
            set(f["membres"]) >= {"y", "y2"} for f in lisse["familles"]),
        "jamais_regime": lisse["verdict_regime"] is None
        and bruite["prediction"] == "NON_DEMONTREE",
        "seuil_calibre_ecrit": AIGUILLAGE_SEUIL_BRUIT > 0,
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests, "scope": "aiguillage_logiciel_seulement"}
