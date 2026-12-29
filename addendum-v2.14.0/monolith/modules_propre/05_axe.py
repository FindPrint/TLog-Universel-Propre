# Axe multi-flux, seuils maxsep/local — scan, hygiène, verdict permutation, chargement tableau.

def _validate_axe_aggregation(aggregation: str, topk: int) -> int:
    """Valide agrégation et topk de l'axe."""
    if aggregation not in AXE_AGGREGATIONS:
        raise ValueError(
            f"aggregation invalide : {aggregation!r} (attendu {AXE_AGGREGATIONS})"
        )
    k = int(topk)
    if k < 1:
        raise ValueError(f"topk doit être >= 1, reçu {topk!r}")
    return k

def _aggregate_abs_d(
    abs_d: np.ndarray, aggregation: str = "mean", topk: int = AXE_TOPK_DEFAULT
) -> np.ndarray:
    """Agrège |d| sur le dernier axe. 'mean' = historique ; 'topk' = moyenne des k plus grands |d|."""
    k = _validate_axe_aggregation(aggregation, topk)
    a = np.asarray(abs_d, dtype=float)
    if a.shape[-1] == 0:
        return np.zeros(a.shape[:-1], dtype=float)
    if aggregation == "mean":
        return np.mean(a, axis=-1)
    k = min(k, a.shape[-1])
    if k == a.shape[-1]:
        return np.mean(a, axis=-1)
    part = np.partition(a, a.shape[-1] - k, axis=-1)[..., a.shape[-1] - k :]
    return np.mean(part, axis=-1)

def _control_grid_diagnostics(cs_sorted: np.ndarray) -> Dict[str, Any]:
    """Diagnostic de grille du contrôle trié : ties, espacements, densité locale.

    density_ratio approxime max/min de la densité locale pour une grille de
    valeurs uniques (densité ~ 1/espacement). Le flag ne se déclenche que
    pour une grille quasi continue (>=20 valeurs uniques) : un contrôle
    discret poolé relève du tie-safe, pas de la densité.
    """
    cs = np.asarray(cs_sorted, dtype=float)
    n = int(len(cs))
    if n == 0:
        return {
            "n": 0,
            "n_unique": 0,
            "tie_max_frac": 0.0,
            "spacing_min": None,
            "spacing_median": None,
            "spacing_max": None,
            "spacing_ratio": None,
            "density_ratio": None,
            "density_flag": False,
            "control_range": None,
        }
    uniq, counts = np.unique(cs, return_counts=True)
    spacings = np.diff(uniq)
    spacings = spacings[spacings > 0]
    if len(spacings):
        s_min = float(np.min(spacings))
        s_med = float(np.median(spacings))
        s_max = float(np.max(spacings))
        ratio = float(s_max / s_min) if s_min > 0 else None
    else:
        s_min = s_med = s_max = None
        ratio = None
    return {
        "n": n,
        "n_unique": int(len(uniq)),
        "tie_max_frac": float(np.max(counts) / n) if n else 0.0,
        "tie_frac_rows_in_repeated": (
            float(np.sum(counts[counts > 1]) / n) if n else 0.0
        ),
        "spacing_min": s_min,
        "spacing_median": s_med,
        "spacing_max": s_max,
        "spacing_ratio": ratio,
        "density_ratio": ratio,
        "density_flag": bool(
            len(uniq) >= 20
            and ratio is not None
            and ratio > AXE_DENSITY_RATIO_FLAG
        ),
        "control_range": float(uniq[-1] - uniq[0]) if len(uniq) else None,
        "control_min": float(uniq[0]) if len(uniq) else None,
        "control_max": float(uniq[-1]) if len(uniq) else None,
    }

def _inverse_density_weights(
    cs_sorted: np.ndarray, cap: float = AXE_WEIGHT_CAP_DEFAULT
) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Poids inverse-densité : chaque valeur unique représente son intervalle
    de Voronoï en contrôle, partagé entre ses occurrences. Moyenne des poids
    normalisée à 1, cap pour éviter qu'un point isolé en queue domine."""
    cs = np.asarray(cs_sorted, dtype=float)
    n = len(cs)
    if n == 0:
        return np.zeros(0), {
            "weight_min": None,
            "weight_max": None,
            "weight_cap_frac": 0.0,
        }
    uniq, inverse, counts = np.unique(
        cs, return_inverse=True, return_counts=True
    )
    if len(uniq) < 2:
        return np.ones(n), {
            "weight_min": 1.0,
            "weight_max": 1.0,
            "weight_cap_frac": 0.0,
        }
    edges = np.empty(len(uniq) + 1, dtype=float)
    edges[1:-1] = 0.5 * (uniq[:-1] + uniq[1:])
    edges[0] = uniq[0] - 0.5 * (uniq[1] - uniq[0])
    edges[-1] = uniq[-1] + 0.5 * (uniq[-1] - uniq[-2])
    widths = np.diff(edges)
    w = (widths / counts)[inverse]
    w = w / np.mean(w)
    cap_frac = 0.0
    if cap is not None and np.isfinite(cap) and cap > 0:
        cap_frac = float(np.mean(w > cap))
        w = np.minimum(w, float(cap))
        w = w / np.mean(w)
    return w, {
        "weight_min": float(np.min(w)),
        "weight_max": float(np.max(w)),
        "weight_median": float(np.median(w)),
        "weight_cap": float(cap) if cap else None,
        "weight_cap_frac": cap_frac,
    }

def _uniformize_flux(
    fs_sorted: np.ndarray, cs_sorted: np.ndarray, n_grid: Optional[int] = None
) -> Tuple[np.ndarray, np.ndarray]:
    """Uniformisation explicite : moyenne par valeur unique puis interpolation
    linéaire de chaque flux sur une grille régulière du contrôle."""
    uniq, inverse, counts = np.unique(
        cs_sorted, return_inverse=True, return_counts=True
    )
    if len(uniq) < 2:
        return fs_sorted.copy(), cs_sorted.copy()
    agg = np.zeros((len(uniq), fs_sorted.shape[1]), dtype=float)
    np.add.at(agg, inverse, fs_sorted)
    agg = agg / counts[:, None]
    ng = int(n_grid) if n_grid else int(len(uniq))
    ng = max(10, ng)
    grid = np.linspace(float(uniq[0]), float(uniq[-1]), ng)
    out = (
        np.column_stack(
            [np.interp(grid, uniq, agg[:, j]) for j in range(agg.shape[1])]
        )
        if agg.shape[1]
        else np.zeros((ng, 0))
    )
    return out, grid

def _admissible_splits(
    cs_sorted: np.ndarray, lo: int, hi: int, tie_safe: bool = True
) -> np.ndarray:
    """Seuils admissibles. Tie-safe : jamais entre deux lignes de même valeur
    de contrôle (un seuil au milieu d'un tie sépare des lignes identiques en
    contrôle selon l'ordre arbitraire du tri)."""
    n = len(cs_sorted)
    lo = max(1, int(lo))
    hi = min(n - 1, int(hi))
    if hi < lo:
        return np.zeros(0, dtype=int)
    splits = np.arange(lo, hi + 1, dtype=int)
    if tie_safe:
        left = cs_sorted[splits - 1]
        right = cs_sorted[splits]
        tol = 1e-12 * np.maximum(1.0, np.abs(right))
        splits = splits[right > left + tol]
    return splits

def _profile_metrics(
    profile_control: Sequence[float],
    profile_scores: Sequence[float],
    best_pos: int,
) -> Dict[str, Any]:
    """Largeurs plateau contiguës autour du pic + chute à ±0.05 en contrôle."""
    pc = np.asarray(profile_control, dtype=float)
    ps = np.asarray(profile_scores, dtype=float)
    if len(pc) == 0 or len(ps) == 0 or not (0 <= best_pos < len(ps)):
        return {
            "width90": None,
            "width95": None,
            "width99": None,
            "drop_pm_0p05": None,
            "drop_pm_0p05_rel": None,
            "plateau_flag": False,
        }
    peak = float(ps[best_pos])
    t0 = float(pc[best_pos])
    out: Dict[str, Any] = {"peak_score": peak, "profile_n": int(len(ps))}
    for frac in (0.90, 0.95, 0.99):
        thr = frac * peak
        a = best_pos
        while a > 0 and ps[a - 1] >= thr:
            a -= 1
        b = best_pos
        while b < len(ps) - 1 and ps[b + 1] >= thr:
            b += 1
        key = f"width{int(frac * 100)}"
        out[key] = float(pc[b] - pc[a])
        out[key + "_lo"] = float(pc[a])
        out[key + "_hi"] = float(pc[b])
        above = pc[ps >= thr]
        out[key + "_global"] = (
            float(np.max(above) - np.min(above)) if len(above) else None
        )
    # chute à ±0.05 (unités du contrôle), interpolation du profil évalué
    order = np.argsort(pc, kind="mergesort")
    lo_v = float(np.interp(t0 - 0.05, pc[order], ps[order]))
    hi_v = float(np.interp(t0 + 0.05, pc[order], ps[order]))
    drop = float(peak - 0.5 * (lo_v + hi_v))
    out["drop_pm_0p05"] = drop
    out["drop_pm_0p05_rel"] = float(drop / peak) if peak > 0 else None
    out["drop_truncated"] = bool(
        t0 - 0.05 < np.min(pc) or t0 + 0.05 > np.max(pc)
    )
    rng = float(np.max(pc) - np.min(pc)) if len(pc) else 0.0
    out["width95_rel_range"] = float(out["width95"] / rng) if rng > 0 else None
    out["width90_rel_range"] = float(out["width90"] / rng) if rng > 0 else None
    plateau = bool(
        (
            out["width95"] is not None
            and out["width95"] >= 0.10
            and (out["drop_pm_0p05_rel"] or 1.0) <= 0.05
        )
        or (
            (out["width95_rel_range"] or 0.0) >= 0.05
            and (out["drop_pm_0p05_rel"] or 1.0) <= 0.05
        )
    )
    out["plateau_flag"] = plateau
    out["plateau_level"] = (
        "large"
        if plateau and (out["width95_rel_range"] or 0.0) >= 0.05
        else ("modere" if plateau else "aucun")
    )
    return out

