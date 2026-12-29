# Familles, trois verdicts, cassure — familles un vote, lien/cassure/régime, cassure deux étages.

def base_spline_df(z, df):
    """Base spline naturelle de dimension df sur z dans [0,1]."""
    z = np.asarray(z, dtype=float)
    df = int(df)
    if df < 3:
        raise ValueError("df>=3")
    knots = np.linspace(0.0, 1.0, df + 1)[1:-1]  # df-1 noeuds intérieurs

    def d(knot, last):
        num = np.maximum(z - knot, 0.0) ** 3 - np.maximum(z - last, 0.0) ** 3
        return num / (last - knot)

    cols = [np.ones_like(z), z]
    for knot in knots[:-1]:
        cols.append(d(knot, knots[-1]) - d(knots[-2], knots[-1]))
    return np.column_stack(cols)

def cassure_etape1(ctrl, Y, seed=0, n_perm=199, dfs=(4, 6, 8, 12)):
    """Cassure v2 : df spline choisi par BIC avant marche/charnière,
    décision deltaBIC>10 ET p permutation par blocs circulaires <0,05.
    La p permutation simple est aussi rapportée."""
    ctrl = np.asarray(ctrl, dtype=float)
    Y = np.asarray(Y, dtype=float)
    if Y.ndim == 1:
        Y = Y[:, None]
    order = np.argsort(ctrl, kind="stable")
    c = ctrl[order]
    y = Y[order]
    n, n_fam = y.shape
    if n < 30 or n_fam == 0 or np.ptp(c) == 0:
        return {"decision": "NON_EVALUABLE", "reason": "n<30 ou contrôle constant"}
    z = (c - c.min()) / np.ptp(c)
    n_total = n * n_fam
    best_df, best_bic, best_q, best_yres, best_rss = None, None, None, None, None
    bic_by_df = {}
    for df in dfs:
        if df >= n // 5:
            continue
        basis = base_spline_df(z, df)
        q, _ = np.linalg.qr(basis)
        y_res = y - q @ (q.T @ y)
        rss = float(np.sum(y_res ** 2))
        k = n_fam * df + n_fam
        bic = n_total * np.log(max(rss, 1e-300) / n_total) + k * np.log(n_total)
        bic_by_df[int(df)] = float(bic)
        if best_bic is None or bic < best_bic:
            best_df, best_bic, best_q, best_yres, best_rss = df, bic, q, y_res, rss
    q, y_res, rss_a, bic_a = best_q, best_yres, best_rss, best_bic
    lo = max(6, int(np.ceil(0.08 * n)))
    hi = min(n - 6, int(np.floor(0.92 * n)))
    step_idx = max(1, n // 80)
    splits = list(range(lo, hi + 1, step_idx))
    if not splits:
        return {"decision": "NON_EVALUABLE", "reason": "aucun seuil admissible"}
    vecs, meta = [], []
    for s in splits:
        for kind, v in (("marche", (np.arange(n) >= s).astype(float)),
                        ("pente", np.maximum(z - z[s], 0.0))):
            v_res = v - q @ (q.T @ v)
            denom = float(v_res @ v_res)
            if denom <= 1e-12:
                continue
            vecs.append(v_res / np.sqrt(denom))
            meta.append((kind, s))
    V = np.column_stack(vecs)
    proj = V.T @ y_res
    explained = np.sum(proj ** 2, axis=1)
    best = int(np.argmax(explained))
    kind, split = meta[best]
    rss_best = max(rss_a - float(explained[best]), 1e-300)
    k_a = n_fam * best_df + n_fam
    k_b = k_a + n_fam + 1
    bic_b = n_total * np.log(rss_best / n_total) + k_b * np.log(n_total)
    delta_bic = float(bic_a - bic_b)

    block_len = max(5, int(round(n ** (1.0 / 3.0))))
    rng = np.random.default_rng(seed)
    count_block = 0
    count_simple = 0
    n_blocks = int(np.ceil(n / block_len))
    for _ in range(int(n_perm)):
        # blocs circulaires : départ aléatoire, blocs permutés
        start = int(rng.integers(0, n))
        idx_circ = (start + np.arange(n_blocks * block_len)) % n
        blocks = idx_circ.reshape(n_blocks, block_len)
        perm_blocks = blocks[rng.permutation(n_blocks)].ravel()[:n]
        proj_p = V.T @ y_res[perm_blocks]
        expl_p = float(np.max(np.sum(proj_p ** 2, axis=1)))
        bic_p = n_total * np.log(max(rss_a - expl_p, 1e-300) / n_total) + k_b * np.log(n_total)
        if float(bic_a - bic_p) >= delta_bic:
            count_block += 1
        perm = rng.permutation(n)
        proj_s = V.T @ y_res[perm]
        expl_s = float(np.max(np.sum(proj_s ** 2, axis=1)))
        bic_s = n_total * np.log(max(rss_a - expl_s, 1e-300) / n_total) + k_b * np.log(n_total)
        if float(bic_a - bic_s) >= delta_bic:
            count_simple += 1
    p_block = (1 + count_block) / (1 + int(n_perm))
    p_simple = (1 + count_simple) / (1 + int(n_perm))
    decision = "CASSURE" if (delta_bic > 10.0 and p_block < 0.05) else "PAS_DE_CASSURE_DEMONTREE"
    return {
        "decision": decision, "kind": kind,
        "threshold_control": float(c[split]),
        "threshold_pct": float(100.0 * split / n),
        "split_idx": int(split), "delta_bic": delta_bic,
        "df_spline_choisi": int(best_df), "bic_par_df": bic_by_df,
        "bic_smooth": float(bic_a), "bic_best": float(bic_b),
        "p_permutation_blocs": float(p_block),
        "p_permutation_simple": float(p_simple),
        "block_len": int(block_len), "n_perm": int(n_perm),
        "rule": "deltaBIC>10 et p_bloc<0,05 (dev2 gelée)",
        "version": VERSION,
    }

def surrogat_iaaft_residus(y_res, rng, n_iter=20):
    """Surrogat IAAFT multivarié : mêmes phases aléatoires pour toutes
    les familles (cohérence croisée préservée), amplitudes spectrales
    originales, distribution exacte par appariement de rangs."""
    y = np.asarray(y_res, dtype=float)
    n, n_fam = y.shape
    amps = np.abs(np.fft.rfft(y, axis=0))
    sorted_vals = np.sort(y, axis=0)
    # phases initiales conjointes
    phases = rng.uniform(0.0, 2.0 * np.pi, size=(amps.shape[0], 1))
    phases[0] = 0.0
    if n % 2 == 0:
        phases[-1] = 0.0
    spec = amps * np.exp(1j * phases)
    surr = np.fft.irfft(spec, n=n, axis=0)
    for _ in range(int(n_iter)):
        # appariement de rangs : distribution exacte
        ranks = np.argsort(np.argsort(surr, axis=0), axis=0)
        surr = np.take_along_axis(sorted_vals, ranks, axis=0)
        # réimposer les amplitudes spectrales, garder les phases
        spec = np.fft.rfft(surr, axis=0)
        phase = np.angle(spec)
        surr = np.fft.irfft(amps * np.exp(1j * phase), n=n, axis=0)
    ranks = np.argsort(np.argsort(surr, axis=0), axis=0)
    return np.take_along_axis(sorted_vals, ranks, axis=0)

ARCHIVE_PARENT_SHA256 = (
    "f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464"
)

FAMILLES_DEFAUT_DECLAREES = (
    ("m", "abs_m", "m2", "m4"),
    ("mz2", "m4", "binder"),
    ("energy", "e2"),
)

def familles_defaut(flux_names, declared=None):
    """Familles déclarées ou défauts dérivés connus ; chaque flux une fois."""
    names = list(flux_names)
    if declared:
        fams = []
        seen = set()
        for fam in declared:
            keep = [f for f in fam if f in names and f not in seen]
            if keep:
                fams.append(keep)
                seen.update(keep)
        for f in names:
            if f not in seen:
                fams.append([f])
        return fams
    fams = []
    seen = set()
    for group in FAMILLES_DEFAUT_DECLAREES:
        keep = [f for f in group if f in names and f not in seen]
        # m4 appartient à la première famille présente seulement.
        if len(keep) >= 2:
            fams.append(keep)
            seen.update(keep)
    for f in names:
        if f not in seen:
            fams.append([f])
    return fams

def familles_agreger(header, mat, control, declared=None):
    """Agrège par famille : standardisation, signes alignés, moyenne."""
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    c_idx = header.index(control)
    flux_names = [h for i, h in enumerate(header) if i != c_idx]
    flux = mat[:, [i for i in range(len(header)) if i != c_idx]]
    if not np.isfinite(mat).all():
        raise ValueError("Valeurs non finies: refus sans compaction")
    fams = familles_defaut(flux_names, declared)
    cols = []
    fam_names = []
    detail = []
    for fam in fams:
        idx = [flux_names.index(f) for f in fam]
        x = flux[:, idx].astype(float)
        mu = x.mean(axis=0)
        sd = x.std(axis=0)
        sd = np.where(sd > 0, sd, 1.0)
        z = (x - mu) / sd
        signs = np.ones(len(fam))
        for _ in range(5):
            score = (z * signs).mean(axis=1)
            if np.std(score) == 0:
                break
            new_signs = signs.copy()
            for j in range(len(fam)):
                c = np.corrcoef(z[:, j], score)[0, 1]
                if np.isfinite(c) and c < 0:
                    new_signs[j] = -signs[j]
            if np.array_equal(new_signs, signs):
                break
            signs = new_signs
        score = (z * signs).mean(axis=1)
        s_sd = np.std(score)
        if s_sd > 0:
            score = score / s_sd
        cols.append(score)
        fam_names.append("+".join(fam))
        detail.append({"family": fam, "signs": signs.tolist()})
    return {
        "control_values": mat[:, c_idx],
        "family_names": fam_names,
        "families": detail,
        "Y": np.column_stack(cols) if cols else np.empty((len(mat), 0)),
        "n_flux": len(flux_names),
        "n_families": len(fams),
    }

def base_spline(z):
    """Base spline naturelle de dimension 4 sur z dans [0,1]."""
    z = np.asarray(z, dtype=float)
    knots = np.array([0.25, 0.5, 0.75])

    def d(knot, last):
        num = np.maximum(z - knot, 0.0) ** 3 - np.maximum(z - last, 0.0) ** 3
        return num / (last - knot)

    cols = [np.ones_like(z), z]
    for knot in knots[:-1]:
        cols.append(d(knot, knots[-1]) - d(knots[-2], knots[-1]))
    return np.column_stack(cols)

def cassure_spline(ctrl, Y, seed=0, n_perm=199):
    """Cassure au-delà d'une pente douce : marche ou changement de pente.

    Modèle A : spline naturelle df4 par famille. Modèle B : A + marche au
    seuil. Modèle C : A + charnière au seuil. Seuil partagé balayé entre
    8 % et 92 %. Décision gelée : deltaBIC > 10 ET p de permutation des
    résidus (lignes conjointes) < 0,05.
    """
    ctrl = np.asarray(ctrl, dtype=float)
    Y = np.asarray(Y, dtype=float)
    if Y.ndim == 1:
        Y = Y[:, None]
    order = np.argsort(ctrl, kind="stable")
    c = ctrl[order]
    y = Y[order]
    n, n_fam = y.shape
    if n < 30 or n_fam == 0 or np.ptp(c) == 0:
        return {"decision": "NON_EVALUABLE", "reason": "n<30 ou contrôle constant"}
    z = (c - c.min()) / np.ptp(c)
    basis = base_spline(z)
    q, _ = np.linalg.qr(basis)
    y_res = y - q @ (q.T @ y)
    rss_a = float(np.sum(y_res ** 2))
    lo = max(6, int(np.ceil(0.08 * n)))
    hi = min(n - 6, int(np.floor(0.92 * n)))
    step_idx = max(1, n // 80)
    splits = list(range(lo, hi + 1, step_idx))
    if not splits:
        return {"decision": "NON_EVALUABLE", "reason": "aucun seuil admissible"}

    def candidates():
        vecs = []
        meta = []
        for s in splits:
            v_step = (np.arange(n) >= s).astype(float)
            v_hinge = np.maximum(z - z[s], 0.0)
            for kind, v in (("marche", v_step), ("pente", v_hinge)):
                v_res = v - q @ (q.T @ v)
                denom = float(v_res @ v_res)
                if denom <= 1e-12:
                    continue
                vecs.append(v_res / np.sqrt(denom))
                meta.append((kind, s))
        return np.column_stack(vecs), meta

    V, meta = candidates()
    proj = V.T @ y_res
    explained = np.sum(proj ** 2, axis=1)
    best = int(np.argmax(explained))
    kind, split = meta[best]
    rss_best = max(rss_a - float(explained[best]), 1e-300)
    n_total = n * n_fam
    k_a = n_fam * basis.shape[1] + n_fam
    k_b = k_a + n_fam + 1
    bic_a = n_total * np.log(max(rss_a, 1e-300) / n_total) + k_a * np.log(n_total)
    bic_b = n_total * np.log(rss_best / n_total) + k_b * np.log(n_total)
    delta_bic = float(bic_a - bic_b)

    rng = np.random.default_rng(seed)
    count_ge = 0
    for _ in range(int(n_perm)):
        perm = rng.permutation(n)
        proj_p = V.T @ y_res[perm]
        expl_p = float(np.max(np.sum(proj_p ** 2, axis=1)))
        rss_p = max(rss_a - expl_p, 1e-300)
        bic_p = n_total * np.log(rss_p / n_total) + k_b * np.log(n_total)
        if float(bic_a - bic_p) >= delta_bic:
            count_ge += 1
    p_perm = (1 + count_ge) / (1 + int(n_perm))
    decision = "CASSURE" if (delta_bic > 10.0 and p_perm < 0.05) else "PAS_DE_CASSURE_DEMONTREE"
    return {
        "decision": decision,
        "kind": kind,
        "threshold_control": float(c[split]),
        "threshold_pct": float(100.0 * split / n),
        "split_idx": int(split),
        "delta_bic": delta_bic,
        "bic_smooth": float(bic_a),
        "bic_best": float(bic_b),
        "p_permutation_residus": float(p_perm),
        "n_perm": int(n_perm),
        "rss_smooth": rss_a,
        "rss_best": rss_best,
        "rule": "deltaBIC>10 et p_perm<0,05 (gelée)",
    }

def trois_verdicts(header, mat, control, seed=0, declared_families=None,
                      with_lien=True, n_perm=199):
    """Lien, cassure, régime : trois lectures séparées."""
    agg = familles_agreger(header, mat, control, declared_families)
    cassure = cassure_spline(agg["control_values"], agg["Y"], seed=seed, n_perm=n_perm)
    lien = None
    if with_lien:
        res = axe_externe((list(header), np.asarray(mat, dtype=float)), control,
                          seed=seed, n_nulls=200, null_mode="permute",
                          rotations=False, jobs=2)
        r = res["resultats"][control]
        lien = {
            "decision": "LIEN" if (r.get("p_empirique_sup") is not None
                                   and r["p_empirique_sup"] < 0.05) else "PAS_DE_LIEN_DEMONTRE",
            "verdict_axe_historique": r.get("verdict"),
            "maxsep": r.get("maxsep_reel"),
            "threshold_control": r.get("boundary_control"),
            "p_permutation": r.get("p_empirique_sup"),
            "plateau": r.get("plateau_flag"),
            "width90": r.get("width90"),
        }
    return {
        "version_private_next": VERSION,
        "parent_sha256": ARCHIVE_PARENT_SHA256,
        "control": control,
        "n": int(len(agg["control_values"])),
        "n_flux": agg["n_flux"],
        "n_families": agg["n_families"],
        "families": agg["families"],
        "LIEN": lien,
        "CASSURE": cassure,
        "REGIME": {"decision": "NOT_ESTABLISHED",
                   "reason": "référence 4 et régime physique non démontrés par ce test"},
        "aucun_verdict_global": True,
    }

def familles_rotations(header, mat, control, seed=0, declared_families=None):
    """Rotations entre familles agrégées seulement (chantier 3)."""
    agg = familles_agreger(header, mat, control, declared_families)
    fam_header = [control] + agg["family_names"]
    fam_mat = np.column_stack([agg["control_values"], agg["Y"]])
    res = axe_externe((fam_header, fam_mat), control, seed=seed, n_nulls=200,
                      null_mode="permute", rotations=True, jobs=2)
    rows = {}
    for ctrl, r in res["resultats"].items():
        rows[ctrl] = {"verdict": r.get("verdict"), "maxsep": r.get("maxsep_reel"),
                      "threshold": r.get("boundary_control"),
                      "p": r.get("p_empirique_sup")}
    return {"families": agg["families"], "rotations_familles": rows}

def route_axe(argv=None):
    """Route canonique --axe, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Atelier privé : trois verdicts séparés (lien/cassure/régime)")
    ap.add_argument("--input", required=True)
    ap.add_argument("--control", required=True)
    ap.add_argument("--seed", type=int, default=20261227)
    ap.add_argument("--output")
    ap.add_argument("--families-json", help='ex. [["m","abs_m","m2","m4"]]')
    ap.add_argument("--no-lien", action="store_true")
    ap.add_argument("--rotations-familles", action="store_true")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    declared = json.loads(q.families_json) if q.families_json else None
    out = trois_verdicts(header, mat, q.control, seed=q.seed,
                            declared_families=declared,
                            with_lien=not q.no_lien)
    if q.rotations_familles:
        out["rotations_familles"] = familles_rotations(
            header, mat, q.control, seed=q.seed, declared_families=declared)
    emettre(out, q.output)
    return 0

def axe_autotest():
    """Autotest logiciel axe, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    n = 400
    ctrl = np.linspace(0.0, 1.0, n)
    tests = {}
    # Pente douce pure : pas de cassure attendue.
    y_smooth = np.column_stack([
        1.0 / (1.0 + np.exp(-5.0 * (ctrl - 0.5))) + rng.normal(0, 0.3, n),
        -1.0 / (1.0 + np.exp(-5.0 * (ctrl - 0.5))) + rng.normal(0, 0.3, n),
    ])
    r = cassure_spline(ctrl, y_smooth, seed=1, n_perm=99)
    tests["pente_douce_pas_de_cassure"] = r["decision"] != "CASSURE"
    # Vraie marche : cassure attendue près de 0,5.
    y_step = np.column_stack([
        (ctrl >= 0.5).astype(float) + rng.normal(0, 0.3, n),
        -(ctrl >= 0.5).astype(float) + rng.normal(0, 0.3, n),
    ])
    r2 = cassure_spline(ctrl, y_step, seed=1, n_perm=99)
    tests["marche_cassure"] = r2["decision"] == "CASSURE"
    tests["marche_localisation"] = abs(r2["threshold_control"] - 0.5) < 0.05
    fams = familles_defaut(["m", "abs_m", "m2", "m4", "energy", "e2"])
    tests["familles_derivees"] = ["m", "abs_m", "m2", "m4"] in fams and ["energy", "e2"] in fams
    return {"all_passed": all(tests.values()), "passed": sum(tests.values()),
            "total": len(tests), "checks": tests,
            "scope": "next_logiciel_seulement"}

CASSURE_LAG1_SEUIL = 0.2  # gelé au protocole dev7, ne pas régler

def lag1_moyen(residus):
    """Lag-1 moyen (signé) par famille des résidus, ordre du contrôle."""
    r = np.asarray(residus, dtype=float)
    if r.ndim == 1:
        r = r[:, None]
    vals = []
    for j in range(r.shape[1]):
        v = r[:, j] - np.mean(r[:, j])
        denom = float(v @ v)
        vals.append(float(v[:-1] @ v[1:]) / denom if denom > 0 else 0.0)
    return float(np.mean(vals)), [float(v) for v in vals]

def cassure_deux_etages(ctrl, Y, seed=0, n_perm=99, dfs=(4, 6, 8, 12),
                  iaaft_iter=20):
    """Cassure deux étages (dev7 A, protocole gelé 2026-12-27).

    Étage 1 : cassure_etape1 (spline df par BIC, deltaBIC, blocs).
    Lag-1 moyen des résidus du modèle lisse (même ajustement que v2,
    recalculé ici sans modifier v2) : si <= 0,2, la décision v2
    tranche. Si > 0,2 et deltaBIC > 10, étage 2 : surrogats IAAFT
    des résidus dont la composante ajustée (marche ou pente au
    meilleur seuil) est retirée ; décision CASSURE si p_iaaft < 0,05.
    Le p_bloc v2 est rapporté mais ne bloque pas l'étage 2 : le nul
    IAAFT est le nul sensible à la corrélation, le double verrou
    blocs+IAAFT était la conservativité mesurée en dev3. Si
    deltaBIC <= 10, pas de cassure, IAAFT sauté (comme v3).
    """
    etape1 = cassure_etape1(ctrl, Y, seed=seed, n_perm=n_perm, dfs=dfs)
    if etape1.get("decision") == "NON_EVALUABLE":
        out = dict(etape1)
        out.update({"version": VERSION, "etage": 0,
                    "rule": "non évaluable à l'étage 1 (v2)"})
        return out
    # Réajustement identique à v2 pour obtenir résidus et composante.
    ctrl_a = np.asarray(ctrl, dtype=float)
    Y_a = np.asarray(Y, dtype=float)
    if Y_a.ndim == 1:
        Y_a = Y_a[:, None]
    order = np.argsort(ctrl_a, kind="stable")
    c = ctrl_a[order]
    y = Y_a[order]
    n, n_fam = y.shape
    z = (c - c.min()) / np.ptp(c)
    n_total = n * n_fam
    best = None
    for df in dfs:
        if df >= n // 5:
            continue
        basis = base_spline_df(z, df)
        q, _ = np.linalg.qr(basis)
        y_res = y - q @ (q.T @ y)
        rss = float(np.sum(y_res ** 2))
        k = n_fam * df + n_fam
        bic = n_total * np.log(max(rss, 1e-300) / n_total) + k * np.log(n_total)
        if best is None or bic < best[1]:
            best = (df, bic, q, y_res, rss)
    best_df, bic_a, q, y_res, rss_a = best
    lag1, lag1_par_famille = lag1_moyen(y_res)
    out = dict(etape1)
    out.update({
        "version": VERSION,
        "version_etage1": etape1.get("version"),
        "lag1_residus_lisses": lag1,
        "lag1_par_famille": lag1_par_famille,
        "lag1_seuil_gele": CASSURE_LAG1_SEUIL,
        "decision_v2": etape1["decision"],
    })
    if lag1 <= CASSURE_LAG1_SEUIL:
        out.update({"etage": 1, "p_iaaft": None, "perm_iaaft_calculees": False,
                    "rule": "lag1<=0,2 : décision v2 tranche "
                            "(deltaBIC>10 et p_bloc<0,05)"})
        return out
    if etape1["delta_bic"] <= 10.0 or int(n_perm) == 0:
        out.update({"etage": 2, "decision": "PAS_DE_CASSURE_DEMONTREE",
                    "p_iaaft": 1.0, "perm_iaaft_calculees": False,
                    "rule": "lag1>0,2 mais deltaBIC<=10 : pas de cassure, "
                            "IAAFT sauté"})
        return out
    lo = max(6, int(np.ceil(0.08 * n)))
    hi = min(n - 6, int(np.floor(0.92 * n)))
    splits = list(range(lo, hi + 1, max(1, n // 80)))
    vecs, meta = [], []
    for s in splits:
        for kind, v in (("marche", (np.arange(n) >= s).astype(float)),
                        ("pente", np.maximum(z - z[s], 0.0))):
            v_res = v - q @ (q.T @ v)
            denom = float(v_res @ v_res)
            if denom <= 1e-12:
                continue
            vecs.append(v_res / np.sqrt(denom))
            meta.append((kind, s))
    V = np.column_stack(vecs)
    proj = V.T @ y_res
    explained = np.sum(proj ** 2, axis=1)
    b = int(np.argmax(explained))
    # Résidus composante retirée : le nul ne contient plus la marche.
    residus_retires = y_res - np.outer(V[:, b], proj[b])
    rng = np.random.default_rng(seed)
    count = 0
    for _ in range(int(n_perm)):
        surr = surrogat_iaaft_residus(residus_retires, rng, n_iter=iaaft_iter)
        expl = float(np.max(np.sum((V.T @ surr) ** 2, axis=1)))
        if expl >= float(explained[b]):
            count += 1
    p_iaaft = (1 + count) / (1 + int(n_perm))
    out.update({
        "etage": 2,
        "decision": "CASSURE" if p_iaaft < 0.05
        else "PAS_DE_CASSURE_DEMONTREE",
        "p_iaaft": float(p_iaaft),
        "iaaft_iter": int(iaaft_iter),
        "perm_iaaft_calculees": True,
        "composante_retiree": meta[b][0],
        "rule": "lag1>0,2 : IAAFT résidus composante retirée tranche "
                "(deltaBIC>10 et p_iaaft<0,05 ; p_bloc rapporté, "
                "non bloquant)",
    })
    return out

def route_cassure(argv=None):
    """Route canonique --cassure, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Cassure deux étages (v2 puis IAAFT marche "
                    "retirée si lag1>0,2), trois verdicts séparés")
    ap.add_argument("--input", required=True)
    ap.add_argument("--control", required=True)
    ap.add_argument("--seed", type=int, default=20261227)
    ap.add_argument("--output")
    ap.add_argument("--no-lien", action="store_true")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    agg = familles_agreger(header, mat, q.control)
    out = {
        "version": VERSION, "control": q.control,
        "n": int(len(agg["control_values"])),
        "n_flux": agg["n_flux"], "n_families": agg["n_families"],
        "families": agg["families"],
        "CASSURE_V4": cassure_deux_etages(agg["control_values"], agg["Y"],
                                    seed=q.seed),
        "REGIME": {"decision": "NOT_ESTABLISHED"},
    }
    if not q.no_lien:
        res = axe_externe((list(header), np.asarray(mat, dtype=float)),
                          q.control, seed=q.seed, n_nulls=200,
                          null_mode="permute", rotations=False, jobs=2)
        r = res["resultats"][q.control]
        out["LIEN"] = {
            "decision": "LIEN" if (r.get("p_empirique_sup") is not None
                                   and r["p_empirique_sup"] < 0.05)
            else "PAS_DE_LIEN_DEMONTRE",
            "maxsep": r.get("maxsep_reel"),
            "threshold_control": r.get("boundary_control"),
            "p_permutation": r.get("p_empirique_sup"),
        }
    emettre(out, q.output)
    return 0

def cassure_autotest():
    """Autotest logiciel cassure, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    tests = {}
    n = 400
    ctrl = np.linspace(0.0, 1.0, n)
    # lag1 exact sur série alternée : corrélation -1
    alt = np.tile([1.0, -1.0], 200)
    tests["lag1_alterne"] = abs(lag1_moyen(alt)[0] + 1.0) < 0.01
    # bruit iid pur : étage 1, pas de cassure
    y_iid = rng.normal(0, 0.5, size=(n, 2))
    r = cassure_deux_etages(ctrl, y_iid, seed=1)
    tests["iid_etage1_pas_de_cassure"] = (
        r["etage"] == 1 and r["decision"] != "CASSURE")
    # marche iid : cassure (quel que soit l'étage déclenché)
    y_step = np.column_stack([
        (ctrl >= 0.5).astype(float) + rng.normal(0, 0.3, n),
        -(ctrl >= 0.5).astype(float) + rng.normal(0, 0.3, n)])
    r = cassure_deux_etages(ctrl, y_step, seed=1)
    tests["marche_iid_cassure"] = r["decision"] == "CASSURE"
    # AR(1) pur fort, pas de marche : étage 2 déclenché, refusé
    e = rng.normal(size=n)
    ar = np.zeros(n)
    for i in range(1, n):
        ar[i] = 0.8 * ar[i - 1] + e[i]
    r = cassure_deux_etages(ctrl, np.column_stack([ar, -ar]), seed=1)
    tests["ar_pur_etage2_refuse"] = (
        r["lag1_residus_lisses"] > CASSURE_LAG1_SEUIL
        and r["decision"] != "CASSURE")
    # marche + bruit AR(1) : étage 2, cassure retrouvée
    e2 = rng.normal(0, 0.3, size=(n, 2))
    noise = np.zeros((n, 2))
    for i in range(1, n):
        noise[i] = 0.5 * noise[i - 1] + np.sqrt(0.75) * e2[i]
    y_step_ar = np.column_stack([
        (ctrl >= 0.5).astype(float), -(ctrl >= 0.5).astype(float)]) + noise
    r = cassure_deux_etages(ctrl, y_step_ar, seed=1)
    tests["marche_ar_etage2_cassure"] = (
        r["etage"] == 2 and r["decision"] == "CASSURE")
    return {"all_passed": all(tests.values()), "passed": sum(tests.values()),
            "total": len(tests), "checks": tests,
            "scope": "cassure_logiciel_seulement"}
