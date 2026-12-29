# Estimateurs des champs C2-C6 — formules des champs de batterie, registre par groupe.

def higuchi_fd(x: np.ndarray, k_max: Optional[int] = None) -> Optional[float]:
    """Dimension fractale de Higuchi (HFD), plage typique [1, 2]."""
    z = _zscore(x)
    n = len(z)
    if n < 20:
        return None
    km = k_max if k_max is not None else max(4, min(16, n // 8))
    lk = []
    ks = []
    for k in range(1, km + 1):
        lm = []
        for m in range(k):
            idx = np.arange(m, n, k)
            if len(idx) < 2:
                continue
            diff = np.abs(np.diff(z[idx]))
            norm = (n - 1.0) / ((len(idx) - 1.0) * k * k)
            lm.append(float(np.sum(diff) * norm))
        if lm:
            val = float(np.mean(lm))
            if val > 0 and math.isfinite(val):
                lk.append(math.log(val))
                ks.append(math.log(1.0 / k))
    if len(ks) < 3:
        return None
    return _fini_ou_none(np.polyfit(ks, lk, 1)[0])

def katz_fd(x: np.ndarray) -> Optional[float]:
    """Dimension fractale de Katz CORRIGÉE planaire (dt=1, amplitude standardisée, v1)."""
    n = len(x)
    if n < 10:
        return None
    z = _zscore(x)
    dy = np.diff(z)
    L = float(np.sum(np.sqrt(1.0 + dy * dy)))
    if L <= 0:
        return None
    dx = np.arange(n, dtype=float)
    d = float(np.max(np.sqrt(dx * dx + (z - z[0]) ** 2)))
    if d <= 0:
        return None
    a = L / (n - 1.0)
    if a <= 0:
        return None
    denom = math.log10(d / a)
    if abs(denom) <= 1e-12:
        return None
    return _fini_ou_none(math.log10(L / a) / denom)

def petrosian_fd(x: np.ndarray) -> Optional[float]:
    """Dimension fractale de Petrosian (changements de signe de la dérivée)."""
    n = len(x)
    if n < 10:
        return None
    dy = np.diff(x)
    signs = np.sign(dy)
    signs = signs[signs != 0]
    if len(signs) < 2:
        return 1.0
    n_delta = int(np.sum(signs[1:] != signs[:-1]))
    denom = math.log10(n) + math.log10(n / (n + 0.4 * n_delta))
    if abs(denom) <= 1e-12:
        return None
    return _fini_ou_none(math.log10(n) / denom)

def sevcik_fd(x: np.ndarray) -> Optional[float]:
    """Dimension fractale de Sevcik (approximation Hausdorff pour courbes)."""
    n = len(x)
    if n < 10:
        return None
    yn = _etendue_unite_resolue(x, 10)
    if yn is None:
        return None
    dx = 1.0 / (n - 1.0)
    L = float(np.sum(np.sqrt(dx * dx + np.diff(yn) ** 2)))
    if L <= 0:
        return None
    return _fini_ou_none(1.0 + math.log(L) / math.log(2.0 * (n - 1.0)))

def box_counting_fd(x: np.ndarray, n_scales: int = 8) -> Optional[float]:
    """Dimension de Minkowski (box-counting) sur la courbe normalisée [0, 1]^2."""
    n = len(x)
    if n < 20:
        return None
    yn = _etendue_unite_resolue(x, 20)
    if yn is None:
        return None
    tn = np.linspace(0.0, 1.0, n)
    scales = np.unique(np.geomspace(4, max(8, n // 4), n_scales).astype(int))
    lns, lnc = [], []
    for s in scales:
        ix = np.clip((tn * s).astype(int), 0, s - 1)
        iy = np.clip((yn * s).astype(int), 0, s - 1)
        cnt = len(set(zip(ix.tolist(), iy.tolist())))
        if cnt > 0:
            lns.append(math.log(s))
            lnc.append(math.log(cnt))
    if len(lns) < 3:
        return None
    return _fini_ou_none(np.polyfit(lns, lnc, 1)[0])

def dfa_alpha(
    x: np.ndarray, min_win: int = 4, max_win: Optional[int] = None
) -> Optional[float]:
    """Exposant DFA d'ordre 1 sur la série intégrée et centrée."""
    n = len(x)
    if n < 32:
        return None
    mw = max_win if max_win is not None else max(min_win + 4, n // 4)
    if mw <= min_win:
        return None
    u = _etendue_unite_resolue(x, 32)
    if u is None:
        return None
    y = np.cumsum(u - float(np.mean(u)))
    wins = np.unique(np.geomspace(min_win, mw, 12).astype(int))
    wins = wins[wins >= 4]
    if len(wins) < 3:
        return None
    lw, lf = [], []
    for w in wins:
        n_seg = n // w
        if n_seg < 2:
            continue
        t = np.arange(w, dtype=float)
        t_c = t - t.mean()
        denom = float(np.sum(t_c * t_c))
        seg_vars = []
        for s in range(n_seg):
            seg = y[s * w : (s + 1) * w]
            seg_c = seg - seg.mean()
            slope = float(np.sum(t_c * seg_c)) / denom
            resid = seg_c - slope * t_c
            seg_vars.append(float(np.mean(resid * resid)))
        f = math.sqrt(float(np.mean(seg_vars)))
        if f > 0 and math.isfinite(f):
            lw.append(math.log(w))
            lf.append(math.log(f))
    if len(lw) < 3:
        return None
    return _fini_ou_none(np.polyfit(lw, lf, 1)[0])

def dfa_dimension(x: np.ndarray) -> Optional[float]:
    """Dimension DFA CORRIGÉE fGn/fBm (v1) :
    - alpha <= 1 (bruit fractionnaire fGn) -> H = alpha, d = 2 - H
    - alpha > 1  (mouvement brownien fractionnaire fBm) -> H = alpha - 1, d = 2 - H = 3 - alpha
    """
    a = dfa_alpha(x)
    if a is None:
        return None
    h = a if a <= 1.0 else (a - 1.0)
    h = max(0.01, min(0.99, h))
    return _fini_ou_none(2.0 - h)

def permutation_entropy(
    x: np.ndarray, order: int = 3, delay: int = 1
) -> Optional[float]:
    """Entropie permutée normalisée dans [0, 1] (témoin séquentiel)."""
    n = len(x)
    if n < order * delay + 5:
        return None
    m = order
    idx = (
        np.arange(n - (m - 1) * delay)[:, None] + np.arange(m)[None, :] * delay
    )
    perms = np.argsort(x[idx], axis=1)
    weights = np.array([m**i for i in range(m)], dtype=np.int64)
    codes = perms @ weights
    _, counts = np.unique(codes, return_counts=True)
    p = counts / counts.sum()
    pe = -float(np.sum(p * np.log(p)))
    pe_norm = pe / math.log(math.factorial(m))
    return _fini_ou_none(np.clip(pe_norm, 0.0, 1.0))

def _d2_distances(
    mat: np.ndarray, starts: np.ndarray, theiler: int, cap: int = 600
) -> Tuple[Optional[np.ndarray], int]:
    """Distances euclidiennes du nuage plongé."""
    n = len(mat)
    if n > cap:
        idx = np.linspace(0, n - 1, cap).astype(int)
        mat = mat[idx]
        starts = starts[idx]
    if len(mat) < 24:
        return None, 0
    d_all = pdist(mat, metric="euclidean")
    # Masque d'exclusion de Theiler sur les indices de départ
    s_i, s_j = np.triu_indices(len(starts), k=1)
    mask = np.abs(starts[s_j] - starts[s_i]) > int(theiler)
    d = d_all[mask]
    d = d[d > 1e-12]
    if d.size < 200:
        return None, int(d.size)
    return d, int(d.size)

def _stable_window_median(
    loc: np.ndarray, tol: float = 0.15, min_len: int = 4
) -> Optional[float]:
    """Médiane de fenêtre stable des pentes D2."""
    best: Optional[Tuple[int, int]] = None
    L = len(loc)
    for a in range(L):
        for b in range(a + min_len, L + 1):
            w = loc[a:b]
            if (
                np.all(w > 0.2)
                and (float(np.max(w)) - float(np.min(w))) <= tol
            ):
                if best is None or (b - a) > (best[1] - best[0]):
                    best = (a, b)
    if best is None:
        return None
    return float(np.median(loc[best[0] : best[1]]))

def _d2_slope_A2(
    mat: np.ndarray, starts: np.ndarray, theiler: int, cap: int = 600
) -> Tuple[Optional[float], int]:
    """Pente Grassberger-Procaccia variante A2 (réparation clause b sinus de V1.4.1).

    Grille fine de 120 rayons (quantiles [0.0005, 0.30]), pentes locales par
    régression sur largeur log fixe 0.40, plus longue fenêtre stable, AUCUN repli.
    """
    d, npairs = _d2_distances(mat, starts, theiler, cap=cap)
    if d is None:
        return None, npairs
    r_lo, r_hi = np.quantile(d, [0.0005, 0.30])
    if not (r_hi > r_lo > 0):
        return None, npairs
    radii = np.exp(np.linspace(math.log(r_lo), math.log(r_hi), 120))
    cnt, _ = np.histogram(d, bins=np.concatenate(([0.0], radii)))
    C = np.cumsum(cnt) / d.size
    ok = (C > 0) & (C < 1)
    radii, C = radii[ok], C[ok]
    if len(radii) < 15:
        return None, npairs
    lr, lc = np.log(radii), np.log(C)
    width = 0.40
    # Calcul vectorisé des fenêtres locales de largeur log 0.40
    left = np.searchsorted(lr, lr - width * 0.5, side="left")
    right = np.searchsorted(lr, lr + width * 0.5, side="right")
    loc: List[float] = []
    for i in range(len(lr)):
        a, b = int(left[i]), int(right[i])
        if b - a >= 5:
            loc.append(float(np.polyfit(lr[a:b], lc[a:b], 1)[0]))
    if len(loc) < 4:
        return None, npairs
    return _stable_window_median(np.asarray(loc)), npairs

def _d2_slope_regD(
    mat: np.ndarray, starts: np.ndarray, theiler: int, cap: int = 600
) -> Tuple[Optional[float], int]:
    """Témoin D (V1.4.1) : OLS de ln C(r) sur ln r pour C in [0.02, 0.25]."""
    d, npairs = _d2_distances(mat, starts, theiler, cap=cap)
    if d is None:
        return None, npairs
    r_lo, r_hi = np.quantile(d, [0.0005, 0.50])
    if not (r_hi > r_lo > 0):
        return None, npairs
    radii = np.exp(np.linspace(math.log(r_lo), math.log(r_hi), 100))
    cnt, _ = np.histogram(d, bins=np.concatenate(([0.0], radii)))
    C = np.cumsum(cnt) / d.size
    sel = (C >= 0.02) & (C <= 0.25)
    if int(sel.sum()) < 8:
        return None, npairs
    return float(np.polyfit(np.log(radii[sel]), np.log(C[sel]), 1)[0]), npairs

def d2_curve(
    x: np.ndarray,
    tau: Optional[int] = None,
    boundaries: Optional[Sequence[int]] = None,
    cap: int = 600,
    method: str = "A2",
    m_max: int = 14,
) -> Tuple[Dict[int, Optional[float]], int]:
    """Courbe D2(m), m = 2..m_max. method='A2' (défaut V2.0.0) ou 'D' (témoin)."""
    if method not in ("A2", "D"):
        raise ValueError(f"Méthode D2 inconnue : {method!r}")
    slope_fn = _d2_slope_A2 if method == "A2" else _d2_slope_regD
    z = _zscore(x)
    tau_base = ami_tau(z) if tau is None else max(1, int(tau))
    curve: Dict[int, Optional[float]] = {}
    for m in range(2, m_max + 1):
        mat, starts = takens_embedding(z, m, tau_base, boundaries=boundaries)
        if len(mat) < 24:
            curve[m] = None
            continue
        slope, _ = slope_fn(mat, starts, theiler=(m - 1) * tau_base, cap=cap)
        curve[m] = _fini_ou_none(slope)
    return curve, tau_base

def find_plateau(
    curve: Dict[int, Optional[float]],
    tol: float = 0.25,
    min_len: int = 3,
    n_obs: Optional[int] = None,
) -> Tuple[Optional[Tuple[int, float]], List[Dict[str, Any]]]:
    """Détecte le plus long plateau stable (variation <= tol, longueur >= min_len).

    V2.4.0 : lorsque `n_obs` est fourni, applique la borne de fiabilité finie
    d'Eckmann-Ruelle (`d_max = 2 * log10(n_obs)`) et rejette les faux plateaux
    de saturation en haut de courbe (m0 >= 8 et d >= 0.78 * m0).
    """
    d_er_max = (
        (2.0 * math.log10(float(n_obs)))
        if (n_obs is not None and n_obs >= 20)
        else None
    )
    ms = sorted(
        k for k, v in curve.items() if v is not None and math.isfinite(v)
    )
    wins: List[Dict[str, Any]] = []
    best: Optional[Tuple[int, int, float]] = None
    for i in range(len(ms)):
        for j in range(i + min_len, len(ms) + 1):
            sub_m = ms[i:j]
            if sub_m[-1] - sub_m[0] != len(sub_m) - 1:
                break
            vals = [float(curve[m]) for m in sub_m]  # type: ignore[arg-type]
            span = max(vals) - min(vals)
            if span <= tol:
                med = float(np.median(vals))
                if d_er_max is not None and med > d_er_max:
                    continue
                if sub_m[0] >= 8 and med >= 0.78 * sub_m[0]:
                    continue
                wins.append(
                    {
                        "m0": sub_m[0],
                        "m1": sub_m[-1],
                        "len": len(sub_m),
                        "d": med,
                        "span": span,
                    }
                )
                if (
                    best is None
                    or len(sub_m) > best[1]
                    or (len(sub_m) == best[1] and span < best[2])
                ):
                    best = (sub_m[0], len(sub_m), span)
    if best is None:
        return None, wins
    m0 = best[0]
    match = [w for w in wins if w["m0"] == m0 and w["len"] == best[1]][0]
    return (int(m0), float(match["d"])), wins

def correlation_d2(x: np.ndarray, method: str = "A2") -> Optional[float]:
    """Dimension de corrélation scalaire (plateau A2 ou repli None sans invention)."""
    curve, _ = d2_curve(x, cap=400, method=method, m_max=10)
    win, _ = find_plateau(curve, n_obs=len(x))
    return _fini_ou_none(win[1]) if win is not None else None

def information_d1(x: np.ndarray) -> Optional[float]:
    """Dimension d'information D1 via entropie de Shannon multi-échelles."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=4)
    mat, _ = takens_embedding(z, m, tau)
    if len(mat) < 30:
        return None
    eps_list = np.geomspace(0.15, 1.5, 8)
    le, lh = [], []
    for eps in eps_list:
        q = np.floor(mat / eps).astype(np.int64)
        _, counts = np.unique(q, axis=0, return_counts=True)
        p = counts / counts.sum()
        h = -float(np.sum(p * np.log(p)))
        if h > 0 and math.isfinite(h):
            le.append(math.log(eps))
            lh.append(h)
    if len(le) < 3:
        return None
    return _fini_ou_none(-np.polyfit(le, lh, 1)[0])

def visibility_graph_dimension(
    x: np.ndarray, max_points: int = 220
) -> Optional[float]:
    """Dimension estimée à partir de la queue des degrés du graphe de visibilité naturel."""
    n = len(x)
    if n < 20:
        return None
    if n > max_points:
        idx = np.linspace(0, n - 1, max_points).astype(int)
        y = x[idx]
    else:
        y = x
    m = len(y)
    deg = np.zeros(m, dtype=int)
    for i in range(m - 1):
        max_slope = -math.inf
        for j in range(i + 1, m):
            slope = (y[j] - y[i]) / (j - i)
            if slope > max_slope:
                deg[i] += 1
                deg[j] += 1
                max_slope = slope
    pos = deg[deg > 0]
    if len(pos) < 10:
        return None
    vals, cnts = np.unique(pos, return_counts=True)
    if len(vals) < 3:
        return None
    # Pente log-log de la survie CCDF P(K >= k)
    ccdf = np.cumsum(cnts[::-1])[::-1] / cnts.sum()
    ok = ccdf > 0
    if int(ok.sum()) < 3:
        return None
    gamma = -float(np.polyfit(np.log(vals[ok]), np.log(ccdf[ok]), 1)[0])
    return _fini_ou_none(max(0.5, min(10.0, gamma)))

def two_nn_points_detail(P: np.ndarray, trim: float = 0.10) -> Dict[str, Any]:
    """TwoNN: régression historique, qualification conservatrice du support.

    Dans le modèle homogène local, log(mu)=log(r2/r1) est exponentielle de
    taux d; médiane attendue log(2)/d. Une dimension estimée au-delà de 4m
    et médiane < log(2)/(4m) signalent un conflit extrême de modèle/échelle
    avec le nuage dans R^m. Ce n'est ni un percentile, ni une preuve
    d'homogénéité, et les rayons partagent des points. Le facteur 4 est une
    marge de sécurité, pas une saturation: on abstient sans tronquer d.
    """
    P = np.asarray(P, dtype=float)
    n = len(P) if P.ndim else 0
    m = int(P.shape[1]) if P.ndim == 2 else 0
    out = {
        "value": None,
        "raw_regression": None,
        "status": "NON_ESTIMABLE_INPUT",
        "n_points": n,
        "ambient_dimension": m,
        "valid_ratios": 0,
        "retained_ratios": 0,
        "tied_positive_radii": 0,
        "zero_or_unresolved_first_radius": 0,
        "median_log_ratio": None,
        "ambient_conflict_factor": 4.0,
        "median_model_reference_log2_over_4m": (
            math.log(2.0) / (4 * m) if m else None
        ),
        "model_validation": "NOT_ESTABLISHED",
        "interpretation": "descriptive, no independent-neighborhood p-value",
    }
    if (
        P.ndim != 2
        or m < 1
        or n < 20
        or not np.isfinite(P).all()
        or not math.isfinite(trim)
        or not 0 <= trim < 1
    ):
        return out
    with np.errstate(over="ignore", invalid="ignore"):
        scale = float(np.max(np.ptp(P, axis=0)))
    if not math.isfinite(scale) or scale <= 0:
        out["status"] = "NON_ESTIMABLE_COORDINATE_SPAN"
        return out
    # Avoid squared distance overflow/underflow. Keep ordinary native
    # coordinates bitwise, avoiding altered tie-breaking on usual support.
    if scale < 1e-100 or scale > 1e100:
        Q = (P - P[0]) / scale
        radius_floor = 64 * np.finfo(float).eps
    else:
        Q = P
        radius_floor = 64 * np.finfo(float).eps * scale
    out["radius_floor_represented"] = float(radius_floor)
    tree = cKDTree(Q)
    dists, _ = tree.query(Q, k=3)
    r1, r2 = dists[:, 1], dists[:, 2]
    valid_first = (r1 > radius_floor) & np.isfinite(r1) & np.isfinite(r2)
    ok = valid_first & (r2 > r1)
    out["zero_or_unresolved_first_radius"] = int(
        np.count_nonzero(~valid_first)
    )
    out["tied_positive_radii"] = int(
        np.count_nonzero(valid_first & (r2 == r1))
    )
    out["valid_ratios"] = int(ok.sum())
    if int(ok.sum()) < 15:
        out["status"] = "NON_ESTIMABLE_INSUFFICIENT_RATIOS"
        return out
    mu = np.sort(r2[ok] / r1[ok])
    log_mu = np.log(mu)
    n_orig = len(mu)
    n_keep = max(10, int(round((1.0 - trim) * n_orig)))
    F = np.arange(1, n_keep + 1, dtype=float) / float(n_orig + 1)
    x_reg = log_mu[:n_keep]
    y_reg = -np.log(1.0 - F)
    med = float(np.median(log_mu))
    out["retained_ratios"] = n_keep
    out["median_log_ratio"] = _fini_ou_none(med)
    denom = float(np.sum(x_reg * x_reg))
    if not math.isfinite(denom) or denom <= 1e-12:
        out["status"] = "NON_ESTIMABLE_RATIO_CONCENTRATION"
        return out
    d = _fini_ou_none(float(np.sum(x_reg * y_reg)) / denom)
    out["raw_regression"] = d
    if d is None or d <= 0:
        out["status"] = "NON_ESTIMABLE_REGRESSION"
        return out
    if d > 4 * m and med < math.log(2.0) / (4 * m):
        out["status"] = "NON_ESTIMABLE_NEAR_REGULAR_AMBIENT_CONFLICT"
        return out
    out["status"] = "AVAILABLE_POINT"
    out["value"] = d
    return out

def two_nn_points(P: np.ndarray, trim: float = 0.10) -> Optional[float]:
    """TwoNN scalaire: compatibilité de signature, abstention si support incompatible."""
    return two_nn_points_detail(P, trim)["value"]

def two_nn_series(x: np.ndarray) -> Optional[float]:
    """TwoNN sur série plongée (C3)."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=6)
    mat, _ = takens_embedding(z, m, tau)
    return two_nn_points(mat)

def fisher_information_metric(
    x: np.ndarray, bins: int = 16
) -> Optional[float]:
    """Information de Fisher discrète sur la densité empirique (sensibilité transitions)."""
    z = _zscore(x)
    if len(z) < 20:
        return None
    hist, _ = np.histogram(z, bins=bins, density=True)
    p = hist / (hist.sum() if hist.sum() > 0 else 1.0)
    sp = np.sqrt(p)
    fim = 4.0 * float(np.sum(np.diff(sp) ** 2))
    return _fini_ou_none(fim)

def levina_bickel_cloud_detail(P: np.ndarray, k: int = 10) -> Dict[str, Any]:
    """Levina–Bickel natif: rapports réels, support local qualifié.

    Une égalité des rayons donne log(1)=0, jamais 1e-12 artificiel.
    Les voisinages dont la moyenne logarithmique est indistinguable de zéro
    sont écartés; si leur part atteint la moitié des voisinages éligibles,
    la médiane n'est pas estimable. Ce garde numérique ne valide pas
    l'hypothèse de densité locale continue.
    La garde de conflit S47 refuse de qualifier une valeur brute >4m
    corroborée par des rayons quasi équidistants (m = dimension ambiante).
    Critère heuristique de validité du modèle local; ni borne universelle,
    ni plafonnement de valeur, ni mesure de stabilité physique.
    La garde du premier rayon suit l'étendue maximale coordonnée (64 eps),
    indépendamment de l'unité de longueur. En cas d'échelle extrême, on
    recentre et change d'un seul facteur global, sans standardiser les
    variables ni modifier leur rapport d'échelle. Une étendue nulle ou
    irréprésentable dans les données float64 impose l'abstention.
    """
    P = np.asarray(P, dtype=float)
    n = len(P) if P.ndim else 0
    result = {
        "value": None,
        "status": "NON_ESTIMABLE_INPUT",
        "n_points": n,
        "k": int(k),
        "eligible_neighborhoods": 0,
        "positive_log_neighborhoods": 0,
        "degenerate_log_neighborhoods": 0,
        "minimum_eligible": 10,
        "minimum_positive": 5,
        "require_strict_majority": True,
        "log_tolerance_factor_eps": 64,
        "radius_tolerance_factor_eps": 64,
        "max_coordinate_span_raw": None,
        "distance_coordinate_system": None,
        "radius_floor_in_distance_units": None,
    }
    if (
        P.ndim != 2
        or P.shape[1] < 1
        or k < 2
        or n < max(20, k + 3)
        or not np.all(np.isfinite(P))
    ):
        return result
    with np.errstate(over="ignore", invalid="ignore"):
        scale = float(np.max(np.ptp(P, axis=0)))
    result["max_coordinate_span_raw"] = _fini_ou_none(scale)
    if not math.isfinite(scale) or scale <= 0:
        result["status"] = "NON_ESTIMABLE_COORDINATE_SPAN"
        return result
    # Évite les carrés sous-normaux ou non représentables; conserve les
    # coordonnées et les égalités historiques en échelle usuelle.
    if scale < 1e-100 or scale > 1e100:
        Q = (P - P[0]) / scale
        radius_floor = 64 * np.finfo(float).eps
        result["distance_coordinate_system"] = (
            "centered_global_span_normalized"
        )
    else:
        Q = P
        radius_floor = 64 * np.finfo(float).eps * scale
        result["distance_coordinate_system"] = "raw"
    result["radius_floor_in_distance_units"] = float(radius_floor)
    kk = min(k, n - 2)
    tree = cKDTree(Q)
    dists, _ = tree.query(Q, k=kk + 1)
    r = dists[:, 1:]
    rk = r[:, -1:]
    ok = (
        (r[:, 0] > radius_floor)
        & (rk[:, 0] > radius_floor)
        & np.all(np.isfinite(r), axis=1)
    )
    result["eligible_neighborhoods"] = int(ok.sum())
    if int(ok.sum()) < 10:
        result["status"] = "NON_ESTIMABLE_FEW_ELIGIBLE"
        return result
    r_ok = r[ok, :-1]
    rk_ok = rk[ok]
    logs = np.log(rk_ok / r_ok)
    inv_d = np.mean(logs, axis=1)
    tol = (
        64
        * np.finfo(float).eps
        * np.maximum(1.0, np.max(np.abs(logs), axis=1))
    )
    pos = np.isfinite(inv_d) & (inv_d > tol)
    result["positive_log_neighborhoods"] = int(pos.sum())
    result["degenerate_log_neighborhoods"] = int(len(inv_d) - pos.sum())
    if int(pos.sum()) < 5:
        result["status"] = "NON_ESTIMABLE_FEW_POSITIVE"
        return result
    if 2 * int(pos.sum()) <= len(inv_d):
        result["status"] = "NON_ESTIMABLE_MAJORITY_DEGENERATE"
        return result
    raw = _fini_ou_none(float(np.median(1.0 / inv_d[pos])))
    result["raw_dimension_before_model_guard"] = raw
    m = int(P.shape[1])
    med_inv = float(np.median(inv_d[pos]))
    result["ambient_dimension"] = m
    result["median_mean_log_ratio"] = _fini_ou_none(med_inv)
    result["model_conflict_reference"] = 1.0 / (4.0 * m)
    result["model_validation"] = "NOT_ESTABLISHED"
    result["value"] = raw
    if (
        raw is not None
        and raw > 4.0 * m
        and med_inv < result["model_conflict_reference"]
    ):
        result["value"] = None
        result["status"] = "NON_ESTIMABLE_NEAR_EQUIDISTANT_AMBIENT_CONFLICT"
        return result
    result["status"] = (
        "AVAILABLE_POINT" if raw is not None else "NON_ESTIMABLE_NONFINITE"
    )
    return result

def levina_bickel_cloud(P: np.ndarray, k: int = 10) -> Optional[float]:
    """Compatibilité de l'API: estimation native ou None si non estimable."""
    return levina_bickel_cloud_detail(P, k=k)["value"]

def levina_bickel_series(x: np.ndarray, k: int = 10) -> Optional[float]:
    """Levina-Bickel sur série plongée (C5)."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=8)
    mat, _ = takens_embedding(z, m, tau)
    return levina_bickel_cloud(mat, k=k)

def pca95_nuage_detail(mat, variance_threshold=0.95):
    """Compteur PCA de variance brute, sans standardisation par colonne.

    La qualification ne restaure pas des décimales perdues lors de
    l'acquisition ou de l'importation. Le rang est purement numérique.
    L'écart au seuil peut être instable : on affiche ce diagnostic.
    """
    out = {
        "value": None,
        "status": "NON_ESTIMABLE_INPUT",
        "normalization": None,
        "represented_spread": None,
        "max_ulp_relative_to_spread": None,
        "rank_numerical": None,
        "threshold_boundary_sensitive": None,
        "n_points": None,
        "ambient_dimension": None,
        "active_coordinates": None,
        "variance_threshold": None,
        "interpretation": "DESCRIPTIVE_VARIANCE_ONLY",
        "observation_resolution": "NOT_ESTABLISHED",
    }
    try:
        mat = np.asarray(mat, dtype=float)
        vt = float(variance_threshold)
    except (TypeError, ValueError, OverflowError):
        return out
    if not np.isfinite(vt) or not 0 < vt <= 1:
        out["status"] = "INVALID_VARIANCE_THRESHOLD"
        return out
    out["variance_threshold"] = vt
    if mat.ndim == 2:
        out["n_points"], out["ambient_dimension"] = map(int, mat.shape)
    if (
        mat.ndim != 2
        or len(mat) < 10
        or mat.shape[1] < 2
        or not np.isfinite(mat).all()
    ):
        return out
    # A constant column cannot inject fake variance via a rounded mean.
    active = np.any(mat != mat[0], axis=0)
    out["active_coordinates"] = int(active.sum())
    if not np.any(active):
        out["status"] = "NON_ESTIMABLE_CONSTANT_REPRESENTED"
        return out
    with np.errstate(over="ignore", under="ignore", invalid="ignore"):
        delta = mat - mat[0:1]
        spread = float(np.max(np.abs(delta)))
        magnitude = float(np.max(np.abs(mat)))
        # Unlike np.spacing(max_float), nextafter toward zero is finite.
        a = np.abs(mat[:, active])
        ulp = float(np.max(a - np.nextafter(a, 0.0)))
    if np.isfinite(spread) and spread > 0:
        out["represented_spread"] = spread
        out["max_ulp_relative_to_spread"] = float(ulp / spread)
        # Ordinary historical arithmetic (including all routine zscore
        # series): preserve previous exact integer result when safe.
        safe = 1e-3 <= spread <= 1e100 and magnitude <= 1024.0 * spread
        if safe:
            mc = mat - np.mean(mat, axis=0, keepdims=True)
            # Exact constant columns: explicitly enforce no variation only
            # if historical mean subtraction would create numerical noise.
            mc[:, ~active] = 0.0
            out["normalization"] = "RAW_ORDINARY"
        else:
            with np.errstate(over="ignore", under="ignore", invalid="ignore"):
                Q = delta / spread
            mc = Q - np.mean(Q, axis=0, keepdims=True)
            out["normalization"] = "FIRST_ROW_DIFFERENCE_GLOBAL_SCALE"
    elif not np.isfinite(spread) and magnitude > 0 and np.isfinite(magnitude):
        # At least one represented subtraction would overflow. A single
        # scalar division preserves relative weights of representable axes.
        # Very small axes may disappear relative to a dominant extreme;
        # this is a finite numerical support limitation, not reconstruction.
        with np.errstate(over="ignore", under="ignore", invalid="ignore"):
            Q = mat / magnitude
        Q = Q - Q[0:1]
        mc = Q - np.mean(Q, axis=0, keepdims=True)
        out["normalization"] = "GLOBAL_MAX_BEFORE_DIFFERENCE"
    else:
        out["status"] = "NON_ESTIMABLE_SPAN"
        return out
    if not np.isfinite(mc).all():
        out["status"] = "NON_ESTIMABLE_NORMALIZED_COORDINATES"
        return out
    try:
        if out["normalization"] == "RAW_ORDINARY":
            # Preserve historical LAPACK entry point (vectors computed).
            _, s, _ = np.linalg.svd(mc, full_matrices=False)
        else:
            s = np.linalg.svd(mc, full_matrices=False, compute_uv=False)
    except np.linalg.LinAlgError:
        out["status"] = "NON_ESTIMABLE_SVD"
        return out
    if not len(s) or not np.isfinite(s).all() or s[0] <= 0:
        out["status"] = "NON_ESTIMABLE_SPECTRUM"
        return out
    # RAW_ORDINARY is bounded on purpose, so s*s remains safely in range.
    # Nonordinary coordinates are also globally scaled to O(1).
    ev = s * s
    tot = float(ev.sum())
    if not np.isfinite(tot) or tot <= 0:
        out["status"] = "NON_ESTIMABLE_ENERGY"
        return out
    cum = np.cumsum(ev) / tot
    # Correct floating roundoff at threshold=1; never return > len(s).
    cum = np.minimum(cum, 1.0)
    cum[-1] = 1.0
    idx = int(np.searchsorted(cum, vt))
    out["value"] = float(idx + 1)
    out["rank_numerical"] = int(
        np.count_nonzero((s / s[0]) > max(mc.shape) * np.finfo(float).eps)
    )
    if vt < 1:
        out["threshold_boundary_sensitive"] = bool(
            np.min(np.abs(cum - vt))
            <= 128 * np.finfo(float).eps * max(mc.shape)
        )
    else:
        out["threshold_boundary_sensitive"] = True
    out["status"] = "AVAILABLE_DESCRIPTIVE"
    return out

def pca_intrinsic_95(
    P_or_x: np.ndarray, variance_threshold: float = 0.95
) -> Optional[float]:
    """Nombre de composantes PCA expliquant le seuil de variance (brute).

    Préserve la préparation historique des séries; qualifie les nuages
    directement, dont les amplitudes extrêmes et les constantes représentées.
    """
    try:
        arr = np.asarray(P_or_x, dtype=float)
        if arr.ndim == 1:
            if len(arr) < 10 or not np.isfinite(arr).all():
                return None
            z = _zscore(arr)
            m, tau = _choose_embed_params(z, m_target=8)
            mat, _ = takens_embedding(z, m, tau)
        else:
            mat = arr
    except (TypeError, ValueError, OverflowError, FloatingPointError):
        return None
    return pca95_nuage_detail(mat, variance_threshold)["value"]

def local_pca_dimension(
    x: np.ndarray, k: int = 24, n_centers: int = 30
) -> Optional[float]:
    """Dimension locale PCA médiane sur des voisinages de l'espace des phases."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=8)
    mat, _ = takens_embedding(z, m, tau)
    n = len(mat)
    if n < max(40, k + 2):
        return None
    kk = min(k, n - 1)
    tree = cKDTree(mat)
    centers = np.linspace(0, n - 1, min(n_centers, n)).astype(int)
    dims = []
    for c in centers:
        _, idx = tree.query(mat[c], k=kk)
        loc = mat[idx]
        loc = loc - loc.mean(axis=0, keepdims=True)
        _, s, _ = np.linalg.svd(loc, full_matrices=False)
        ev = s * s
        tot = float(ev.sum())
        if tot > 1e-12:
            dims.append(int(np.searchsorted(np.cumsum(ev) / tot, 0.95) + 1))
    return _fini_ou_none(np.median(dims)) if dims else None

def graph_cluster_dimension(
    x: np.ndarray, max_points: int = 180
) -> Optional[float]:
    """Dimension de graphe par croissance de voisinage topologique (cluster-growing)."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=6)
    mat, _ = takens_embedding(z, m, tau)
    if len(mat) < 30:
        return None
    if len(mat) > max_points:
        mat = mat[np.linspace(0, len(mat) - 1, max_points).astype(int)]
    tree = cKDTree(mat)
    dists, _ = tree.query(mat, k=min(8, len(mat) - 1))
    r_ref = float(np.median(dists[:, 1:]) * 1.6)
    if r_ref <= 1e-12:
        return None
    # BFS sur le graphe géométrique à rayon r_ref depuis quelques sources
    from collections import deque

    adj = [tree.query_ball_point(mat[i], r_ref) for i in range(len(mat))]
    sources = np.linspace(0, len(mat) - 1, min(10, len(mat))).astype(int)
    slopes = []
    for s in sources:
        dist = {int(s): 0}
        q = deque([int(s)])
        while q:
            u = q.popleft()
            if dist[u] >= 6:
                continue
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        shells = [sum(1 for d in dist.values() if d <= h) for h in range(1, 6)]
        hs = [h for h, c in zip(range(1, 6), shells) if c > 1]
        cs = [c for c in shells if c > 1]
        if len(hs) >= 3:
            slopes.append(float(np.polyfit(np.log(hs), np.log(cs), 1)[0]))
    return _fini_ou_none(np.median(slopes)) if slopes else None

def mfa_dimension(x: np.ndarray, n_clusters: int = 3) -> Optional[float]:
    """Dimension par mixture de sous-espaces locaux (MFA simplifié par k-means 1D/phase)."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=6)
    mat, _ = takens_embedding(z, m, tau)
    n = len(mat)
    if n < 45:
        return None
    # Partition déterministe par quantiles de la première composante principale
    mc = mat - mat.mean(axis=0, keepdims=True)
    _, _, vt = np.linalg.svd(mc, full_matrices=False)
    proj = mc @ vt[0]
    qs = np.quantile(proj, np.linspace(0.0, 1.0, n_clusters + 1))
    dims = []
    for i in range(n_clusters):
        if i < n_clusters - 1:
            sel = (proj >= qs[i]) & (proj < qs[i + 1])
        else:
            sel = (proj >= qs[i]) & (proj <= qs[i + 1])
        sub = mc[sel]
        if len(sub) < 10:
            continue
        sub = sub - sub.mean(axis=0, keepdims=True)
        _, s, _ = np.linalg.svd(sub, full_matrices=False)
        ev = s * s
        tot = float(ev.sum())
        if tot > 1e-12:
            dims.append(float(np.searchsorted(np.cumsum(ev) / tot, 0.95) + 1))
    return _fini_ou_none(np.median(dims)) if dims else None

def lz76_complexity(x: np.ndarray) -> Optional[float]:
    """Complexité Lempel-Ziv 76 normalisée (témoin algorithmique NON dimensionnel)."""
    if len(x) < 16:
        return None
    med = float(np.median(x))
    s = "".join("1" if v >= med else "0" for v in x)
    n = len(s)
    i, k, l = 0, 1, 1
    c = 1
    k_max = 1
    while True:
        if s[i + k - 1] == s[l + k - 1]:
            k += 1
            if l + k > n:
                c += 1
                break
        else:
            if k > k_max:
                k_max = k
            i += 1
            if i == l:
                c += 1
                l += k_max
                if l + 1 > n:
                    break
                i = 0
                k = 1
                k_max = 1
            else:
                k = 1
    norm = c * math.log2(n) / n
    return _fini_ou_none(norm)

def spectral_beta_detail(
    x: np.ndarray, r2_min: float = 0.50
) -> Dict[str, Any]:
    """Analyse spectrale enrichie V2.1.0 : pente beta, R² log-log, diagnostic de régime.

    Préserve explicitement la valeur brute `(5 - beta)/2` comme information
    diagnostique non physique (`spectral_dimension_brute_info`), mais ne renseigne
    `spectral_dimension_physique` que lorsque le modèle fBm/power-law est valide
    (1.0 <= beta <= 3.0 et R² >= r2_min).
    """
    n = len(x)
    if n < 32:
        return {
            "beta": None,
            "r2_loglog": None,
            "powerlaw_applicable": False,
            "regime_spectral": "non_estimable",
            "spectral_dimension_physique": None,
            "spectral_dimension_brute_info": None,
            "n_points_fit": 0,
        }
    z = _zscore(x)
    freqs, psd = sp_signal.periodogram(z, detrend="linear", window="hann")
    f_lo = freqs[1] if len(freqs) > 1 else 0.0
    f_hi = 0.45 * float(np.max(freqs))
    mask = (freqs >= max(f_lo, 1e-12)) & (freqs <= f_hi) & (psd > 1e-15)
    if int(mask.sum()) < 8:
        return {
            "beta": None,
            "r2_loglog": None,
            "powerlaw_applicable": False,
            "regime_spectral": "non_estimable",
            "spectral_dimension_physique": None,
            "spectral_dimension_brute_info": None,
            "n_points_fit": int(mask.sum()),
        }
    lf = np.log10(freqs[mask])
    lp = np.log10(psd[mask])
    # Fit global d'abord ; si dynamique spectrale très raide (> 1e5), restreindre à la bande active
    # au-dessus du plancher de bruit haute fréquence (médiane du dernier quintile).
    n_q = max(4, len(lp) // 5)
    noise_floor = float(np.median(lp[-n_q:]))
    active = lp >= (noise_floor + 0.5)
    if float(np.max(lp) - noise_floor) > 5.0 and int(active.sum()) >= 8:
        lf_fit, lp_fit = lf[active], lp[active]
    else:
        lf_fit, lp_fit = lf, lp

    slope, intercept = np.polyfit(lf_fit, lp_fit, 1)
    pred = slope * lf_fit + intercept
    ss_res = float(np.sum((lp_fit - pred) ** 2))
    ss_tot = float(np.sum((lp_fit - float(np.mean(lp_fit))) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-12 else 0.0
    beta = _fini_ou_none(-slope)
    raw_ds = _fini_ou_none((5.0 - beta) / 2.0) if beta is not None else None

    if beta is None:
        regime = "non_estimable"
        applicable = False
    elif abs(beta) <= 0.35 and r2 < 0.25:
        regime = "bruit_plat"
        applicable = False
    elif beta > 3.0:
        regime = "lisse_exponentiel_ou_periodique"
        applicable = False
    elif beta < 1.0:
        regime = "stationnaire_ou_bruit_colore_faible"
        applicable = False
    elif r2 < r2_min:
        regime = "non_powerlaw_r2_faible"
        applicable = False
    else:
        regime = "powerlaw_fbm"
        applicable = True

    ds_phys = raw_ds if applicable else None
    return {
        "beta": beta,
        "r2_loglog": _fini_ou_none(r2),
        "powerlaw_applicable": bool(applicable),
        "regime_spectral": regime,
        "spectral_dimension_physique": ds_phys,
        "spectral_dimension_brute_info": raw_ds,
        "n_points_fit": int(len(lf_fit)),
    }

def hurst_rs_raw(x: np.ndarray) -> Optional[float]:
    """Exposant de Hurst par analyse R/S classique (témoin ; biaisé haut sur fBm intégré)."""
    n = len(x)
    if n < 40:
        return None
    u = _etendue_unite_resolue(x, 40)
    if u is None:
        return None
    wins = np.unique(np.geomspace(8, max(16, n // 2), 10).astype(int))
    lw, lrs = [], []
    for w in wins:
        n_seg = n // w
        if n_seg < 2:
            continue
        vals = []
        for s in range(n_seg):
            seg = _etendue_unite_resolue(u[s * w : (s + 1) * w], w)
            if seg is None:
                continue
            sd = float(np.std(seg, ddof=0))
            if sd <= 0.0:
                continue
            y = np.cumsum(seg - float(np.mean(seg)))
            r = float(np.max(y) - np.min(y))
            vals.append(r / sd)
        if vals:
            m = float(np.mean(vals))
            if m > 0 and math.isfinite(m):
                lw.append(math.log(w))
                lrs.append(math.log(m))
    if len(lw) < 3:
        return None
    return _fini_ou_none(np.polyfit(lw, lrs, 1)[0])

def hurst_exponent(x: np.ndarray) -> Optional[float]:
    """Exposant de Hurst corrigé V2.1.0 via DFA-1 (sans le biais R/S sur fBm intégré).

    - alpha <= 1 (bruit fractionnaire fGn) -> H = alpha
    - alpha > 1  (mouvement brownien fBm)  -> H = alpha - 1
    """
    a = dfa_alpha(x)
    if a is None:
        return hurst_rs_raw(x)
    h = a if a <= 1.0 else (a - 1.0)
    return _fini_ou_none(max(0.01, min(0.99, h)))

def sample_entropy(
    x: np.ndarray, m: int = 2, r_factor: float = 0.2, max_len: int = 400
) -> Optional[float]:
    """Entropie d'échantillon (SampleEn) vectorisée et déterministe."""
    z = _zscore(x)
    if len(z) > max_len:
        z = z[:max_len]
    n = len(z)
    if n < m + 10:
        return None
    r = r_factor * float(np.std(z, ddof=0))
    if r <= 1e-12:
        return 0.0

    def _count(dim: int) -> int:
        emb = np.column_stack([z[i : n - dim + i + 1] for i in range(dim)])
        # Distance Chebyshev via cKDTree
        tree = cKDTree(emb)
        pairs = tree.query_pairs(r, p=np.inf)
        return len(pairs)

    B = _count(m)
    A = _count(m + 1)
    if B == 0 or A == 0:
        return None
    return _fini_ou_none(-math.log(A / B))

def max_lyapunov(x: np.ndarray, max_step: int = 15) -> Optional[float]:
    """Pente locale descriptive des log-distances par échantillon. Primitive historique;
    aucune certification de Lyapunov asymptotique. Pour résolution, continuité et
    support explicites, utiliser s57_qualified_growth (opt-in)."""
    z = _zscore(x)
    m, tau = _choose_embed_params(z, m_target=5)
    mat, starts = takens_embedding(z, m, tau)
    n = len(mat)
    if n < 50:
        return None
    theiler = max(1, int(round(tau * m * THEILER_FACTOR_DEFAULT)))
    if n - max_step <= theiler + 10:
        return None
    # Limiter pour garder un temps rapide et stable
    limit = min(n - max_step, 350)
    sub = mat[:limit]
    tree = cKDTree(sub)
    nn_idx = np.full(limit, -1, dtype=int)
    k_q = min(limit, max(20, 2 * theiler + 5))
    _, idxs = tree.query(sub, k=k_q)
    for i in range(limit):
        for j in idxs[i]:
            if abs(int(starts[j]) - int(starts[i])) > theiler:
                nn_idx[i] = int(j)
                break
    valid = np.flatnonzero(nn_idx >= 0)
    if len(valid) < 15:
        return None
    divs = []
    steps = []
    for k in range(1, max_step + 1):
        d = np.linalg.norm(mat[valid + k] - mat[nn_idx[valid] + k], axis=1)
        pos = d[d > 1e-12]
        if len(pos) >= 10:
            divs.append(float(np.mean(np.log(pos))))
            steps.append(float(k))
    if len(steps) < 4:
        return None
    return _fini_ou_none(np.polyfit(steps, divs, 1)[0])

def multifractal_spectrum(
    x: np.ndarray,
) -> Tuple[Optional[float], Optional[float]]:
    """Largeur multifractale Delta_alpha et f_max via MFDFA simplifié."""
    n = len(x)
    if n < 64:
        return None, None
    u = _etendue_unite_resolue(x, 64)
    if u is None:
        return None, None
    y = np.cumsum(u - float(np.mean(u)))
    qs = np.array([-3.0, -2.0, -1.0, 1.0, 2.0, 3.0])
    wins = np.unique(np.geomspace(8, max(16, n // 4), 8).astype(int))
    wins = wins[wins >= 6]
    if len(wins) < 3:
        return None, None
    hq = []
    q_ok = []
    for q in qs:
        lw, lf = [], []
        for w in wins:
            ns = n // w
            if ns < 2:
                continue
            t = np.arange(w, dtype=float)
            tc = t - t.mean()
            denom = float(np.sum(tc * tc))
            vars_s = []
            for s in range(ns):
                seg = y[s * w : (s + 1) * w]
                sc = seg - seg.mean()
                sl = float(np.sum(tc * sc)) / denom
                resid = sc - sl * tc
                v = float(np.mean(resid * resid))
                rms_floor = (
                    64.0
                    * np.finfo(float).eps
                    * max(1.0, float(np.max(np.abs(seg))))
                )
                if math.isfinite(v) and v > rms_floor * rms_floor:
                    vars_s.append(v)
            if len(vars_s) < 2:
                continue
            va = np.asarray(vars_s)
            fq = float(np.mean(va ** (q / 2.0)) ** (1.0 / q))
            if fq > 0 and math.isfinite(fq):
                lw.append(math.log(w))
                lf.append(math.log(fq))
        if len(lw) >= 3:
            hq.append(float(np.polyfit(lw, lf, 1)[0]))
            q_ok.append(float(q))
    if len(hq) < 4:
        return None, None
    qa = np.asarray(q_ok)
    ha = np.asarray(hq)
    tau_q = qa * ha - 1.0
    alpha = np.gradient(tau_q, qa)
    f_alpha = qa * alpha - tau_q
    delta_alpha = float(np.max(alpha) - np.min(alpha))
    f_max = float(np.max(f_alpha))
    return _fini_ou_none(max(0.0, delta_alpha)), _fini_ou_none(f_max)

CHAMPS_BATTERIE_PAR_GROUPE = {
    'rugosite': (
        'Higuchi',
        'Katz',
        'Petrosian',
        'Sevcik',
        'BoxCounting',
        'DFA_Dim',
        'PermutationEntropy',
    ),
    'transition': (
        'CorrelationD2',
        'InformationD1',
        'TwoNN',
        'VisibilityGraph',
        'FisherInfo',
    ),
    'complexite': (
        'LevinaBickel',
        'PCAIntrinsic95',
        'LocalPCA',
        'GraphDimension',
        'MFA_Dim',
        'LZ76_Witness',
    ),
    'chaos': (
        'SpectralBeta',
        'SpectralR2',
        'SpectralDimension',
        'SpectralDimensionBruteInfo',
        'SpectralRegime',
        'Hurst',
        'HurstRS_Raw',
        'SampleEn',
        'MaxLyapunov',
        'MultifractalDeltaAlpha',
        'SingularityFmax',
    ),
}

def batterie_champs(
    x: np.ndarray, d2_method: str = "A2"
) -> Dict[str, Optional[float]]:
    """Batterie complète d'estimateurs alignés sur les 4 classes de TLog.txt."""

    def _safe(fn: Callable[[], Optional[float]]) -> Optional[float]:
        try:
            return _fini_ou_none(fn())
        except Exception:
            return None

    sp_det = spectral_beta_detail(x)
    da, fmax = multifractal_spectrum(x)
    return {
        # Champs C2 saturation-rugosité
        "Higuchi": _safe(lambda: higuchi_fd(x)),
        "Katz": _safe(lambda: katz_fd(x)),
        "Petrosian": _safe(lambda: petrosian_fd(x)),
        "Sevcik": _safe(lambda: sevcik_fd(x)),
        "BoxCounting": _safe(lambda: box_counting_fd(x)),
        "DFA_Dim": _safe(lambda: dfa_dimension(x)),
        "PermutationEntropy": _safe(lambda: permutation_entropy(x)),
        # Champs C3 criticité-transition
        "CorrelationD2": _safe(lambda: correlation_d2(x, method=d2_method)),
        "InformationD1": _safe(lambda: information_d1(x)),
        "TwoNN": _safe(lambda: two_nn_series(x)),
        "VisibilityGraph": _safe(lambda: visibility_graph_dimension(x)),
        "FisherInfo": _safe(lambda: fisher_information_metric(x)),
        # Champs C5 dynamique-complexité (sous-familles homogènes exposées séparément)
        "LevinaBickel": _safe(lambda: levina_bickel_series(x)),
        "PCAIntrinsic95": _safe(lambda: pca_intrinsic_95(x)),
        "LocalPCA": _safe(lambda: local_pca_dimension(x)),
        "GraphDimension": _safe(lambda: graph_cluster_dimension(x)),
        "MFA_Dim": _safe(lambda: mfa_dimension(x)),
        "LZ76_Witness": _safe(lambda: lz76_complexity(x)),
        # Champs C6 chaos
        "SpectralBeta": sp_det["beta"],
        "SpectralR2": sp_det["r2_loglog"],
        "SpectralDimension": sp_det["spectral_dimension_physique"],
        "SpectralDimensionBruteInfo": sp_det["spectral_dimension_brute_info"],
        "SpectralRegime": sp_det["regime_spectral"],
        "Hurst": _safe(lambda: hurst_exponent(x)),
        "HurstRS_Raw": _safe(lambda: hurst_rs_raw(x)),
        "SampleEn": _safe(lambda: sample_entropy(x)),
        "MaxLyapunov": _safe(lambda: max_lyapunov(x)),
        "MultifractalDeltaAlpha": da,
        "SingularityFmax": fmax,
    }