def _somme_deux(a, b):
    """Somme compensée de deux flottants (Knuth)."""
    s = a + b
    z = s - a
    return s, (a - (s - z)) + (b - z)

def _addition_double_double(ah, al, bh, bl):
    """Addition double-double compensée."""
    x, e = _somme_deux(ah, bh)
    return _somme_deux(x, e + al + bl)

def _fusion_moments(a, b):
    """Fusion exacte de moments centraux."""
    ah, al, av, aw, ap, ac = a
    bh, bl, bv, bw, bp, bc = b
    w = aw + bw
    ok = w > 0
    wb = np.divide(bw, w, out=np.zeros_like(w), where=ok)
    # Empty chunks carry zero mean; never square a difference for an empty merge.
    both = (aw > 0) & (bw > 0)
    delta_h, delta_l = _addition_double_double(bh, bl, -ah, -al)
    delta_h = np.where(both[:, None], delta_h, 0.0)
    delta_l = np.where(both[:, None], delta_l, 0.0)
    mh, ml = _addition_double_double(ah, al, delta_h * wb[:, None], delta_l * wb[:, None])
    mh = np.where((aw == 0)[:, None], bh, mh)
    ml = np.where((aw == 0)[:, None], bl, ml)
    delta = delta_h + delta_l
    # Multiply before squaring to reduce avoidable overflow for small weights.
    cross = aw * wb
    q = delta * np.sqrt(cross)[:, None]
    v = av + bv + q * q
    # Reliability denominator 2*sum_{i<j} w_i*w_j / sum_w, no subtraction.
    pair = ap + bp + aw * bw
    return mh, ml, v, w, pair, ac + bc

class ArbreMoments:
    """Arbre de moments fusionnables, requêtes par split."""
    def __init__(self, x, weights=None, resolution=None):
        x = np.asarray(x, dtype=np.float64)
        if x.ndim != 2 or min(x.shape) < 1 or not np.isfinite(x).all():
            raise ValueError("finite rows×fluxes required")
        n, p = x.shape
        self.n = n
        self.p = p
        if resolution is not None:
            rr = np.asarray(resolution, dtype=float)
            if rr.ndim == 0:
                rr = np.full(p, float(rr))
            if rr.shape != (p,) or np.any(~np.isfinite(rr)) or np.any(rr < 0):
                raise ValueError("nonnegative finite resolution per flux")
        else:
            rr = np.zeros(p)
        self.resolution = rr
        self._base = 1 << (n - 1).bit_length()
        if weights is None:
            w = np.ones(n)
        else:
            w = np.asarray(weights, dtype=float)
            if (
                w.shape != (n,)
                or np.any(~np.isfinite(w))
                or np.any(w < 0)
                or not np.any(w > 0)
            ):
                raise ValueError("finite nonnegative weights")
            scaled = w / np.max(w)
            if np.any((w > 0) & (scaled == 0)):
                raise ValueError("weight normalization underflow")
            # Cross product pair underflows when both weights are too small: refuse conservatively.
            if np.min(scaled[scaled > 0]) < 1e-150:
                raise ValueError("weight dynamic range unsupported")
            w = scaled
        self._store = (
            np.zeros((2 * self._base, p)),
            np.zeros((2 * self._base, p)),
            np.zeros((2 * self._base, p)),
            np.zeros(2 * self._base),
            np.zeros(2 * self._base),
            np.zeros(2 * self._base, dtype=np.int64),
        )
        i = np.arange(self._base, self._base + n)
        h, l, v, m, pair, count = self._store
        h[i] = np.where(w[:, None] > 0, x, 0.0)
        m[i] = w
        count[i] = w > 0
        try:
            with np.errstate(
                over="raise", invalid="raise", divide="raise", under="ignore"
            ):
                level = self._base // 2
                while level:
                    ids = np.arange(level, 2 * level)
                    val = _fusion_moments(
                        self._get(2 * ids), self._get(2 * ids + 1)
                    )
                    for u, s in zip(self._store, val):
                        u[ids] = s
                    level //= 2
        except FloatingPointError as e:
            raise ValueError("central moments not representable") from e
        self._global = self._get(np.array([1]))

    def _get(self, idx):
        return tuple(v[idx] for v in self._store)

    def _empty(self, n):
        return (
            np.zeros((n, self.p)),
            np.zeros((n, self.p)),
            np.zeros((n, self.p)),
            np.zeros(n),
            np.zeros(n),
            np.zeros(n, dtype=np.int64),
        )

    def _bounds(self, a, b):
        a = np.asarray(a)
        b = np.asarray(b)
        if (
            a.ndim != 1
            or a.shape != b.shape
            or not len(a)
            or a.dtype.kind not in "iu"
            or b.dtype.kind not in "iu"
            or np.any(a < 0)
            or np.any(b > self.n)
            or np.any(b <= a)
        ):
            raise ValueError(
                "valid equal arrays of integer [start,end) required"
            )
        return a.astype(np.int64), b.astype(np.int64)

    def query(self, a, b):
        a, b = self._bounds(a, b)
        left = self._empty(len(a))
        right = self._empty(len(a))
        l = a + self._base
        r = b + self._base
        try:
            with np.errstate(
                over="raise", invalid="raise", divide="raise", under="ignore"
            ):
                while np.any(l < r):
                    ids = np.flatnonzero((l < r) & ((l & 1) != 0))
                    if len(ids):
                        k = _fusion_moments(
                            tuple(v[ids] for v in left), self._get(l[ids])
                        )
                        for old, new in zip(left, k):
                            old[ids] = new
                        l[ids] += 1
                    ids = np.flatnonzero((l < r) & ((r & 1) != 0))
                    if len(ids):
                        r[ids] -= 1
                        k = _fusion_moments(
                            self._get(r[ids]), tuple(v[ids] for v in right)
                        )
                        for old, new in zip(right, k):
                            old[ids] = new
                    l //= 2
                    r //= 2
                return _fusion_moments(left, right)
        except FloatingPointError as e:
            raise ValueError(
                "interval central moments not representable"
            ) from e

    @staticmethod
    def _var(state):
        h, l, m2, w, pair, count = state
        den = np.divide(2 * pair, w, out=np.zeros_like(w), where=w > 0)
        v = np.divide(
            m2, den[:, None], out=np.zeros_like(m2), where=den[:, None] > 0
        )
        return v, ((count >= 2) & (den > 0))

    def score(self, a, b, c, d, floor=0.0):
        a, b = self._bounds(a, b)
        c, d = self._bounds(c, d)
        if (
            a.shape != c.shape
            or isinstance(floor, (bool, np.bool_))
            or np.ndim(floor) != 0
            or not np.isfinite(floor)
            or floor < 0
        ):
            raise ValueError(
                "paired intervals and finite nonnegative floor required"
            )
        u = self.query(a, b)
        v = self.query(c, d)
        try:
            with np.errstate(
                over="raise", invalid="raise", divide="raise", under="ignore"
            ):
                vu, ok1 = self._var(u)
                vv, ok2 = self._var(v)
                dh, dl = _addition_double_double(v[0], v[1], -u[0], -u[1])
                delta = dh + dl
                raw_sp = np.sqrt(0.5 * vu + 0.5 * vv)
                denom = (
                    np.maximum(
                        raw_sp,
                        float(floor) * np.sqrt(self._var(self._global)[0]),
                    )
                    if floor
                    else raw_sp
                )
                status = np.full(delta.shape, 0, dtype=np.uint8)
                status[denom > raw_sp] = 1  # regularized global floor
                status[denom <= 1e-12] = 2  # historical zero sentinel
                status[raw_sp < self.resolution[None, :]] = (
                    4  # declared resolution limitation (even with floor)
                )
                status[~(ok1 & ok2), :] = (
                    3  # insufficient positive-weight support
                )
                good = (status == 0) | (status == 1)
                # Historical score for resolution diagnostics only; explicit status accompanies every value.
                values = np.divide(
                    delta,
                    denom,
                    out=np.zeros_like(delta),
                    where=(denom > 1e-12) & (ok1 & ok2)[:, None],
                )
                if not np.isfinite(values).all():
                    raise ValueError("effect size not representable")
                return {
                    "legacy_value": values,
                    "status_code": status,
                    "raw_sp": raw_sp,
                    "denominator": denom,
                    "qualified": good,
                }
        except FloatingPointError as e:
            raise ValueError("effect size not representable") from e

    def global_score(self, splits):
        s = np.asarray(splits)
        return self.score(np.zeros_like(s), s, s, np.full_like(s, self.n), 0.0)

