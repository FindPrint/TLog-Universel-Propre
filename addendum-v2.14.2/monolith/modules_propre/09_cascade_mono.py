# Cascade cinq seuils et mono-colonne — cascade, bootstrap, walk-forward, CSD, témoins, mono.

# Aucun poids par domaine : instrument agnostique, aucun nom de
# domaine dans le moteur, aucune route spécifique.
CASCADE_POIDS_DOMAINE_NON_ACTIFS = {
    "poids": None,
    "statut": "DORMANT_NON_ACTIF_sans_revalidation",
    "note": "aucun poids par domaine, instrument agnostique",
}

def _cascade_fini(v):
    """Float fini ou None (cascade)."""
    try:
        v = float(v)
    except Exception:
        return None
    return v if math.isfinite(v) else None

def cascade_worker_budget(requested=None, n_tasks=1, payload_bytes=0):
    """Budget workers borné CPU et RAM disponible, sans lancer de pool."""
    cpu = int(os.cpu_count() or 1)
    logical = max(1, cpu - 1)
    mem = None
    try:
        for line in pathlib.Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                mem = int(line.split()[1]) * 1024
                break
    except Exception:
        mem = None
    per = max(int(payload_bytes) * 6, 80 * 1024 * 1024)
    mem_cap = max(1, int(mem * 0.5) // per) if mem else logical
    safe = max(1, min(logical, mem_cap, max(1, int(n_tasks)), cpu))
    chosen = safe if requested is None else max(
        1, min(int(requested), cpu, max(1, int(n_tasks))))
    return {"chosen": chosen, "safe_cap": safe, "cpu_count": cpu,
            "memory_cap": mem_cap, "available_memory_bytes": mem,
            "payload_bytes": int(payload_bytes),
            "oversubscribed_vs_safe_cap": bool(chosen > safe),
            "note": "budget seulement, aucun pool lancé par cette lecture"}

def cascade_telemetry(events, path=None):
    """Télémétrie JSONL optionnelle ; retourne les événements tels quels."""
    rows = [{"t_unix": time.time(), **dict(e)} for e in events]
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return {"n_events": len(rows), "path": path, "events": rows}

def _cascade_scan(ctrl, Y, lo_frac=0.08, hi_frac=0.92):
    """Scan Cohen-d : séparation moyenne absolue par famille, seuil central."""
    c = np.asarray(ctrl, dtype=float).ravel()
    y = np.asarray(Y, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    order = np.argsort(c, kind="stable")
    c, y = c[order], y[order]
    n = len(c)
    if n < 30 or y.shape[1] == 0 or np.ptp(c) == 0:
        return None
    lo = max(6, int(math.ceil(lo_frac * n)))
    hi = min(n - 6, int(math.floor(hi_frac * n)))
    if hi <= lo:
        return None
    # Statistiques suffisantes cumulées, aucun groupe concaténé.
    cs = np.vstack([np.zeros(y.shape[1]), np.cumsum(y, axis=0)])
    cs2 = np.vstack([np.zeros(y.shape[1]), np.cumsum(y * y, axis=0)])
    best = None
    for s in range(lo, hi + 1):
        n1, n2 = s, n - s
        m1, m2 = cs[s] / n1, (cs[n] - cs[s]) / n2
        v1 = np.maximum(cs2[s] / n1 - m1 ** 2, 0.0)
        v2 = np.maximum((cs2[n] - cs2[s]) / n2 - m2 ** 2, 0.0)
        pooled = np.sqrt(((n1 - 1) * v1 + (n2 - 1) * v2) / max(n - 2, 1))
        d = np.where(pooled > 1e-12, (m2 - m1) / np.maximum(pooled, 1e-12), 0.0)
        score = float(np.mean(np.abs(d)))
        if best is None or score > best["score_maxsep_cohen"]:
            best = {"split_idx": int(s), "threshold_control": float(c[s]),
                    "threshold_pct": float(100.0 * s / n),
                    "score_maxsep_cohen": score,
                    "cohen_d_par_famille": [float(v) for v in d]}
    return best

def cascade_seuils(ctrl, Y, descriptive_bord=False):
    """Cascade 5 seuils : lecture de chaîne causale, jamais un verdict."""
    c = np.asarray(ctrl, dtype=float).ravel()
    y = np.asarray(Y, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    order = np.argsort(c, kind="stable")
    c, y = c[order], y[order]
    central = _cascade_scan(c, y)
    if central is None:
        return {"statut": "NON_EVALUABLE", "lecture": "chaine_causale_pas_verdict"}
    s = central["split_idx"]

    def sub(a, b):
        if b - a < 30:
            return None
        r = _cascade_scan(c[a:b], y[a:b])
        if r is None:
            return None
        r = dict(r)
        r["split_idx"] = int(a + r["split_idx"])
        r["threshold_pct"] = float(100.0 * r["split_idx"] / len(c))
        return r

    left, right = sub(0, s), sub(s, len(c))
    zones = []
    for nom, r in (("bord_bas", sub(0, left["split_idx"]) if left else None),
                   ("avant", left), ("central", central),
                   ("apres", right),
                   ("bord_haut", sub(right["split_idx"], len(c)) if right else None)):
        zones.append({"zone": nom, "seuil": r})
    zones = [anti_bord_zone(z, len(c), descriptive_bord) for z in zones]
    return {"statut": "LECTURE", "zones": zones,
            "anti_bord_strict": True,
            "lecture_descriptive_bord": bool(descriptive_bord),
            "lecture": "chaine_causale_pas_verdict",
            "note": "seuils successifs possibles, aucun consensus exigé, "
                    "sélection multiple non corrigée, pas une prédiction ; "
                    "zone au bord = BORD_NON_EVALUABLE sans seuil rapporté "
                    "sauf lecture descriptive explicitement demandée"}

def cascade_bootstrap_ci(ctrl, Y, n_boot=200, seed=0, descriptive_bord=False):
    """Bootstrap par lignes appariées : intervalle du seuil central."""
    c = np.asarray(ctrl, dtype=float).ravel()
    y = np.asarray(Y, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    base = _cascade_scan(c, y)
    if base is None:
        return {"statut": "NON_EVALUABLE"}
    rng = np.random.default_rng(seed)
    ths, pcts, scores = [], [], []
    for _ in range(int(n_boot)):
        idx = rng.integers(0, len(c), len(c))
        r = _cascade_scan(c[idx], y[idx])
        if r is not None:
            ths.append(r["threshold_control"])
            pcts.append(r["threshold_pct"])
            scores.append(r["score_maxsep_cohen"])

    def ci(v):
        a = np.asarray(v, dtype=float)
        return {"mediane": float(np.median(a)),
                "ic95": [float(np.percentile(a, 2.5)),
                         float(np.percentile(a, 97.5))]} if len(a) else None

    out = {"statut": "OK", "seuil": base, "n_boot": int(n_boot),
            "n_boot_valides": len(ths), "seed": int(seed),
            "threshold_control": ci(ths), "threshold_pct": ci(pcts),
            "score": ci(scores),
            "note": "incertitude du seuil, pas preuve de rupture"}
    return anti_bord_bootstrap(out, len(c), descriptive_bord)

def cascade_walk_forward(ctrl, Y, n_folds=5):
    """Walk-forward sur l'axe ordonné : seuil passé, effet futur, sans fuite."""
    c = np.asarray(ctrl, dtype=float).ravel()
    y = np.asarray(Y, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    order = np.argsort(c, kind="stable")
    c, y = c[order], y[order]
    n = len(c)
    folds = []
    for k in range(1, int(n_folds) + 1):
        cut = int(n * k / (int(n_folds) + 1))
        if cut < 30 or n - cut < 10:
            continue
        train = _cascade_scan(c[:cut], y[:cut])
        if train is None:
            continue
        # Effet futur : écart standardisé test vs train, signe du train.
        mu, sd = y[:cut].mean(axis=0), y[:cut].std(axis=0)
        sd = np.where(sd > 0, sd, 1.0)
        effet = float(np.mean(((y[cut:].mean(axis=0) - mu) / sd)
                              * np.sign(train["cohen_d_par_famille"])))
        ab = anti_bord_seuil(cut, train["split_idx"])
        folds.append({"fold": k, "cut_idx": cut,
                      "threshold_control_train": (
                          train["threshold_control"]
                          if ab["evaluable"] else None),
                      "anti_bord": ab,
                      "score_train": train["score_maxsep_cohen"],
                      "effet_futur_signe": effet})
    return {"statut": "OK" if folds else "NON_EVALUABLE", "folds": folds,
            "effet_futur_median": (float(np.median(
                [f["effet_futur_signe"] for f in folds])) if folds else None),
            "note": "axe ordonné, pas un temps sauf ordre déclaré ; "
                    "validation descriptive, prédiction non démontrée"}

def cascade_dual_zscore(header, mat, control):
    """Dual zscore diagnostic : intra-flux contre échelle du contrôle."""
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    ci = header.index(control)
    ctrl = mat[:, ci]
    out = {}
    for i, name in enumerate(header):
        if i == ci:
            continue
        x = mat[:, i]
        def z(v, mu, sd):
            return (v - mu) / sd if sd > 0 else np.zeros_like(v)
        zi = z(x, x.mean(), x.std(ddof=1) if len(x) > 1 else 0.0)
        zc = z(x, ctrl.mean(), ctrl.std(ddof=1) if len(ctrl) > 1 else 0.0)
        out[name] = {
            "ecart_moyen_abs": float(np.mean(np.abs(zi - zc))),
            "correlation": _cascade_fini(np.corrcoef(zi, zc)[0, 1])
            if np.std(zi) > 0 and np.std(zc) > 0 else None}
    return {"diagnostic": "dual_zscore", "flux": out,
            "note": "zscore_control interprétable seulement si unités "
                    "compatibles avec le contrôle ; diagnostic, pas verdict"}

def _cascade_spearman(a, b):
    """Corrélation de Spearman (cascade)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or np.std(a) == 0 or np.std(b) == 0:
        return None
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return _cascade_fini(np.corrcoef(ra, rb)[0, 1])

def cascade_csd_redundancy(x, Y=None, n_windows=8):
    """CSD consensus fenêtres + redondance des flux, descriptifs."""
    x = np.asarray(x, dtype=float).ravel()
    if not np.isfinite(x).all():
        raise ValueError("non-finis refusés, aucun filtrage silencieux")
    if len(x) < 80:
        return {"statut": "NON_EVALUABLE", "raison": "n<80"}
    wins = np.array_split(x, int(n_windows))
    var = [float(np.var(w)) for w in wins]
    lag1 = []
    for w in wins:
        lag1.append(float(np.corrcoef(w[:-1], w[1:])[0, 1])
                    if len(w) > 2 and np.std(w) > 0 else 0.0)
    skew = [float(np.mean(((w - w.mean()) / (w.std() or 1.0)) ** 3))
            for w in wins]
    idx = np.arange(len(wins), dtype=float)
    tendances = {"variance": _cascade_spearman(idx, var),
                 "lag1": _cascade_spearman(idx, lag1),
                 "skew": _cascade_spearman(idx, skew)}
    signes = [np.sign(v) for v in tendances.values() if v is not None]
    consensus = float(np.mean(signes)) if signes else None
    redund = None
    if Y is not None and np.asarray(Y).ndim == 2 and np.asarray(Y).shape[1] > 1:
        Y = np.asarray(Y, dtype=float)
        corr = np.corrcoef(Y, rowvar=False)
        iu = np.triu_indices(corr.shape[0], k=1)
        vals = np.abs(corr[iu][np.isfinite(corr[iu])])
        eig = np.linalg.eigvalsh(np.nan_to_num(corr))
        eig = np.maximum(eig, 0.0)
        redund = {"correlation_abs_mediane": float(np.median(vals)) if len(vals) else None,
                  "rang_effectif": float((eig.sum() ** 2) / np.sum(eig ** 2))
                  if np.sum(eig ** 2) > 0 else None,
                  "n_flux": int(Y.shape[1])}
    return {"statut": "OK", "tendances_fenetres": tendances,
            "consensus_signe": consensus, "redondance_flux": redund,
            "note": "signaux précoces descriptifs, pas une alerte ; "
                    "qualifier par C7/C8 avant toute lecture"}

def _cascade_plongement(x, m=4, tau=1, cap=90):
    """Plongement borné pour témoins cascade."""
    x = np.asarray(x, dtype=float).ravel()
    if not np.isfinite(x).all():
        raise ValueError("non-finis refusés, aucun filtrage silencieux")
    if len(x) > cap:
        x = x[np.linspace(0, len(x) - 1, cap).astype(int)]
    sd = x.std()
    z = (x - x.mean()) / sd if sd > 0 else x - x.mean()
    rows = [z[i:i + (m - 1) * tau + 1:tau]
            for i in range(len(z) - (m - 1) * tau)]
    return np.asarray(rows, dtype=float) if rows else np.empty((0, m))

def cascade_witness_estimators(x):
    """Estimateurs témoins v6.2 réels : DANCo, homologie H0, LZ, MF-DFA."""
    x = np.asarray(x, dtype=float).ravel()
    if not np.isfinite(x).all():
        raise ValueError("non-finis refusés, aucun filtrage silencieux")
    out = {}
    # DANCo allégé : MLE voisins corrigé par angle, plongement déclaré m=4.
    mat = _cascade_plongement(x, m=4)
    danco = None
    if len(mat) >= 20:
        diff = mat[:, None, :] - mat[None, :, :]
        dist = np.sqrt(np.sum(diff ** 2, axis=2))
        np.fill_diagonal(dist, np.inf)
        nn = np.argsort(dist, axis=1)[:, :6]
        nd = np.take_along_axis(dist, nn, axis=1)
        locals_, cos2 = [], []
        for i in range(len(mat)):
            di = nd[i][np.isfinite(nd[i]) & (nd[i] > 1e-12)]
            if len(di) >= 3:
                acc = np.sum(np.log(di[-1] / di[:-1]))
                if acc > 0:
                    locals_.append((len(di) - 1) / acc)
            v1, v2 = mat[nn[i, 0]] - mat[i], mat[nn[i, 1]] - mat[i]
            n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
            if n1 > 1e-12 and n2 > 1e-12:
                cos2.append((float(v1 @ v2) / (n1 * n2)) ** 2)
        if len(locals_) >= 12 and cos2:
            d_mle, mc = float(np.mean(locals_)), float(np.mean(cos2))
            d_ang = 1.0 / mc if mc > 1e-8 else d_mle
            danco = float(min(2.0 / (1.0 / d_mle + 1.0 / d_ang)
                              if d_ang < d_mle else d_mle, 4.0))
    out["DANCo_temoin_m4"] = danco
    # Homologie persistante H0 : échelle des composantes connexes.
    mat3 = _cascade_plongement(x, m=3, cap=64)
    hom = None
    if len(mat3) >= 20:
        diff = mat3[:, None, :] - mat3[None, :, :]
        dist = np.sqrt(np.sum(diff ** 2, axis=2))
        iu = np.triu_indices(len(mat3), k=1)
        dvec = np.sort(dist[iu][dist[iu] > 0])
        if len(dvec) >= 20:
            radii = np.unique(np.geomspace(np.quantile(dvec, 0.02),
                                           np.quantile(dvec, 0.30), 7))
            parent = list(range(len(mat3)))

            def find(a):
                while parent[a] != a:
                    parent[a] = parent[parent[a]]
                    a = parent[a]
                return a

            edges = sorted(zip(dist[iu], iu[0], iu[1]))
            comp, ei, xs, ys = len(mat3), 0, [], []
            for r in radii:
                while ei < len(edges) and edges[ei][0] <= r:
                    ra, rb = find(int(edges[ei][1])), find(int(edges[ei][2]))
                    if ra != rb:
                        parent[ra] = rb
                        comp -= 1
                    ei += 1
                if comp >= 2:
                    xs.append(math.log(1.0 / r))
                    ys.append(math.log(comp))
            if len(xs) >= 3 and np.std(xs) > 0:
                hom = _cascade_fini(np.polyfit(xs, ys, 1)[0])
    out["HomologieH0_temoin_m3"] = hom
    # Kolmogorov LZ76, alphabet 4 symboles, proxy non borné.
    lz = None
    if len(x) >= 32:
        z = x[:500]
        seq = np.digitize(z, np.quantile(z, [0.25, 0.5, 0.75])).tolist()
        seen, cur, count = set(), (), 0
        for s in seq:
            cur = cur + (s,)
            if cur not in seen:
                seen.add(cur)
                count += 1
                cur = ()
        lz = float(count)
    out["KolmogorovLZ_temoin"] = lz
    # MF-DFA court : largeur du spectre.
    mfdfa = None
    if len(x) >= 64:
        z = (x - x.mean()) / (x.std() or 1.0)
        y = np.cumsum(z - z.mean())
        scales = np.unique(np.logspace(math.log10(8),
                                       math.log10(max(9, len(x) // 4)),
                                       num=8).astype(int))
        hq = {}
        for q in (-3, -1, 1, 2, 3):
            ls, lf = [], []
            for sc in scales:
                seg = len(x) // int(sc)
                if seg < 2:
                    continue
                blocks = y[:seg * int(sc)].reshape(seg, int(sc))
                t = np.arange(int(sc), dtype=float)
                # Détendage linéaire vectorisé par bloc.
                tc = t - t.mean()
                slope = (blocks @ tc) / float(tc @ tc)
                resid = blocks - (blocks.mean(axis=1, keepdims=True)
                                  + np.outer(slope, tc))
                var = np.mean(resid ** 2, axis=1)
                var = var[var > 1e-18]
                if len(var):
                    fq = float(np.mean(var ** (q / 2.0)) ** (1.0 / q))
                    if fq > 0:
                        ls.append(math.log(int(sc)))
                        lf.append(math.log(fq))
            if len(ls) >= 3:
                hq[q] = float(np.polyfit(ls, lf, 1)[0])
        if len(hq) >= 3:
            alphas = []
            qs = sorted(hq)
            for i, q in enumerate(qs):
                lo = qs[max(i - 1, 0)]
                hi = qs[min(i + 1, len(qs) - 1)]
                dh = (hq[hi] - hq[lo]) / (hi - lo) if hi != lo else 0.0
                alphas.append(hq[q] + q * dh)
            mfdfa = float(max(alphas) - min(alphas))
    out["MF_DFA_delta_alpha_temoin"] = mfdfa
    out["note"] = ("témoins réels adaptés v6.2, plongements déclarés, "
                   "jamais moyennés aux classes, garde m avant alerte")
    return out

def cascade_horizons(x, ctrl=None, Y=None, horizons=(1, 3, 6, 12)):
    """L1-L7 prospectif explicite : description gelée, prédiction non démontrée."""
    x = np.asarray(x, dtype=float).ravel()
    if not np.isfinite(x).all():
        raise ValueError("non-finis refusés, aucun filtrage silencieux")
    ancres = ancres_c1_c8(x, n_null=0) if len(x) >= 30 else {}
    tension = ancres.get("vecteur_tension_c1_c8", {})
    cascade = cascade_seuils(ctrl, Y) if ctrl is not None and Y is not None else None
    par_h = {}
    for h in horizons:
        h = int(h)
        tail = x[-max(10, h * 5):] if len(x) else x
        slope = float(np.polyfit(np.arange(len(tail)), tail, 1)[0])\
            if len(tail) >= 3 else None
        par_h[str(h)] = {
            "L1_direction_pente_recente": slope,
            "L2_magnitude_ecart_type_recente": float(np.std(tail)) if len(tail) else None,
            "L3_regime_tension_C1_C8": tension,
            "L4_risque_ratio_variance": float(
                np.var(x[-len(x) // 4:]) / np.var(x[:len(x) // 4]))
            if len(x) >= 40 and np.var(x[:len(x) // 4]) > 0 else None,
            "L5_complexite_C5": tension.get("C5"),
            "L6_prochain_seuil_cascade": cascade,
            "L7_coherence": "signes C1-C6 rapportés sans moyenne globale",
        }
    return {"protocole": "prospectif_explicite_gele_avant_lecture",
            "prediction": "NON_DEMONTREE", "horizons": par_h,
            "poids_domaine": CASCADE_POIDS_DOMAINE_NON_ACTIFS,
            "note": "description par horizon, aucune prédiction revendiquée"}

def cascade_nulls(ctrl, Y, family_names=None, n_null=5, seed=0,
                  nulls=None, exchangeability="undeclared",
                  block_len=None, descriptive_bord=False):
    """Rangs C7/C8 du seuil central et du score maxsep contre nulls.

    Flux nulls générés sur l'axe trié, même scan que le réel.
    iaaft = C8, autres nuls = C7. Anti-bord strict : seuil central
    réel au bord => rangs et seuil masqués (sauf descriptif étiqueté).
    Rang du seuil : contre les seuils nulls évaluables anti-bord ;
    rang du score : contre tous les scores nulls valides. Aucun
    verdict, sélection multiple non corrigée, p de résolution
    1/(n_null+1). Graine dérivée séparée : les flux RNG historiques
    (ancres, garde m, bootstrap) ne sont pas déplacés.
    """
    kinds = parse_nulls_cascade(nulls, exchangeability=exchangeability)
    c = np.asarray(ctrl, dtype=float).ravel()
    y = np.asarray(Y, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    order = np.argsort(c, kind="stable")
    c, y = c[order], y[order]
    n = len(c)
    longueur = (longueur_bloc_defaut(n) if block_len is None
                else int(block_len))
    if "blocs" in kinds and not 1 <= longueur < n:
        raise ValueError(
            "longueur de bloc : 1 <= --block-len < n requis "
            "(%r, n=%d)" % (block_len, n))
    provenance = {
        "nulls": list(kinds),
        "nulls_defaut_sur": list(NULLS_CASCADE_DEFAUT),
        "permutation": ("explicite seulement, --exchangeability iid "
                        "déclaré" if "permutation" in kinds else
                        "absente de la sélection"),
        "echangeabilite_declaree": exchangeability,
        "echangeabilite_verifiee_empiriquement": False,
        "n_null_par_nul": int(n_null),
        "p_resolution": (1.0 / (int(n_null) + 1)
                         if int(n_null) > 0 else None),
        "seed": int(seed),
        "seed_flux_nulls": int(seed) + 7919,
        "familles": list(family_names) if family_names else None,
        "n": int(n), "n_familles": int(y.shape[1]),
        "axe": "contrôle trié croissant stable, flux réordonnés "
               "avec l'axe avant génération",
        "generation": {
            "blanc": "gaussien indépendant par famille, moyenne et "
                     "écart-type de la famille",
            "fbm_h05": "brownien H=0,5 indépendant par famille, "
                       "renormalisé moyenne/écart-type",
            "iaaft": "phases conjointes, marginales exactes et "
                     "spectres par famille gardés (C8)",
            "permutation": "lignes permutées conjointement, lien "
                           "à l'axe cassé (IID déclaré)",
            "blocs": "permutation circulaire par blocs conjointe, "
                     "ordre local intra-bloc gardé",
            "residus": "tendance lisse spline df4 par famille sur "
                       "l'axe normalisé + résidus permutés "
                       "conjointement"},
        "longueur_bloc": (longueur if "blocs" in kinds else None),
        "longueur_bloc_provenance": (
            "déclarée --block-len" if block_len is not None else
            "défaut max(5, round(n^(1/3))), bornée n//2"),
        "anti_bord": "groupe >= max(15, ceil(0,10 n)) des deux "
                     "côtés ; strict, masquage réel sauf descriptif",
        "note": "analyse seulement, aucun verdict de régime, "
                "sélection multiple des seuils non corrigée, "
                "référence 4 et T_log non démontrés"}
    base = {"statut": "NON_EVALUABLE", "provenance": provenance,
            "verdict_regime": None, "prediction": "NON_DEMONTREE"}
    if int(n_null) <= 0 or not kinds:
        base["statut"] = "SANS_TIRAGE"
        base["raison"] = ("--n-null 0 ou --nulls vide : aucun rang "
                          "calculé, jamais simulé")
        return base
    reel = _cascade_scan(c, y)
    if reel is None:
        base["raison"] = "scan central non évaluable (n ou axe)"
        return base
    ab = anti_bord_seuil(n, reel["split_idx"],
                         descriptive_bord=descriptive_bord)
    if not ab["evaluable"] and not descriptive_bord:
        base["statut"] = "BORD_NON_EVALUABLE"
        base["anti_bord"] = ab
        base["seuil_masque"] = "BORD_NON_EVALUABLE"
        base["raison"] = ("seuil central au bord : seuil, score et "
                          "rangs masqués, aucune lecture de rang")
        return base
    z = ((c - c.min()) / np.ptp(c) if np.ptp(c) > 0
         else np.arange(n, dtype=float) / max(n - 1, 1))
    rng = np.random.default_rng(int(seed) + 7919)
    par_nul = {}
    for kind in kinds:
        scores, pcts, controles = [], [], []
        n_bord = 0
        for _ in range(int(n_null)):
            y_nul = flux_nul(y, kind, rng, block_len=longueur, z=z)
            r = _cascade_scan(c, y_nul)
            if r is None:
                continue
            scores.append(r["score_maxsep_cohen"])
            if anti_bord_seuil(n, r["split_idx"])["evaluable"]:
                pcts.append(r["threshold_pct"])
                controles.append(r["threshold_control"])
            else:
                n_bord += 1
        rang_score = _rang_contre_nul(reel["score_maxsep_cohen"],
                                      scores)
        rang_score["p_empirique_sup"] = (
            float((1 + sum(1 for v in scores
                           if v >= reel["score_maxsep_cohen"]))
                  / (1 + len(scores))) if scores else None)
        par_nul[kind] = {
            "classe": "C8" if kind == "iaaft" else "C7",
            "n_tirages": int(n_null),
            "n_valides": len(scores),
            "n_seuils_nulls_bord": int(n_bord),
            "score_maxsep_cohen": rang_score,
            "seuil_central_pct": _rang_contre_nul(
                reel["threshold_pct"], pcts),
            "seuil_central_controle_mediane_nulls": (
                float(np.median(controles)) if controles else None)}
    out = {"statut": ("DESCRIPTIF_BORD" if not ab["evaluable"]
                      else "LECTURE"),
           "seuil_central_reel": {
               "threshold_control": reel["threshold_control"],
               "threshold_pct": reel["threshold_pct"],
               "score_maxsep_cohen": reel["score_maxsep_cohen"],
               "cohen_d_par_famille": reel["cohen_d_par_famille"]},
           "anti_bord": ab,
           "par_nul": par_nul,
           "provenance": provenance,
           "verdict_regime": None, "prediction": "NON_DEMONTREE",
           "note": "rang du score et du seuil contre chaque nul, "
                   "jamais moyennés entre nuls ni entre classes"}
    if not ab["evaluable"]:
        out["etiquette"] = "DESCRIPTIF_BORD"
    return out

def cascade_integration(header, mat, control=None, column=None, seed=0,
                       n_boot=200, n_null=5, horizons=(1, 3, 6, 12),
                       telemetry_path=None, requested_workers=None,
                       descriptive_bord=False, declared_families=None,
                       nulls=None, exchangeability="undeclared",
                       block_len=None):
    """Lecture v6.2 sous qualification, garde m et références C7/C8.

    nulls=None : défaut sûr iaaft,blanc,fbm_h05 sans permutation.
    La sélection gouverne ancres, garde m et rangs cascade ; la
    permutation brute exige exchangeability="iid" déclaré.
    """
    kinds = parse_nulls_cascade(nulls, exchangeability=exchangeability)
    if int(n_null) < 0:
        raise ValueError("cascade : n_null >= 0")
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    events = [{"event": "v62_start", "version": VERSION}]
    if control is not None:
        col = control
        agg = familles_agreger(header, mat, control,
                                  declared=declared_families)
        ctrl, Y = agg["control_values"], agg["Y"]
        x = mat[:, header.index(control)]
    else:
        idx = header.index(column) if column else (
            1 if len(header) > 1 and header[0] in ("step", "index", "t") else 0)
        col = header[idx]
        x = mat[:, idx]
        ctrl = np.arange(len(x), dtype=float)
        Y = x[:, None]
        agg = {"family_names": [col], "n_families": 1}
    qualif = qualification(header, mat, column=col)
    out = {"version": VERSION, "qualification": qualif,
           "colonne": col, "controle": control,
           "worker_budget": cascade_worker_budget(
               requested=requested_workers, n_tasks=max(1, int(n_boot)),
               payload_bytes=int(mat.nbytes)),
           "verdict_regime": None}
    if not qualif.get("qualifie"):
        out["note"] = "non qualifié : instruments v6.2 non calculés"
        out["telemetry"] = cascade_telemetry(events, telemetry_path)
        return out
    out["familles_audit"] = (
        familles_obligatoires(header, control, declared_families)
        if control is not None else
        {"statut": "MONO_COLONNE", "familles_obligatoires": True})
    if (control is not None
            and not out["familles_audit"]["derives_regroupes"]
            and not descriptive_bord):
        out["statut"] = "FAMILLES_NON_REGROUPEES_REFUS"
        out["note"] = ("flux dérivés connus non regroupés : refus strict, "
                       "regrouper ou demander explicitement la lecture "
                       "descriptive étiquetée")
        out["telemetry"] = cascade_telemetry(events, telemetry_path)
        return out
    if control is not None and not out["familles_audit"]["derives_regroupes"]:
        out["etiquette_familles"] = "DESCRIPTIF_DERIVES_NON_REGROUPES"
    # Garde m + C7/C8 avant toute alerte seuil 4.
    # Garde m : seuls blanc/iaaft sont requis et calculés, dans
    # l'ordre historique ; une sélection sans l'un des deux laisse
    # l'alerte REFUSEE_SANS_C7, nommée, jamais complétée en silence.
    garde_kinds = tuple(k for k in ("blanc", "iaaft") if k in kinds)
    out["garde_m_et_alerte_seuil4"] = alerte_seuil4_gardee(
        x=x, n_null=int(n_null) if garde_kinds else 0,
        seed=int(seed), nulls=garde_kinds, block_len=block_len)
    out["ancres_c1_c8"] = ancres_c1_c8(
        x, n_null=int(n_null), seed=int(seed), nulls=kinds,
        block_len=block_len)
    out["cascade_nulls"] = cascade_nulls(
        ctrl, Y, family_names=agg.get("family_names"),
        n_null=int(n_null), seed=int(seed), nulls=kinds,
        exchangeability=exchangeability, block_len=block_len,
        descriptive_bord=descriptive_bord)
    out["cascade_5_seuils"] = cascade_seuils(
        ctrl, Y, descriptive_bord=descriptive_bord)
    out["grille_raffinee_centree"] = grille_raffinee(
        ctrl, Y, descriptive_bord=descriptive_bord)
    out["bootstrap_ci_seuil"] = cascade_bootstrap_ci(
        ctrl, Y, n_boot=int(n_boot), seed=int(seed),
        descriptive_bord=descriptive_bord)
    out["walk_forward"] = cascade_walk_forward(ctrl, Y)
    out["dual_zscore"] = cascade_dual_zscore(header, mat, col)\
        if control is not None else {
            "diagnostic": "dual_zscore", "statut": "SANS_CONTROLE_NOMME"}
    serie_flux = Y.mean(axis=1)
    out["csd_redondance"] = cascade_csd_redundancy(serie_flux, Y)
    out["estimateurs_temoins"] = cascade_witness_estimators(serie_flux)
    out["horizons_L1_L7"] = cascade_horizons(serie_flux, ctrl, Y, horizons)
    out["familles"] = agg.get("family_names")
    events.append({"event": "v62_done", "qualifie": True})
    out["telemetry"] = cascade_telemetry(events, telemetry_path)
    out["note"] = ("analyse seulement, cascade lecture pas verdict, "
                   "prédiction non démontrée, référence 4 non démontrée")
    return out

def route_cascade(argv=None):
    """Route canonique --cascade, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Intégration v6.2 sous qualification, garde m, C7/C8")
    ap.add_argument("--input", required=True)
    ap.add_argument("--control")
    ap.add_argument("--column")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n-boot", type=int, default=200)
    ap.add_argument("--n-null", type=int, default=5)
    ap.add_argument("--nulls", default="iaaft,blanc,fbm_h05",
                    help="nuls cascade séparés par virgules : blanc,"
                         "permutation,fbm_h05 (alias fbm),iaaft,blocs,"
                         "residus ; défaut sûr sans permutation, "
                         "permutation seulement avec "
                         "--exchangeability iid")
    ap.add_argument("--exchangeability", default="undeclared",
                    choices=["undeclared", "iid"])
    ap.add_argument("--block-len", type=int,
                    help="longueur des blocs circulaires (nul blocs) ; "
                         "défaut max(5, round(n^(1/3)))")
    ap.add_argument("--horizons", default="1,3,6,12")
    ap.add_argument("--telemetry")
    ap.add_argument("--workers", type=int)
    ap.add_argument("--families-json")
    ap.add_argument("--descriptive-bord", action="store_true",
                    help="lecture descriptive étiquetée des seuils au bord")
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    horizons = tuple(int(v) for v in q.horizons.split(",") if v.strip())
    try:
        out = cascade_integration(
            header, mat, control=q.control, column=q.column,
            seed=q.seed, n_boot=q.n_boot, n_null=q.n_null,
            horizons=horizons, telemetry_path=q.telemetry,
            requested_workers=q.workers,
            descriptive_bord=q.descriptive_bord,
            declared_families=(json.loads(q.families_json)
                               if q.families_json else None),
            nulls=q.nulls, exchangeability=q.exchangeability,
            block_len=q.block_len)
    except ValueError as exc:
        ap.error(str(exc))
    out["source"] = q.input
    emettre(out, q.output)
    return 0 if out["qualification"].get("qualifie") else 2

def cascade_autotest():
    """Autotest logiciel cascade, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    n = 240
    ctrl = np.linspace(0.0, 10.0, n)
    y = np.where(ctrl < 5.0, rng.normal(0, 0.3, n),
                 rng.normal(2.0, 0.3, n))[:, None]
    header, mat = ["ctrl", "flux"], np.column_stack([ctrl, y[:, 0]])
    out = cascade_integration(header, mat, control="ctrl", seed=3,
                             n_boot=30, n_null=2)
    temoins = out.get("estimateurs_temoins", {})
    cn = out.get("cascade_nulls", {})
    try:
        cascade_nulls(ctrl, y, n_null=2, nulls="permutation")
        perm_sans_iid_refusee = False
    except ValueError:
        perm_sans_iid_refusee = True
    blocs_residus = cascade_nulls(
        ctrl, y, n_null=3, seed=3, nulls="blocs,residus,fbm")
    bord_ctrl = np.linspace(0.0, 10.0, n)
    bord_y = np.where(bord_ctrl < 0.3, rng.normal(0, 0.3, n),
                      rng.normal(2.0, 0.3, n))[:, None]
    bord = cascade_nulls(bord_ctrl, bord_y, n_null=3, seed=3,
                         nulls="iaaft")
    tests = {
        "qualifie": out["qualification"].get("qualifie") is True,
        "cascade_5_zones": len(out["cascade_5_seuils"].get("zones", [])) == 5,
        "bootstrap_ic": out["bootstrap_ci_seuil"].get("threshold_pct") is not None,
        "walk_forward": bool(out["walk_forward"].get("folds")),
        "dual_zscore": "flux" in out["dual_zscore"].get("flux", {}),
        "csd": out["csd_redondance"].get("statut") == "OK",
        "temoins_reels": all(temoins.get(k) is not None for k in (
            "DANCo_temoin_m4", "HomologieH0_temoin_m3",
            "KolmogorovLZ_temoin", "MF_DFA_delta_alpha_temoin")),
        "horizons_non_demontre": out["horizons_L1_L7"]["prediction"] == "NON_DEMONTREE",
        "poids_non_actifs": "DORMANT" in out["horizons_L1_L7"]["poids_domaine"]["statut"],
        "pas_de_verdict": out["verdict_regime"] is None,
        "worker_budget": out["worker_budget"]["chosen"] >= 1,
        "nulls_defaut_sans_permutation": (
            cn.get("provenance", {}).get("nulls")
            == ["iaaft", "blanc", "fbm_h05"]
            and set(cn.get("par_nul", {}))
            == {"iaaft", "blanc", "fbm_h05"}),
        "rangs_c7_c8_cascade": (
            cn["par_nul"]["iaaft"]["classe"] == "C8"
            and cn["par_nul"]["blanc"]["classe"] == "C7"
            and cn["par_nul"]["iaaft"]["score_maxsep_cohen"]
            ["percentile_contre_nul"] is not None
            and cn["par_nul"]["iaaft"]["score_maxsep_cohen"]
            ["p_empirique_sup"] is not None),
        "permutation_sans_iid_refusee": perm_sans_iid_refusee,
        "blocs_residus_sans_iid": (
            blocs_residus["statut"] == "LECTURE"
            and set(blocs_residus["par_nul"])
            == {"blocs", "residus", "fbm_h05"}
            and blocs_residus["provenance"]["longueur_bloc"]
            == longueur_bloc_defaut(n)),
        "bord_masque_rangs": (
            bord["statut"] == "BORD_NON_EVALUABLE"
            and "par_nul" not in bord
            and "seuil_central_reel" not in bord),
    }
    return {"all_passed": all(tests.values()), "passed": sum(tests.values()),
            "total": len(tests), "checks": tests,
            "scope": "cascade_logiciel_seulement"}

def mono_diagnostic_reduit(x, ctrl=None, controle=None):
    """Résumé réduit d'une colonne et de son axe, avant les classes."""
    x = np.asarray(x, dtype=float).ravel()
    finite = np.isfinite(x)
    xf = x[finite]
    out = {
        "n": int(len(x)),
        "n_finis": int(np.count_nonzero(finite)),
        "constante": bool(len(xf) and np.ptp(xf) == 0),
        "moyenne": _cascade_fini(np.mean(xf)) if len(xf) else None,
        "mediane": _cascade_fini(np.median(xf)) if len(xf) else None,
        "ecart_type": (_cascade_fini(np.std(xf, ddof=1))
                       if len(xf) > 1 else None),
        "min": _cascade_fini(np.min(xf)) if len(xf) else None,
        "max": _cascade_fini(np.max(xf)) if len(xf) else None,
        "iqr": ([_cascade_fini(np.percentile(xf, 25)),
                 _cascade_fini(np.percentile(xf, 75))]
                if len(xf) else None),
        "lag1_ordre_lignes": None,
        "pente_par_ligne": None,
        "changement_lineaire_total_sur_ecart_type": None,
    }
    if len(xf) > 2 and np.std(xf) > 0:
        # Lag-1 et pente dans l'ordre fourni, sans prétendre un temps.
        if np.all(finite):
            out["lag1_ordre_lignes"] = _cascade_fini(
                np.corrcoef(x[:-1], x[1:])[0, 1])
            slope = float(np.polyfit(np.arange(len(x), dtype=float), x, 1)[0])
            out["pente_par_ligne"] = _cascade_fini(slope)
            out["changement_lineaire_total_sur_ecart_type"] =\
                _cascade_fini(slope * (len(x) - 1) / np.std(x))
    if ctrl is not None:
        c = np.asarray(ctrl, dtype=float).ravel()
        cf = c[np.isfinite(c)]
        out["axe"] = {
            "controle": controle,
            "n": int(len(c)),
            "n_finis": int(np.count_nonzero(np.isfinite(c))),
            "constant": bool(len(cf) and np.ptp(cf) == 0),
            "min": _cascade_fini(np.min(cf)) if len(cf) else None,
            "max": _cascade_fini(np.max(cf)) if len(cf) else None,
            "monotone_croissant": bool(len(c) > 1 and np.all(np.diff(c) >= 0)),
            "monotone_decroissant": bool(len(c) > 1 and np.all(np.diff(c) <= 0)),
            "fraction_valeurs_uniques": (
                _cascade_fini(len(np.unique(cf)) / len(cf))
                if len(cf) else None),
        }
    out["note"] = ("diagnostic réduit descriptif ; l'ordre des lignes "
                   "n'est un temps que si l'appelant le déclare ailleurs")
    return out

def _mono_lecture_reduite(cascade, bootstrap, ancres, garde):
    """Lecture courte à côté du détail complet, sans nouveau verdict."""
    zones = []
    central = None
    if isinstance(cascade, dict):
        for z in cascade.get("zones", []):
            seuil = z.get("seuil") or {}
            zones.append({
                "zone": z.get("zone"),
                "seuil_controle": seuil.get("threshold_control"),
                "seuil_pct": seuil.get("threshold_pct"),
                "score_maxsep_cohen": seuil.get("score_maxsep_cohen"),
                "cohen_d_colonne": (
                    seuil.get("cohen_d_par_famille", [None])[0]
                    if seuil.get("cohen_d_par_famille") else None),
            })
            if z.get("zone") == "central":
                central = zones[-1]
    boot_pct = (bootstrap.get("threshold_pct")
                if isinstance(bootstrap, dict) else None)
    return {
        "seuil_central": central,
        "cascade_5_zones": zones,
        "bootstrap_seuil_pct": boot_pct,
        "vecteur_tension_c1_c8": (
            ancres.get("vecteur_tension_c1_c8")
            if isinstance(ancres, dict) else None),
        "alerte_seuil4_statut": (
            garde.get("statut") if isinstance(garde, dict) else None),
        "verdict_regime": None,
        "note": ("cascade individuelle = lecture de chaîne causale "
                 "possible, pas verdict ; seuils successifs possibles, "
                 "aucun consensus exigé"),
    }

def _mono_une_colonne(header, mat, column, ctrl, controle,
                         seed=0, n_boot=200, n_null=0,
                         descriptive_bord=False):
    """Une colonne : qualification, diagnostic réduit, instruments."""
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    x = mat[:, header.index(column)]
    ctrl = np.asarray(ctrl, dtype=float).ravel()
    # Qualification d'abord, avant tout instrument de cette colonne.
    qualif = qualification(header, mat, column=column)
    out = {
        "colonne": column,
        "controle": controle,
        "qualification": qualif,
        "diagnostic_reduit": mono_diagnostic_reduit(
            x, ctrl=ctrl, controle=controle),
        "ancres_c1_c8": None,
        "cascade_individuelle_5_seuils": None,
        "grille_raffinee_centree": None,
        "bootstrap_ci_seuil": None,
        "garde_m_et_alerte_seuil4": None,
        "lecture_reduite": None,
        "verdict_regime": None,
        "prediction": "NON_DEMONTREE",
        "conclusion_clinique": None,
    }
    if not qualif.get("qualifie"):
        out["note"] = "non qualifié : instruments mono-feature non calculés"
        return out
    if out["diagnostic_reduit"]["constante"]:
        non_eval = {"statut": "NON_EVALUABLE",
                    "raison": "colonne constante : aucune variation à lire"}
        out["ancres_c1_c8"] = dict(non_eval)
        out["cascade_individuelle_5_seuils"] = dict(non_eval)
        out["bootstrap_ci_seuil"] = dict(non_eval)
        out["garde_m_et_alerte_seuil4"] = dict(non_eval)
        out["lecture_reduite"] = _mono_lecture_reduite(
            non_eval, non_eval, non_eval, non_eval)
        out["note"] = "colonne constante : lecture réduite seulement"
        return out
    # Garde m et ancres de la seule colonne ; C7/C8 si n_null > 0.
    out["garde_m_et_alerte_seuil4"] = alerte_seuil4_gardee(
        x=x, n_null=int(n_null), seed=int(seed))
    out["ancres_c1_c8"] = ancres_c1_c8(
        x, n_null=int(n_null), seed=int(seed))
    if out["diagnostic_reduit"]["axe"]["constant"]:
        non_eval = {"statut": "NON_EVALUABLE",
                    "raison": "contrôle constant : aucun axe de seuil"}
        out["cascade_individuelle_5_seuils"] = dict(non_eval)
        out["bootstrap_ci_seuil"] = dict(non_eval)
    else:
        # Y a une seule colonne : la cascade est individuelle par
        # construction, aucun flux n'est moyenné à un autre.
        out["cascade_individuelle_5_seuils"] = cascade_seuils(
            ctrl, x[:, None], descriptive_bord=descriptive_bord)
        out["grille_raffinee_centree"] = grille_raffinee(
            ctrl, x[:, None], descriptive_bord=descriptive_bord)
        out["bootstrap_ci_seuil"] = cascade_bootstrap_ci(
            ctrl, x[:, None], n_boot=int(n_boot), seed=int(seed),
            descriptive_bord=descriptive_bord)
    out["lecture_reduite"] = _mono_lecture_reduite(
        out["cascade_individuelle_5_seuils"], out["bootstrap_ci_seuil"],
        out["ancres_c1_c8"], out["garde_m_et_alerte_seuil4"])
    out["note"] = ("analyse descriptive d'une colonne ; cascade pas "
                   "verdict, référence 4 et T_log non démontrés, "
                   "aucune conclusion clinique")
    return out

def mono_colonne(header, mat, column=None, control=None,
                    all_columns=False, seed=0, n_boot=200, n_null=0,
                    descriptive_bord=False):
    """Mode mono-feature : diagnostic réduit + 1 colonne choisie.

    control=None : axe = ordre des lignes (0..n-1), déclaré comme
    tel. all_columns=True : chaque colonne hors contrôle est lue
    une par une, résultats côte à côte, jamais moyennés.
    """
    header = list(header)
    mat = np.asarray(mat, dtype=float)
    if mat.ndim != 2 or mat.shape[1] != len(header):
        raise ValueError("mono-feature : matrice 2D alignée sur l'en-tête")
    if len(set(header)) != len(header):
        raise ValueError("mono-feature : noms de colonnes dupliqués, "
                         "choix ambigu refusé")
    if control is not None and control not in header:
        raise ValueError("mono-feature : contrôle inconnu %r" % (control,))
    if column is not None and column not in header:
        raise ValueError("mono-feature : colonne inconnue %r" % (column,))
    if column is not None and control is not None and column == control:
        raise ValueError("mono-feature : la colonne lue ne peut pas "
                         "être son propre contrôle")
    if int(n_boot) < 0 or int(n_null) < 0:
        raise ValueError("mono-feature : n_boot et n_null >= 0")
    candidates = [name for name in header if name != control]
    if not candidates:
        raise ValueError("mono-feature : aucune colonne hors contrôle")
    if column is None:
        column = next(
            (name for name in candidates
             if name not in ("step", "index", "t")),
            candidates[0])
    if control is not None:
        ctrl = mat[:, header.index(control)]
        controle = {"nom": control, "type": "colonne_controle",
                    "interpretation": ("axe fourni par l'appelant ; le "
                                       "contrôle n'est pas parmi les "
                                       "colonnes analysées")}
    else:
        ctrl = np.arange(mat.shape[0], dtype=float)
        controle = {"nom": "ordre_lignes", "type": "ordre_lignes",
                    "interpretation": ("position dans le fichier, pas "
                                       "un temps déclaré")}
    # Graines décalées par position : reproductible, tirages distincts
    # par colonne dans la comparaison.
    results = {}
    names = candidates if all_columns else [column]
    for name in names:
        results[name] = _mono_une_colonne(
            header, mat, name, ctrl, controle["nom"],
            seed=int(seed) + header.index(name),
            n_boot=int(n_boot), n_null=int(n_null),
            descriptive_bord=descriptive_bord)
    comparaison = None
    if all_columns:
        comparaison = {
            "statut": "COLONNES_UNE_PAR_UNE",
            "colonnes": list(names),
            "resultats_par_colonne": results,
            "aucune_moyenne_entre_colonnes": True,
            "aucun_classement_global": True,
            "note": ("cascades individuelles côte à côte ; comparer "
                     "les seuils et intervalles, ne pas moyenner les "
                     "colonnes ni exiger un consensus"),
        }
    return {
        "version": VERSION,
        "mode": "mono_feature",
        "diagnostic": "reduit_une_colonne_a_la_fois",
        "controle": controle,
        "colonne_principale": column,
        "resultat_principal": results[column],
        "comparaison_toutes_colonnes": comparaison,
        "familles_audit": familles_obligatoires(
            header, control, None) if control else {
            "statut": "MONO_COLONNE_SANS_CONTROLE"},
        "etiquette_derives": ("colonnes dérivées connues lues une par "
                              "une en mono-feature, non indépendantes, "
                              "jamais moyennées"),
        "parametres": {"seed": int(seed), "n_boot": int(n_boot),
                       "descriptive_bord": bool(descriptive_bord),
                       "n_null_par_nul": int(n_null),
                       "rangs_c7_c8": bool(int(n_null) > 0)},
        "aucune_moyenne_entre_colonnes": True,
        "verdict_regime": None,
        "prediction": "NON_DEMONTREE",
        "conclusion_clinique": None,
        "note": ("qualification d'abord ; garde m avant alerte "
                 "seuil 4 ; C7 référence C1-C4, C8 IAAFT référence "
                 "C5/C6 si n_null > 0 ; analyse seulement"),
    }

def route_mono(argv=None):
    """Route canonique --mono, contrat en gouvernance."""
    ap = argparse.ArgumentParser(
        description="Mono-feature : diagnostic réduit + 1 colonne, "
                    "cascade individuelle, comparaison sans moyenne")
    ap.add_argument("--input", required=True)
    ap.add_argument("--column",
                    help="colonne lue (défaut : première hors contrôle/index)")
    ap.add_argument("--control",
                    help="colonne axe ; défaut : ordre des lignes déclaré")
    ap.add_argument("--all-columns", action="store_true",
                    help="lire aussi chaque colonne hors contrôle, "
                         "une par une, jamais moyennées")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n-boot", type=int, default=200)
    ap.add_argument("--n-null", type=int, default=0,
                    help="tirages par nul C7/C8 et garde m ; 0 = sans rang")
    ap.add_argument("--descriptive-bord", action="store_true")
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    header, mat = charger_tableau(q.input)
    try:
        out = mono_colonne(
            header, mat, column=q.column, control=q.control,
            all_columns=q.all_columns, seed=q.seed,
            n_boot=q.n_boot, n_null=q.n_null,
            descriptive_bord=q.descriptive_bord)
    except ValueError as exc:
        ap.error(str(exc))
    out["source"] = q.input
    out["provenance"] = ("fichier fourni par l'appelant ; nature des "
                         "lignes et de l'axe à déclarer par l'appelant, "
                         "aucune donnée embarquée")
    emettre(out, q.output)
    principal = out["resultat_principal"]
    return 0 if principal["qualification"].get("qualifie") else 2

def mono_autotest():
    """Autotest logiciel mono, aucun verdict scientifique."""
    rng = np.random.default_rng(20261227)
    n = 240
    ctrl = np.linspace(0.0, 10.0, n)
    flux = np.where(ctrl < 5.0, rng.normal(0.0, 0.3, n),
                    rng.normal(2.0, 0.3, n))
    flux_inv = np.where(ctrl < 5.0, rng.normal(2.0, 0.3, n),
                        rng.normal(0.0, 0.3, n))
    header = ["ctrl", "flux", "flux_inv", "constante"]
    mat = np.column_stack([ctrl, flux, flux_inv, np.ones(n)])
    out = mono_colonne(header, mat, column="flux", control="ctrl",
                          all_columns=True, seed=3, n_boot=30, n_null=0)
    principal = out["resultat_principal"]
    par_colonne = out["comparaison_toutes_colonnes"]["resultats_par_colonne"]
    central = principal["lecture_reduite"]["seuil_central"] or {}
    central_inv = (par_colonne["flux_inv"]["lecture_reduite"]
                   ["seuil_central"] or {})
    sans_controle = mono_colonne(
        header, mat, column="flux", seed=3, n_boot=10, n_null=0)
    court = mono_colonne(
        header, mat[:10], column="flux", control="ctrl",
        seed=3, n_boot=10, n_null=0)
    try:
        mono_colonne(header, mat, column="ctrl", control="ctrl")
        propre_controle_refuse = False
    except ValueError:
        propre_controle_refuse = True
    tests = {
        "qualification_dabord": principal["qualification"].get("qualifie") is True,
        "diagnostic_reduit": principal["diagnostic_reduit"]["n"] == n
        and principal["diagnostic_reduit"]["axe"]["controle"] == "ctrl",
        "cascade_individuelle_5_zones": len(
            principal["cascade_individuelle_5_seuils"].get("zones", [])) == 5,
        "seuil_central_proche_milieu": central.get("seuil_pct") is not None
        and 35.0 <= central["seuil_pct"] <= 65.0,
        "bootstrap_ci": principal["bootstrap_ci_seuil"].get(
            "threshold_pct") is not None,
        "ancres_c1_c8": list(principal["ancres_c1_c8"]["classes"])
        == [f"C{i}" for i in range(1, 9)],
        "garde_m_presente": principal["garde_m_et_alerte_seuil4"].get(
            "statut") is not None,
        "toutes_colonnes_une_par_une": list(par_colonne)
        == ["flux", "flux_inv", "constante"]
        and out["aucune_moyenne_entre_colonnes"] is True,
        "signes_individuels_opposes": (
            (central.get("cohen_d_colonne") or 0) > 0
            and (central_inv.get("cohen_d_colonne") or 0) < 0),
        "constante_non_evaluable": par_colonne["constante"][
            "cascade_individuelle_5_seuils"].get("statut")
        == "NON_EVALUABLE",
        "sans_controle_ordre_lignes": sans_controle["controle"]["nom"]
        == "ordre_lignes"
        and sans_controle["resultat_principal"][
            "cascade_individuelle_5_seuils"].get("statut") == "LECTURE",
        "court_non_qualifie_sans_instruments": not court[
            "resultat_principal"]["qualification"].get("qualifie")
        and court["resultat_principal"]["ancres_c1_c8"] is None,
        "propre_controle_refuse": propre_controle_refuse,
        "pas_de_verdict": out["verdict_regime"] is None
        and out["prediction"] == "NON_DEMONTREE"
        and out["conclusion_clinique"] is None,
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests,
            "scope": "mono_feature_logiciel_seulement"}