STATUTS_MOMENTS = {
    0: "AVAILABLE_DESCRIPTIVE",
    1: "REGULARIZED_GLOBAL_FLOOR",
    2: "NON_ESTIMABLE_SMALL_DENOMINATOR",
    3: "NON_ESTIMABLE_WEIGHT_SUPPORT",
    4: "UNRESOLVED_DECLARED_RESOLUTION",
}

def _d_detail_top(fs, split_idx, d_signed, detail_top, weights=None):
    """Détail des flux dominants au split retenu."""
    if d_signed.size == 0 or detail_top <= 0:
        return []
    t = ArbreMoments(fs, weights)
    a = t.query([0], [split_idx])
    b = t.query([split_idx], [len(fs)])
    m1 = a[0][0] + a[1][0]
    m2 = b[0][0] + b[1][0]
    dh, dl = _addition_double_double(b[0], b[1], -a[0], -a[1])
    delta = (dh + dl)[0]
    k = min(int(detail_top), d_signed.size)
    idx = np.argsort(-np.abs(d_signed))[:k]
    return [
        {
            "flux_index": int(j),
            "d_signed": float(d_signed[j]),
            "d_abs": float(abs(d_signed[j])),
            "pre_mean": float(m1[j]),
            "post_mean": float(m2[j]),
            "delta_mean": float(delta[j]),
            "direction": int(np.sign(d_signed[j])),
            "mean_sign_flip": bool(
                m1[j] != 0
                and m2[j] != 0
                and np.signbit(m1[j]) != np.signbit(m2[j])
            ),
        }
        for j in idx
    ]

def _scan_maxsep(
    flux_matrix: np.ndarray,
    control_vals: np.ndarray,
    scan_mode: str = "uniform",
    n_iter: int = 80,
    harmonic_prob: float = HARMONIC_PROB_DEFAULT,
    seed: int = 0,
    aggregation: str = "mean",
    topk: int = AXE_TOPK_DEFAULT,
    exhaustive: bool = False,
    detail_top: int = AXE_DETAIL_TOP_DEFAULT,
    min_group_frac: float = AXE_MIN_GROUP_FRAC_DEFAULT,
    return_profile: bool = False,
    tie_safe: bool = True,
    density_correction: str = AXE_DENSITY_CORRECTION_DEFAULT,
    weight_cap: float = AXE_WEIGHT_CAP_DEFAULT,
) -> Dict[str, Any]:
    """Balayage de seuils sur axe externe, en mémoire.

    scan_mode:
      - 'uniform'  : (défaut historique) échantillonnage MC uniforme des seuils.
      - 'harmonic' : (ablation explicite) guidé par fractions harmoniques.
    aggregation:
      - 'mean' : (défaut historique) moyenne de |d| sur tous les flux.
      - 'topk' : moyenne des `topk` plus grands |d| (structures sparse).
    exhaustive=True : TOUS les seuils admissibles sont évalués exactement par
      sommes cumulées (scan_mode doit alors être 'uniform' ; l'harmonique
      reste une ablation MC). Le résultat ne dépend plus de la graine.
    V2.3.0 :
      - tie_safe=True (défaut) : aucun seuil au milieu d'une valeur de
        contrôle répétée.
      - density_correction : 'inverse_density' (défaut, pondération par
        intervalle de contrôle représenté), 'uniformize' (interpolation sur
        grille régulière), 'flag' (diagnostic seul, calcul historique),
        'none' (historique sans diagnostic d'action). Le diagnostic de
        densité est toujours rapporté.
      - edge_flag si t0_pct colle à min_group_frac ou 1-min_group_frac ;
        candidate_edge_flag si t0 est le premier/dernier seuil admissible.
      - profile_metrics : width90/95/99 contiguës, drop à ±0.05, plateau.
    La sortie contient toujours le détail signé des flux dominants à t0
    (d_signed_top) et les deux scores mean/topk à t0, quelle que soit
    l'agrégation qui a sélectionné t0.
    """
    if scan_mode not in ("uniform", "harmonic"):
        raise ValueError(f"scan_mode invalide : {scan_mode!r}")
    if density_correction not in AXE_DENSITY_CORRECTIONS:
        raise ValueError(
            f"density_correction invalide : {density_correction!r} (attendu {AXE_DENSITY_CORRECTIONS})"
        )
    k_eff_req = _validate_axe_aggregation(aggregation, topk)
    if exhaustive and scan_mode == "harmonic":
        raise ValueError(
            "exhaustive=True est incompatible avec scan_mode='harmonic' (ablation MC)."
        )
    if not (0.0 < float(min_group_frac) < 0.5):
        raise ValueError(
            f"min_group_frac doit être dans (0, 0.5), reçu {min_group_frac!r}"
        )
    fm = np.asarray(flux_matrix, dtype=float)
    if fm.ndim != 2:
        raise ValueError("flux_matrix doit être 2D (lignes x flux).")
    cv = np.asarray(control_vals, dtype=float)
    if len(cv) != fm.shape[0]:
        raise ValueError(
            "control_vals doit avoir une valeur par ligne de flux_matrix."
        )
    order = np.argsort(cv, kind="mergesort")
    fs = fm[order]
    cs = cv[order]
    n_original = int(fs.shape[0])
    grid_diag = _control_grid_diagnostics(cs)
    density_applied = density_correction
    if density_correction == "uniformize":
        raw_min = max(6, int(float(min_group_frac) * n_original))
        raw_adm = _admissible_splits(
            cs, raw_min, n_original - raw_min, tie_safe=tie_safe)
        if len(raw_adm) == 0:
            density_applied = \
                "uniformize_not_applied_no_raw_admissible_split"
        elif grid_diag["n_unique"] < 20:
            density_applied = "inverse_density_fallback_discrete"
        else:
            fs, cs = _uniformize_flux(fs, cs)
    n, p = fs.shape
    weights: Optional[np.ndarray] = None
    weight_info: Dict[str, Any] = {
        "weight_min": 1.0,
        "weight_max": 1.0,
        "weight_cap_frac": 0.0,
    }
    if density_applied.startswith("inverse_density"):
        weights, weight_info = _inverse_density_weights(cs, cap=weight_cap)
    min_grp = max(6, int(float(min_group_frac) * n))
    lo, hi = min_grp, n - min_grp
    admissible = _admissible_splits(cs, lo, hi, tie_safe=tie_safe)
    base: Dict[str, Any] = {
        "scan_mode": scan_mode,
        "aggregation": aggregation,
        "topk": int(min(k_eff_req, p)) if p else int(k_eff_req),
        "exhaustive": bool(exhaustive),
        "n": int(n),
        "n_original": n_original,
        "n_flux": int(p),
        "min_group": int(min_grp),
        "min_group_frac": float(min_group_frac),
        "tie_safe": bool(tie_safe),
        "density_correction": density_correction,
        "density_correction_applied": density_applied,
        "grid_diagnostics": grid_diag,
        "weight_info": weight_info,
    }
    if len(admissible) == 0 or p == 0:
        reason = "aucun_flux" if p == 0 else "aucun_seuil_admissible"
        return {
            **base,
            "evaluable": False,
            "non_evaluable_reason": reason,
            "max_separation": None,
            "t0_pct": None,
            "t0_mass_pct": None,
            "t0_control": None,
            "boundary_control": None,
            "pre_control_max": None,
            "post_control_min": None,
            "split_idx": None,
            "n_candidates": 0,
            "n_admissible": int(len(admissible)),
            "width90": None,
            "width95": None,
            "width99": None,
            "drop_pm_0p05": None,
            "plateau_flag": False,
            "score_mean_abs_at_t0": None,
            "score_topk_at_t0": None,
            "sign_summary": {
                "n_flux": int(p),
                "n_positive": 0,
                "n_negative": 0,
                "n_zero": int(p),
                "frac_positive": 0.0,
                "mean_signed_d": 0.0,
                "median_signed_d": 0.0,
            },
            "edge_flag": False,
            "edge_side": None,
            "candidate_edge_flag": False,
            "profile_metrics": _profile_metrics([], [], 0),
            "d_signed_top": [],
        }

    _moments_tree = ArbreMoments(fs, weights)
    if exhaustive:
        splits = admissible
    else:
        rng = np.random.default_rng(seed)
        harmonic_fracs = np.array(
            [1.0 / 5, 1.0 / 4, 1.0 / 3, 1.0 / 2, 2.0 / 3, 3.0 / 4, 4.0 / 5]
        )
        cand_set = set()
        if len(admissible) <= n_iter:
            cand_set.update(int(v) for v in admissible)
        elif scan_mode == "uniform":
            cand_set.update(
                int(v)
                for v in rng.choice(admissible, size=n_iter, replace=False)
            )
        else:
            for _ in range(n_iter):
                if rng.random() < harmonic_prob:
                    base_frac = float(rng.choice(harmonic_fracs))
                    jitter = float(rng.normal(0.0, 0.025))
                    target = int(
                        np.clip(round((base_frac + jitter) * n), lo, hi)
                    )
                else:
                    target = int(rng.integers(lo, hi + 1))
                # snap au seuil admissible le plus proche (tie-safe)
                pos = int(np.searchsorted(admissible, target))
                cands = [
                    admissible[q]
                    for q in (pos - 1, pos)
                    if 0 <= q < len(admissible)
                ]
                cand_set.add(
                    int(min(cands, key=lambda v: abs(int(v) - target)))
                )
        splits = np.array(sorted(cand_set), dtype=int)
    _moments_status_counts = np.zeros(5, dtype=int)
    scores = np.empty(len(splits), dtype=float)
    for a in range(0, len(splits), 512):
        blk = splits[a : a + 512]
        _moments_res = _moments_tree.global_score(blk)
        scores[a : a + len(blk)] = _aggregate_abs_d(
            np.abs(_moments_res["legacy_value"]),
            aggregation=aggregation,
            topk=topk,
        )
        _moments_status_counts += np.bincount(
            _moments_res["status_code"].ravel(), minlength=5
        )
    best_pos = int(np.argmax(scores))
    best_idx = int(splits[best_pos])
    best_score = float(scores[best_pos])
    profile_control = np.array(
        [0.5 * (cs[int(s) - 1] + cs[int(s)]) for s in splits], dtype=float
    )
    pm = _profile_metrics(profile_control, scores, best_pos)
    pm["profile_exhaustive"] = bool(exhaustive)
    t0_pct = float(100.0 * best_idx / n)
    edge_lo = float(100.0 * min_group_frac)
    edge_flag = bool(
        t0_pct <= edge_lo + 1e-9 or t0_pct >= 100.0 - edge_lo - 1e-9
    )
    edge_side = (
        "bas"
        if t0_pct <= edge_lo + 1e-9
        else ("haut" if t0_pct >= 100.0 - edge_lo - 1e-9 else None)
    )
    candidate_edge = bool(
        best_idx == int(admissible[0]) or best_idx == int(admissible[-1])
    )
    if weights is None:
        t0_mass_pct = t0_pct
    else:
        t0_mass_pct = float(
            100.0 * np.sum(weights[:best_idx]) / np.sum(weights)
        )

    _moments_best = _moments_tree.global_score(np.array([best_idx], dtype=int))
    d_best = _moments_best["legacy_value"][0]
    abs_best = np.abs(d_best)
    out: Dict[str, Any] = {
        **base,
        "evaluable": True,
        "non_evaluable_reason": None,
        "max_separation": float(best_score),
        "t0_pct": t0_pct,
        "t0_mass_pct": t0_mass_pct,
        "t0_control": float(cs[best_idx]),
        "boundary_control": float(0.5 * (cs[best_idx - 1] + cs[best_idx])),
        "pre_control_max": float(cs[best_idx - 1]),
        "post_control_min": float(cs[best_idx]),
        "split_idx": int(best_idx),
        "n_candidates": int(len(splits)),
        "n_admissible": int(len(admissible)),
        "edge_flag": edge_flag,
        "edge_side": edge_side,
        "candidate_edge_flag": candidate_edge,
        "profile_metrics": pm,
        "width90": pm.get("width90"),
        "width95": pm.get("width95"),
        "width99": pm.get("width99"),
        "drop_pm_0p05": pm.get("drop_pm_0p05"),
        "plateau_flag": pm.get("plateau_flag"),
        "score_mean_abs_at_t0": float(np.mean(abs_best)) if p else 0.0,
        "score_topk_at_t0": (
            float(_aggregate_abs_d(abs_best, aggregation="topk", topk=topk))
            if p
            else 0.0
        ),
        "d_signed_top": _d_detail_top(
            fs, best_idx, d_best, detail_top, weights=weights
        ),
        "s61_numeric_contract": {
            "mode": "MERGEABLE_CENTRAL_MOMENTS_V1",
            "status_counts": dict(
                zip(STATUTS_MOMENTS.values(), map(int, _moments_status_counts))
            ),
            "at_best": [
                STATUTS_MOMENTS[int(z)] for z in _moments_best["status_code"][0]
            ],
            "legacy_zero_sentinel_policy": "INCLUDED_HISTORICAL_COMPATIBILITY",
            "physical_qualification": "NOT_ESTABLISHED",
            "resolution": "NOT_DECLARED",
        },
        "sign_summary": {
            "n_flux": int(p),
            "n_positive": int(np.sum(d_best > 0)),
            "n_negative": int(np.sum(d_best < 0)),
            "n_zero": int(np.sum(d_best == 0)),
            "frac_positive": float(np.mean(d_best > 0)) if p else 0.0,
            "mean_signed_d": float(np.mean(d_best)) if p else 0.0,
            "median_signed_d": float(np.median(d_best)) if p else 0.0,
        },
    }
    if return_profile:
        out["profile_splits"] = [int(v) for v in splits]
        out["profile_scores"] = [float(v) for v in scores]
        out["profile_control"] = [float(v) for v in profile_control]
        out["profile_post_control"] = [float(cs[int(v)]) for v in splits]
    return out

def _scan_local(
    flux_matrix: np.ndarray,
    control_vals: np.ndarray,
    window_fracs: Sequence[float] = AXE_LOCAL_WINDOW_FRACS_DEFAULT,
    aggregation: str = "topk",
    topk: int = AXE_TOPK_DEFAULT,
    tie_safe: bool = True,
    density_correction: str = AXE_DENSITY_CORRECTION_DEFAULT,
    weight_cap: float = AXE_WEIGHT_CAP_DEFAULT,
    return_profile: bool = False,
    sp_floor_frac: float = 0.05,
    peaks_top: int = 5,
) -> Dict[str, Any]:
    """Scan local adjacent V2.3 : pour chaque frontière candidate, d de Cohen
    entre la fenêtre immédiatement avant et immédiatement après, à plusieurs
    échelles. Détecte les ruptures sparse/locales qu'un scan global pré/post
    dilue. Le score croît mécaniquement quand la fenêtre rétrécit : comparer
    à échelle égale, ou calibrer le max multi-échelle par nulls de même
    procédure (axe_externe le fait)."""
    if density_correction not in AXE_DENSITY_CORRECTIONS:
        raise ValueError(
            f"density_correction invalide : {density_correction!r}"
        )
    _validate_axe_aggregation(aggregation, topk)
    fm = np.asarray(flux_matrix, dtype=float)
    cv = np.asarray(control_vals, dtype=float)
    order = np.argsort(cv, kind="mergesort")
    fs = fm[order]
    cs = cv[order]
    grid_diag = _control_grid_diagnostics(cs)
    density_applied = density_correction
    if density_correction == "uniformize":
        n_raw = len(cs)
        raw_ok = any(
            len(_admissible_splits(
                cs, max(6, int(round(float(wf) * n_raw))),
                n_raw - max(6, int(round(float(wf) * n_raw))),
                tie_safe=tie_safe)) > 0
            for wf in window_fracs
            if 2 * max(6, int(round(float(wf) * n_raw))) < n_raw)
        if not raw_ok:
            density_applied = \
                "uniformize_not_applied_no_raw_admissible_split"
        elif grid_diag["n_unique"] < 20:
            density_applied = "inverse_density_fallback_discrete"
        else:
            fs, cs = _uniformize_flux(fs, cs)
    n, p = fs.shape
    weights = None
    if density_applied.startswith("inverse_density"):
        weights, _ = _inverse_density_weights(cs, cap=weight_cap)
    scales: List[Dict[str, Any]] = []
    profiles: Dict[str, Any] = {}
    _moments_tree = ArbreMoments(fs, weights) if n and p else None
    for wf in window_fracs:
        h = max(6, int(round(float(wf) * n)))
        if 2 * h >= n or p == 0:
            continue
        splits = _admissible_splits(cs, h, n - h, tie_safe=tie_safe)
        if len(splits) == 0:
            continue
        scores = np.empty(len(splits), dtype=float)
        ks_by = sorted({min(k, p) for k in (1, 3, 5, 10) if p})
        scores_by_topk = {k: np.empty(len(splits), dtype=float) for k in ks_by}
        _moments_status_counts = np.zeros(5, dtype=int)
        for a in range(0, len(splits), 512):
            blk = splits[a : a + 512]
            _moments_res = _moments_tree.score(
                blk - h, blk, blk, blk + h, sp_floor_frac
            )
            d_blk = _moments_res["legacy_value"]
            _moments_status_counts += np.bincount(
                _moments_res["status_code"].ravel(), minlength=5
            )
            abs_blk = np.abs(d_blk)
            scores[a : a + len(blk)] = _aggregate_abs_d(
                abs_blk, aggregation=aggregation, topk=topk
            )
            if ks_by:
                srt = -np.sort(-abs_blk, axis=1)
                cmean = np.cumsum(srt, axis=1) / np.arange(1, p + 1)[None, :]
                for k in ks_by:
                    scores_by_topk[k][a : a + len(blk)] = cmean[:, k - 1]
        best_pos = int(np.argmax(scores))
        best_idx = int(splits[best_pos])
        boundary = float(0.5 * (cs[best_idx - 1] + cs[best_idx]))
        _moments_best = _moments_tree.score(
            np.array([best_idx - h]),
            np.array([best_idx]),
            np.array([best_idx]),
            np.array([best_idx + h]),
            sp_floor_frac,
        )
        d_best = _moments_best["legacy_value"][0]
        by_topk = {}
        for k, sc_k in scores_by_topk.items():
            q = int(np.argmax(sc_k))
            s_k = int(splits[q])
            by_topk[str(k)] = {
                "score": float(sc_k[q]),
                "split_idx": s_k,
                "boundary_control": float(0.5 * (cs[s_k - 1] + cs[s_k])),
            }
        peaks = []
        if peaks_top and peaks_top > 0:
            min_dist = max(5, h // 2)
            for q in np.argsort(-scores):
                s_q = int(splits[int(q)])
                if all(abs(s_q - pk["split_idx"]) >= min_dist for pk in peaks):
                    peaks.append(
                        {
                            "score": float(scores[int(q)]),
                            "split_idx": s_q,
                            "boundary_control": float(
                                0.5 * (cs[s_q - 1] + cs[s_q])
                            ),
                            "t0_pct": float(100.0 * s_q / n),
                        }
                    )
                if len(peaks) >= int(peaks_top):
                    break
        top_idx = np.argsort(-np.abs(d_best))[: min(10, p)]
        entry = {
            "window_frac": float(wf),
            "window_n": int(h),
            "score": float(scores[best_pos]),
            "t0_control": float(cs[best_idx]),
            "boundary_control": boundary,
            "split_idx": best_idx,
            "t0_pct": float(100.0 * best_idx / n),
            "candidate_edge_flag": bool(
                best_idx == int(splits[0]) or best_idx == int(splits[-1])
            ),
            "n_candidates": int(len(splits)),
            "top_flux_indices": [int(j) for j in top_idx],
            "top_d_signed": [float(d_best[j]) for j in top_idx],
            "s61_numeric_contract": {
                "mode": "MERGEABLE_CENTRAL_MOMENTS_V1",
                "status_counts": dict(
                    zip(STATUTS_MOMENTS.values(), map(int, _moments_status_counts))
                ),
                "at_best": [
                    STATUTS_MOMENTS[int(z)] for z in _moments_best["status_code"][0]
                ],
                "legacy_zero_sentinel_policy": "INCLUDED_HISTORICAL_COMPATIBILITY",
                "physical_qualification": "NOT_ESTABLISHED",
                "resolution": "NOT_DECLARED",
            },
            "by_topk": by_topk,
            "peaks": peaks,
        }
        scales.append(entry)
        if return_profile:
            profiles[str(wf)] = {
                "boundary_control": [
                    float(0.5 * (cs[int(s) - 1] + cs[int(s)])) for s in splits
                ],
                "scores": [float(v) for v in scores],
            }
    best = max(scales, key=lambda e: e["score"]) if scales else None
    out: Dict[str, Any] = {
        "mode": "local_adjacent_multiscale",
        "aggregation": aggregation,
        "topk": int(topk),
        "tie_safe": bool(tie_safe),
        "density_correction": density_correction,
        "density_correction_applied": density_applied,
        "grid_diagnostics": grid_diag,
        "sp_floor_frac": float(sp_floor_frac),
        "n": int(n),
        "n_flux": int(p),
        "scales": scales,
        "best_overall": best,
        "evaluable": bool(best),
        "non_evaluable_reason": None if best else "aucune_echelle_admissible",
        "max_separation": float(best["score"]) if best else None,
        "t0_control": best["t0_control"] if best else None,
        "boundary_control": best["boundary_control"] if best else None,
    }
    if return_profile:
        out["profiles"] = profiles
    return out

def flux_hygiene(
    flux_matrix: np.ndarray,
    control_vals: np.ndarray,
    flux_names: Optional[Sequence[str]] = None,
    jump_z: float = 20.0,
    jump_iqr: float = 0.5,
    spike_z: float = 20.0,
    spike_iqr: float = 1.0,
) -> Dict[str, Any]:
    """Hygiène flux V2.3 : sauts discontinus et spikes isolés en contrôle.

    Agrège par médiane sur valeurs uniques du contrôle, puis pour chaque flux :
    plus grand saut entre points voisins (z robuste sur les diffs et ratio à
    l'IQR du flux), plus grand spike isolé (écart à la moyenne des voisins).
    Attrape les corruptions type gap N=14 et spikes fidelity sans flagger une
    transition franche mais continue, dont les diffs voisins restent du même
    ordre que les diffs typiques du flux.
    """
    fm = np.asarray(flux_matrix, dtype=float)
    cv = np.asarray(control_vals, dtype=float)
    if fm.ndim != 2:
        raise ValueError("flux_matrix doit être 2D.")
    n, p = fm.shape
    names = (
        list(flux_names)
        if flux_names is not None
        else [f"flux_{j}" for j in range(p)]
    )
    order = np.argsort(cv, kind="mergesort")
    fs = fm[order]
    cs = cv[order]
    uniq, inverse, counts = np.unique(
        cs, return_inverse=True, return_counts=True
    )
    # médiane par valeur unique (robuste aux doublons)
    agg = np.zeros((len(uniq), p), dtype=float)
    starts = np.concatenate([[0], np.cumsum(counts)])
    for i in range(len(uniq)):
        agg[i] = np.median(fs[starts[i] : starts[i + 1]], axis=0)
    flagged: List[Dict[str, Any]] = []
    for j in range(p):
        y = agg[:, j]
        finite = np.isfinite(y)
        entry: Dict[str, Any] = {
            "flux": names[j] if j < len(names) else f"flux_{j}",
            "flux_index": int(j),
            "reasons": [],
        }
        if not np.all(finite):
            entry["reasons"].append("non_fini")
            entry["n_nonfinite_unique"] = int(np.sum(~finite))
        yf = y[finite]
        xf = uniq[finite]
        if len(yf) < 5:
            if entry["reasons"]:
                flagged.append(entry)
            continue
        iqr = float(np.quantile(yf, 0.75) - np.quantile(yf, 0.25))
        scale = iqr if iqr > 0 else float(np.std(yf))
        if scale <= 1e-300:
            entry["reasons"].append("constant")
            flagged.append(entry)
            continue
        diffs = np.diff(yf)
        med_d = float(np.median(diffs))
        mad_d = float(np.median(np.abs(diffs - med_d)))
        diff_scale = 1.4826 * mad_d
        if diff_scale <= 1e-300:
            diff_scale = float(np.quantile(np.abs(diffs - med_d), 0.75))
        diff_scale = max(diff_scale, 1e-12 * scale, 1e-300)
        k = int(np.argmax(np.abs(diffs))) if len(diffs) else 0
        jump_abs = float(abs(diffs[k])) if len(diffs) else 0.0
        jump_zscore = (
            float(min(abs(diffs[k] - med_d) / diff_scale, 1e6))
            if len(diffs)
            else 0.0
        )
        entry.update(
            {
                "jump_abs": jump_abs,
                "jump_z_robust": jump_zscore,
                "jump_iqr_ratio": float(jump_abs / scale),
                "jump_at_control": float(xf[k + 1]) if len(diffs) else None,
                "jump_from": float(yf[k]) if len(diffs) else None,
                "jump_to": float(yf[k + 1]) if len(diffs) else None,
            }
        )
        if jump_zscore > jump_z and jump_abs / scale > jump_iqr:
            entry["reasons"].append("saut_discontinu")
        if len(yf) >= 5:
            dev = yf[1:-1] - 0.5 * (yf[:-2] + yf[2:])
            med_dev = float(np.median(dev))
            mad_dev = float(np.median(np.abs(dev - med_dev)))
            dev_scale = 1.4826 * mad_dev
            if dev_scale <= 1e-300:
                dev_scale = float(np.quantile(np.abs(dev - med_dev), 0.75))
            dev_scale = max(dev_scale, 1e-12 * scale, 1e-300)
            q = int(np.argmax(np.abs(dev)))
            spike_abs = float(abs(dev[q]))
            spike_zscore = float(min(abs(dev[q] - med_dev) / dev_scale, 1e6))
            entry.update(
                {
                    "spike_abs": spike_abs,
                    "spike_z_robust": spike_zscore,
                    "spike_iqr_ratio": float(spike_abs / scale),
                    "spike_at_control": float(xf[q + 1]),
                    "spike_value": float(yf[q + 1]),
                }
            )
            if spike_zscore > spike_z and spike_abs / scale > spike_iqr:
                entry["reasons"].append("spike_isole")
        # hints nommés : fidelity/gap doivent en plus rester bornés/cohérents
        lname = str(entry["flux"]).lower()
        if ("fidelity" in lname or "chif" in lname) and scale > 0:
            ratio = float(
                np.max(np.abs(yf)) / (np.median(np.abs(yf)) + 1e-300)
            )
            entry["max_over_median_abs"] = ratio
            if (
                ratio > 100.0
                and "spike_isole" not in entry["reasons"]
                and "saut_discontinu" not in entry["reasons"]
            ):
                entry["reasons"].append("fidelity_ratio_extreme")
        if entry["reasons"]:
            entry["severity"] = float(
                max(
                    entry.get("jump_z_robust", 0.0),
                    entry.get("spike_z_robust", 0.0),
                )
            )
            flagged.append(entry)
    flagged.sort(key=lambda e: -e.get("severity", 0.0))
    dup_frac = float(1.0 - len(uniq) / n) if n else 0.0
    return {
        "n_flux": int(p),
        "n_rows": int(n),
        "n_unique_control": int(len(uniq)),
        "duplicate_control_frac": dup_frac,
        "pooled_warning": bool(dup_frac > 0.05),
        "pooled_note": (
            "Contrôle dupliqué (slices poolées) : l'agrégation par médiane "
            "peut créer des sauts artificiels ; hygiène à lire par slice."
            if dup_frac > 0.05
            else None
        ),
        "n_flagged": int(len(flagged)),
        "flagged": flagged,
        "thresholds": {
            "jump_z": jump_z,
            "jump_iqr": jump_iqr,
            "spike_z": spike_z,
            "spike_iqr": spike_iqr,
        },
    }

def _verdict_permutation(
    real: Optional[float], nulls: Sequence[float], floor: float = 0.07
) -> Tuple[str, Optional[Dict[str, Any]]]:
    """Verdict lien contre nul permutation."""
    if real is None:
        return "NON_EVALUABLE", None
    if not nulls:
        return "indéterminé", None
    arr = np.asarray(nulls, dtype=float)
    pct_under = float(np.mean((real - arr) > floor))
    p95 = float(np.quantile(arr, 0.95))
    med = float(np.median(arr))
    rank = int(1 + np.sum(arr < real))
    if real > p95 and pct_under >= 0.95:
        v = "SOLIDE"
    elif real > med and pct_under >= 0.50:
        v = "FRAGILE"
    else:
        v = "NON"
    return v, {
        "p95": p95,
        "mediane": med,
        "pct_sous_plancher": pct_under,
        "rang": rank,
        "n_nuls": int(len(arr)),
    }

def charger_tableau(
    path: Union[str, pathlib.Path],
) -> Tuple[List[str], np.ndarray]:
    """Charge un CSV sans compaction silencieuse.

    BOM toléré (utf-8-sig), lignes vides = slots NaN explicites à
    leur indice exact puis refus nommés, en-tête dupliqué/vide et
    nombre de colonnes incohérent refusés, csv strict.
    """
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f, strict=True))
    if len(rows) < 2:
        raise ValueError("CSV trop court.")
    header = rows[0]
    ncols = len(header)
    if not ncols or not all(h.strip() for h in header) or \
            len(set(header)) != ncols:
        raise ValueError("En-tête CSV dupliqué, vide ou invalide refusé")
    values, trous = [], []
    for i, r in enumerate(rows[1:], start=2):
        if not r or (len(r) == 1 and not r[0].strip() and ncols > 1):
            values.append([float("nan")] * ncols)
            trous.append(i)
        elif len(r) != ncols:
            raise ValueError(
                "Nombre de colonnes incohérent ligne %d" % i)
        else:
            row = []
            for v in r:
                if not v.strip():
                    row.append(float("nan"))
                    trous.append(i)
                else:
                    row.append(float(v))
            values.append(row)
    mat = np.asarray(values, dtype=float).reshape(-1, ncols)
    if trous or not np.all(np.isfinite(mat)):
        raise ValueError(
            "Valeurs non finies ou trous CSV sans compaction, "
            "lignes %s : refus, aucun décalage de ligne"
            % (sorted(set(trous))[:20],))
    return header, mat

def _permute_rows_null(
    n: int,
    rng: np.random.Generator,
    null_mode: str,
    block_len: Optional[int] = None,
) -> np.ndarray:
    """Génère un indice de permutation respectant le mode nul choisi."""
    if null_mode == "permute":
        return rng.permutation(n)
    if null_mode == "circular_shift":
        shift = int(rng.integers(1, max(2, n)))
        return np.roll(np.arange(n, dtype=int), shift)
    if null_mode == "block_permute":
        bl = (
            int(block_len)
            if block_len is not None
            else max(4, int(round(math.sqrt(n))))
        )
        blocks = [
            np.arange(i, min(n, i + bl), dtype=int) for i in range(0, n, bl)
        ]
        order = rng.permutation(len(blocks))
        return np.concatenate([blocks[k] for k in order])
    raise ValueError(f"null_mode inconnu : {null_mode!r}")

def flux_uniques(matrix):
    """Copies numériques exactes uniquement ; les données d'origine ne sont pas écrasées."""
    a = np.asarray(matrix, float)
    if a.ndim != 2 or not np.isfinite(a).all():
        raise ValueError("Matrice finie 2D requise")
    keep = []
    groups = []
    for j in range(a.shape[1]):
        found = next(
            (
                k
                for k, i in enumerate(keep)
                if np.array_equal(a[:, i], a[:, j])
            ),
            None,
        )
        if found is None:
            keep.append(j)
            groups.append([j])
        else:
            groups[found].append(j)
    return a[:, keep], keep, groups

def scan_threshold_maxsep(flux_matrix, control_vals, *args, **kwargs):
    """Scan maxsep Cohen-d le long du contrôle."""
    f, k, g = flux_uniques(flux_matrix)
    c = np.asarray(control_vals, float)
    if not np.isfinite(c).all():
        raise ValueError("Contrôle non fini")
    out = _scan_maxsep(f, c, *args, **kwargs)
    out.update(duplicate_groups=g, retained_original_flux_indices=k)
    for d in out.get("d_signed_top", []):
        d["flux_index"] = k[int(d["flux_index"])]
    return out

def scan_threshold_local(flux_matrix, control_vals, *args, **kwargs):
    """Scan local de séparation le long du contrôle."""
    f, k, g = flux_uniques(flux_matrix)
    c = np.asarray(control_vals, float)
    if not np.isfinite(c).all():
        raise ValueError("Contrôle non fini")
    out = _scan_local(f, c, *args, **kwargs)
    out.update(duplicate_groups=g, retained_original_flux_indices=k)
    # best_overall is the same dict object as one of scales; map it only once.
    for d in out.get("scales", []):
        d["top_flux_indices"] = [k[int(i)] for i in d["top_flux_indices"]]
    return out

def groupe_controle(ctrl, flux):
    """Nul lisse : moyenne de niveau, somme dans un ordre canonique.
    L'incertitude intra-niveau est hors modèle ; pas de réplication inventée.
    """
    c = np.asarray(ctrl, float)
    f = np.asarray(flux, float)
    if not np.isfinite(c).all() or not np.isfinite(f).all():
        raise ValueError("Valeurs non finies")
    ux, inv, counts = np.unique(c, return_inverse=True, return_counts=True)
    g = np.array(
        [np.mean(np.sort(f[inv == i], axis=0), axis=0) for i in range(len(ux))]
    )
    return (
        ux,
        g,
        {
            "n_rows": len(c),
            "n_levels": len(ux),
            "counts": counts.tolist(),
            "status": (
                "grouped_level_mean" if len(c) != len(ux) else "unique_levels"
            ),
            "within_level_variance_not_modelled": True,
        },
    )

@lru_cache(maxsize=8)
def _poids_lissage(control_tuple, bandwidth_frac):
    """Poids de lissage physique selon bande passante."""
    c = np.asarray(control_tuple, float)
    z = (c - c.min()) / np.ptp(c)
    dx = z[None, :] - z[:, None]
    w = np.exp(-0.5 * (dx / bandwidth_frac) ** 2)
    s0 = w.sum(1)
    s1 = (w * dx).sum(1)
    s2 = (w * dx * dx).sum(1)
    den = s0 * s2 - s1 * s1
    W = np.divide(
        w * (s2[:, None] - dx * s1[:, None]),
        den[:, None],
        out=w / s0[:, None],
        where=den[:, None]
        > np.finfo(float).eps
        * s0[:, None]
        * np.maximum(s2[:, None], np.finfo(float).tiny),
    )
    W.setflags(write=False)
    return W

def lissage_physique(flux, control, bandwidth_frac=0.18):
    """Régression locale linéaire gaussienne sur coordonnées physiques.
    Pour grands tableaux, calcule ligne à ligne afin de borner la mémoire.
    Le cache ne contient que les coordonnées et poids, jamais les flux.
    """
    f = np.asarray(flux, float)
    c = np.asarray(control, float)
    if not 0 < bandwidth_frac <= 1:
        raise ValueError("bandwidth_frac invalide")
    if len(c) < 4 or np.ptp(c) <= 0:
        return f.copy()
    if len(c) <= 512:
        return _poids_lissage(tuple(c), float(bandwidth_frac)) @ f
    z = (c - c.min()) / np.ptp(c)
    out = np.empty_like(f)
    for i, v in enumerate(z):
        dx = z - v
        w = np.exp(-0.5 * (dx / bandwidth_frac) ** 2)
        s0 = w.sum()
        s1 = w @ dx
        s2 = w @ (dx * dx)
        den = s0 * s2 - s1 * s1
        ww = (
            w * (s2 - dx * s1) / den
            if den > np.finfo(float).eps * s0 * max(s2, np.finfo(float).tiny)
            else w / s0
        )
        out[i] = ww @ f
    return out

def smooth_surrogate_matrix(
    flux_matrix,
    control_vals,
    rng,
    method="block",
    smooth_window=31,
    block_len=None,
    residualize=False,
    bandwidth_frac=0.18,
    block_frac=0.15,
):
    """Nul exploratoire à largeur physique fixe. Ties agrégés avant cet appel.
    Bloc : résidu interpolé et rééchantillonné en intervalles de largeur fixe.
    Phase : grille uniforme interpolée, Fourier, retour vers contrôle original.
    Ne garantit ni marginales ni covariance exactes. smooth_window/block_len historiques
    ne sont plus utilisés : préférer bandwidth_frac et block_frac.
    """
    if method not in ("block", "phase", "circular_shift"):
        raise ValueError("mode nul inconnu")
    if not 0 < block_frac <= 1:
        raise ValueError("block_frac invalide")
    f = np.asarray(flux_matrix, float)
    c = np.asarray(control_vals, float)
    order = np.argsort(c)
    fs = f[order]
    cs = c[order]
    n = len(cs)
    if n < 4 or np.ptp(cs) == 0:
        return f.copy()
    if np.any(np.diff(cs) <= 0):
        raise ValueError("Nul lisse: niveaux distincts requis")
    z = (cs - cs[0]) / np.ptp(cs)
    trend = lissage_physique(fs, cs, bandwidth_frac)
    resid = fs - trend
    if method == "phase":
        grid = np.linspace(0, 1, n)
        R = np.column_stack(
            [np.interp(grid, z, resid[:, j]) for j in range(resid.shape[1])]
        )
        F = np.fft.rfft(R, axis=0)
        phase = np.exp(1j * rng.uniform(0, 2 * np.pi, F.shape))
        phase[0] = 1
        if n % 2 == 0:
            phase[-1] = np.where(rng.random(F.shape[1]) < 0.5, -1, 1)
        rr = np.fft.irfft(F * phase, n=n, axis=0)
        rs = np.column_stack(
            [np.interp(z, grid, rr[:, j]) for j in range(rr.shape[1])]
        )
    else:
        if method == "circular_shift":
            src = (z + rng.uniform()) % 1
        else:
            blocks = np.minimum(
                np.floor(z / block_frac).astype(int),
                int(np.ceil(1 / block_frac)) - 1,
            )
            starts = rng.uniform(0, 1, size=int(blocks.max()) + 1)
            src = (starts[blocks] + z - blocks * block_frac) % 1
        # periodic interpolation with a well-defined endpoints convention,
        # average endpoint residuals before wrapping rather than duplicate x=0.
        rz = z[:-1]
        rv = resid[:-1].copy()
        rv[0] = (resid[0] + resid[-1]) / 2
        rs = np.column_stack(
            [
                np.interp(src, rz, rv[:, j], period=1.0)
                for j in range(rv.shape[1])
            ]
        )
    s = trend + rs
    if residualize:
        s = s - lissage_physique(s, cs, bandwidth_frac)
    out = np.empty_like(s)
    out[order] = s
    return out

def axe_externe(
    csv_or_table: Union[str, pathlib.Path, Tuple[List[str], np.ndarray]],
    control: str,
    seed: int = 0,
    n_nulls: int = 200,
    scan_mode: str = "uniform",
    null_mode: str = "smooth_surrogate",
    compare_harmonic: bool = False,
    rotations: bool = False,
    n_iter: int = 80,
    aggregation: str = "mean",
    topk: int = AXE_TOPK_DEFAULT,
    exhaustive: bool = False,
    detail_top: int = AXE_DETAIL_TOP_DEFAULT,
    min_group_frac: float = AXE_MIN_GROUP_FRAC_DEFAULT,
    tie_safe: bool = True,
    density_correction: str = AXE_DENSITY_CORRECTION_DEFAULT,
    local_scan: bool = True,
    hygiene: bool = True,
    surrogate_residualize: bool = False,
    bandwidth_frac: float = 0.18,
    block_frac: float = 0.15,
    jobs: int = 1,
) -> Dict[str, Any]:
    """Détection de rupture sur axe externe 100 % EN MÉMOIRE (zéro fichier disque).

    V2.2.0 : aggregation='topk', exhaustive=True, détail signé des flux
    dominants à t0.
    V2.3.0 : tie_safe, garde densité de grille (inverse_density par défaut),
    edge_flag, métriques plateau, scan local adjacent multi-échelle calibré
    par les mêmes nulls, hygiène flux du contrôle principal, nulls surrogate
    lisses.

    null_mode:
      - 'permute'        : permutation i.i.d. des lignes entières (null894 strict)
      - 'circular_shift' : décalage circulaire préservant l'autocorrélation
      - 'block_permute'  : permutation par blocs préservant la structure locale
      - 'smooth_surrogate'       : tendance lisse conservée, résidu en blocs
                                   circulaires conjoints (sans rupture alignée)
      - 'smooth_surrogate_phase' : idem, résidu en randomisation de phase
    surrogate_residualize=True : les surrogates sont re-résidualisés avant
    scan (procédure phase 3 pour un score résiduel observé ; dans ce cas la
    matrice fournie doit être la matrice brute, et le score réel rapporté
    reste celui de la matrice fournie).
    Avec `rotations=True`, applique la correction FDR Benjamini-Hochberg.
    """
    if isinstance(jobs, bool) or not isinstance(jobs, int) or jobs < 1:
        raise ValueError("jobs entier positif requis")
    null_modes = (
        "permute",
        "circular_shift",
        "block_permute",
        "smooth_surrogate",
        "smooth_surrogate_phase",
    )
    if null_mode not in null_modes:
        raise ValueError(
            f"null_mode invalide : {null_mode!r} (attendu {null_modes})"
        )
    if density_correction not in AXE_DENSITY_CORRECTIONS:
        raise ValueError(
            f"density_correction invalide : {density_correction!r}"
        )
    if surrogate_residualize and not null_mode.startswith("smooth_surrogate"):
        raise ValueError(
            "Résidualisation uniquement pour nul lisse, même filtre réel/nul"
        )
    t0 = time.perf_counter()
    if isinstance(csv_or_table, tuple):
        header, mat = csv_or_table
        src_label = "<in-memory>"
    else:
        header, mat = charger_tableau(csv_or_table)
        src_label = str(csv_or_table)
    mat = np.asarray(mat, dtype=float)
    if (
        header.count(control) != 1
        or len(set(header)) != len(header)
        or mat.ndim != 2
        or mat.shape[1] != len(header)
    ):
        raise ValueError("En-tête unique, contrôle et matrice alignés requis")
    if not np.isfinite(mat).all():
        raise ValueError("Valeurs non finies: refus sans compaction")

    controls = [control] + (
        [c for c in header if c != control] if rotations else []
    )
    results: Dict[str, Any] = {}
    hygiene_principal: Optional[Dict[str, Any]] = None
    for ctrl in controls:
        c_idx = header.index(ctrl)
        f_idx = [i for i in range(len(header)) if i != c_idx]
        ctrl_vec = mat[:, c_idx]
        flux_mat = mat[:, f_idx]
        flux_names = [header[i] for i in f_idx]
        if hygiene and ctrl == control:
            hygiene_principal = flux_hygiene(flux_mat, ctrl_vec, flux_names)
        flux_mat, keep, dups = flux_uniques(flux_mat)
        duplicate_names = [[flux_names[i] for i in g] for g in dups]
        flux_names = [flux_names[i] for i in keep]
        grouping = None
        if null_mode.startswith("smooth_surrogate"):
            # Pooling replicates cannot invent an admissible split if the raw
            # measurement support failed the original minimum group rule.
            n_raw = len(ctrl_vec)
            lo_raw = max(6, int(min_group_frac * n_raw))
            raw_splits = _admissible_splits(
                np.sort(ctrl_vec), lo_raw, n_raw - lo_raw, tie_safe=tie_safe
            )
            if len(raw_splits) == 0:
                grouping = {
                    "status": "raw_control_no_admissible_split",
                    "n_rows": n_raw,
                    "n_levels": int(len(np.unique(ctrl_vec))),
                    "grouping_not_applied": True,
                }
            else:
                ctrl_vec, flux_mat, grouping = groupe_controle(
                    ctrl_vec, flux_mat
                )
        observed_mat = (
            flux_mat - lissage_physique(flux_mat, ctrl_vec, bandwidth_frac)
            if surrogate_residualize
            else flux_mat
        )

        def _null_matrix(rng_n: np.random.Generator) -> np.ndarray:
            if null_mode.startswith("smooth_surrogate"):
                method = "phase" if null_mode.endswith("_phase") else "block"
                return smooth_surrogate_matrix(
                    flux_mat,
                    ctrl_vec,
                    rng_n,
                    method=method,
                    residualize=bool(surrogate_residualize),
                    bandwidth_frac=bandwidth_frac,
                    block_frac=block_frac,
                )
            perm = _permute_rows_null(
                len(flux_mat), rng_n, null_mode=null_mode
            )
            return flux_mat[perm]

        def _eval_mode(mode_name: str) -> Dict[str, Any]:
            exh = bool(exhaustive and mode_name == "uniform")
            scan_kw = dict(
                aggregation=aggregation,
                topk=topk,
                exhaustive=exh,
                detail_top=detail_top,
                min_group_frac=min_group_frac,
                tie_safe=tie_safe,
                density_correction=density_correction,
            )
            real_res = scan_threshold_maxsep(
                observed_mat,
                ctrl_vec,
                scan_mode=mode_name,
                n_iter=n_iter,
                seed=seed,
                **scan_kw,
            )
            real = real_res["max_separation"]
            local_real = None
            if local_scan:
                local_real = scan_threshold_local(
                    observed_mat,
                    ctrl_vec,
                    aggregation=aggregation,
                    topk=topk,
                    tie_safe=tie_safe,
                    density_correction=density_correction,
                )
                for entry in local_real.get("scales", []):
                    entry["top_fluxes"] = [
                        flux_names[j]
                        for j in entry.get("top_flux_indices", [])
                    ]
                if local_real.get("best_overall"):
                    bo = local_real["best_overall"]
                    bo["top_fluxes"] = [
                        flux_names[j] for j in bo.get("top_flux_indices", [])
                    ]
            null_scores: List[float] = []
            null_local_scores: List[float] = []
            _moments_null_audit = []
            if real is not None:

                def _one_null(s):
                    rng_n = np.random.default_rng(s)
                    null_mat = _null_matrix(rng_n)
                    nr = scan_threshold_maxsep(
                        null_mat,
                        ctrl_vec,
                        scan_mode=mode_name,
                        n_iter=n_iter,
                        seed=s,
                        **{**scan_kw, "detail_top": 0},
                    )
                    local_value = None
                    _moments_local_contract = None
                    if local_scan:
                        nl = scan_threshold_local(
                            null_mat,
                            ctrl_vec,
                            aggregation=aggregation,
                            topk=topk,
                            tie_safe=tie_safe,
                            density_correction=density_correction,
                        )
                        local_value = nl["max_separation"]
                        _moments_local_contract = [
                            {
                                "window_n": sc["window_n"],
                                "numeric_contract": sc.get(
                                    "s61_numeric_contract"
                                ),
                            }
                            for sc in nl.get("scales", [])
                        ]
                    return (
                        nr["max_separation"],
                        local_value,
                        {
                            "seed": int(s),
                            "global_score": nr["max_separation"],
                            "local_score": local_value,
                            "global_contract": nr.get("s61_numeric_contract"),
                            "local_contract": _moments_local_contract,
                        },
                    )

                seeds = range(seed, seed + n_nulls)
                if jobs == 1:
                    pairs = list(map(_one_null, seeds))
                else:
                    with ThreadPoolExecutor(max_workers=jobs) as pool:
                        pairs = list(pool.map(_one_null, seeds))
                null_scores.extend(
                    float(x) for x, _, _ in pairs if x is not None
                )
                null_local_scores.extend(
                    float(y) for _, y, _ in pairs if y is not None
                )
                _moments_null_audit = [a for _, _, a in pairs]
            verdict, stats = _verdict_permutation(real, null_scores)
            w = (
                float(
                    np.mean([1.0 if nv < real else 0.0 for nv in null_scores])
                )
                if real is not None and null_scores
                else None
            )
            p_emp = (
                float(
                    (1 + sum(1 for nv in null_scores if nv >= real))
                    / (len(null_scores) + 1)
                )
                if real is not None and null_scores
                else None
            )
            top_fluxes = []
            for det in real_res.get("d_signed_top", []):
                j = int(det["flux_index"])
                top_fluxes.append(
                    {
                        "flux": (
                            flux_names[j]
                            if 0 <= j < len(flux_names)
                            else str(j)
                        ),
                        **{
                            kk: det[kk]
                            for kk in (
                                "d_signed",
                                "d_abs",
                                "pre_mean",
                                "post_mean",
                                "delta_mean",
                                "direction",
                                "mean_sign_flip",
                            )
                        },
                    }
                )
            out: Dict[str, Any] = {
                "scan_mode": mode_name,
                "null_mode": null_mode,
                "aggregation": aggregation,
                "topk": real_res.get("topk"),
                "exhaustive": bool(real_res.get("exhaustive", False)),
                "tie_safe": bool(tie_safe),
                "density_correction": density_correction,
                "density_correction_applied": real_res.get(
                    "density_correction_applied"
                ),
                "grid_diagnostics": real_res.get("grid_diagnostics"),
                "evaluable": bool(real_res.get("evaluable", real is not None)),
                "non_evaluable_reason": real_res.get("non_evaluable_reason"),
                "maxsep_reel": real,
                "s61_numeric_audit": {
                    "observed_global": real_res.get("s61_numeric_contract"),
                    "nulls": _moments_null_audit,
                    "scope": "SAME_STABLE_METHOD_FOR_OBSERVED_AND_NULLS",
                },
                "t0_pct": real_res["t0_pct"],
                "t0_mass_pct": real_res.get("t0_mass_pct"),
                "t0_control": real_res["t0_control"],
                "boundary_control": real_res.get("boundary_control"),
                "pre_control_max": real_res.get("pre_control_max"),
                "post_control_min": real_res.get("post_control_min"),
                "split_idx": real_res.get("split_idx"),
                "n_candidates": real_res.get("n_candidates"),
                "n_admissible": real_res.get("n_admissible"),
                "edge_flag": real_res.get("edge_flag"),
                "edge_side": real_res.get("edge_side"),
                "candidate_edge_flag": real_res.get("candidate_edge_flag"),
                "profile_metrics": real_res.get("profile_metrics"),
                "width90": real_res.get("width90"),
                "width95": real_res.get("width95"),
                "drop_pm_0p05": real_res.get("drop_pm_0p05"),
                "plateau_flag": real_res.get("plateau_flag"),
                "score_mean_abs_at_t0": real_res.get("score_mean_abs_at_t0"),
                "score_topk_at_t0": real_res.get("score_topk_at_t0"),
                "top_fluxes": top_fluxes,
                "sign_summary": real_res.get("sign_summary"),
                "verdict": verdict,
                "stats": stats,
                "p_empirique_sup": p_emp,
                "poids_evidence": w,
                "controle_jamais_analyse": True,
                "copies_exactes_par_groupe": duplicate_names,
                "grouping": grouping,
                "nul_exploratoire": True,
                "residualize_real_and_null": bool(surrogate_residualize),
                "bandwidth_frac_physical": (
                    bandwidth_frac
                    if null_mode.startswith("smooth_surrogate")
                    else None
                ),
                "block_frac_physical": (
                    block_frac
                    if null_mode.startswith("smooth_surrogate")
                    else None
                ),
            }
            if local_scan and local_real is not None:
                lverdict, lstats = _verdict_permutation(
                    local_real["max_separation"], null_local_scores
                )
                out["local_scan"] = {
                    **local_real,
                    "verdict": lverdict,
                    "stats": lstats,
                    "p_empirique_sup": (
                        float(
                            (
                                1
                                + sum(
                                    1
                                    for nv in null_local_scores
                                    if nv >= local_real["max_separation"]
                                )
                            )
                            / (len(null_local_scores) + 1)
                        )
                        if local_real["max_separation"] is not None
                        and null_local_scores
                        else None
                    ),
                }
            return out

        res_main = _eval_mode(scan_mode)
        if compare_harmonic:
            alt = "harmonic" if scan_mode == "uniform" else "uniform"
            res_main["ablation_comparative"] = _eval_mode(alt)
        results[ctrl] = res_main

    if len(controls) > 1:
        eval_controls = [
            c for c in controls if results[c]["p_empirique_sup"] is not None
        ]
        qvals = benjamini_hochberg(
            [results[c]["p_empirique_sup"] for c in eval_controls]
        )
        for c in controls:
            results[c]["q_bh"] = None
        for c, qv in zip(eval_controls, qvals):
            results[c]["q_bh"] = float(qv)

    return {
        "mode": "axe-externe-memoire",
        "version": VERSION,
        "source": src_label,
        "controle_principal": control,
        "scan_mode_defaut": scan_mode,
        "aggregation": aggregation,
        "topk": int(topk),
        "exhaustive": bool(exhaustive),
        "min_group_frac": float(min_group_frac),
        "tie_safe": bool(tie_safe),
        "density_correction": density_correction,
        "local_scan": bool(local_scan),
        "null_mode": null_mode,
        "rotations": bool(rotations),
        "n_nuls_par_controle": int(n_nulls),
        "hygiene_principal": hygiene_principal,
        "ecritures_disque_temporaires": 0,
        "duree_s": round(time.perf_counter() - t0, 4),
        "resultats": results,
    }
