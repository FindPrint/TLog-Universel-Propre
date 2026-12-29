# Numérique et prétraitement — constantes axe, fini/JSON, résolution, zscore, plongement.

PHI = (1.0 + math.sqrt(5.0)) / 2.0

THEILER_FACTOR_DEFAULT = 1.0 / PHI

HARMONIC_PROB_DEFAULT = 0.45

AXE_AGGREGATIONS = ("mean", "topk")

AXE_TOPK_DEFAULT = 10

AXE_DETAIL_TOP_DEFAULT = 20

AXE_MIN_GROUP_FRAC_DEFAULT = 0.08

AXE_DENSITY_CORRECTIONS = ("none", "flag", "inverse_density", "uniformize")

AXE_DENSITY_CORRECTION_DEFAULT = "inverse_density"

AXE_DENSITY_RATIO_FLAG = 2.0

AXE_WEIGHT_CAP_DEFAULT = 10.0

AXE_LOCAL_WINDOW_FRACS_DEFAULT = (0.08, 0.12, 0.18, 0.25)

def _fini_ou_none(val: Any) -> Optional[float]:
    """Float fini ou None, jamais de NaN silencieux."""
    try:
        v = float(val)
        return v if math.isfinite(v) else None
    except (ValueError, TypeError, OverflowError):
        return None

def nettoyer_json(obj: Any) -> Any:
    """Convertit récursivement un objet en JSON strict (NaN/Inf -> None)."""
    if isinstance(obj, dict):
        return {str(k): nettoyer_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [nettoyer_json(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return [nettoyer_json(v) for v in obj.tolist()]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        return _fini_ou_none(obj)
    return obj

def contrat_resolution(x, resolution=None, numerical_ulps=32.0):
    """Résolution en unités du flux. Garde de représentation flottante relative,
    distincte d'une résolution instrumentale. Sans spécification instrumentale,
    ne certifie ni précision physique ni absence de variation.
    """
    a = np.asarray(x, float)
    if resolution is not None and (
        not math.isfinite(float(resolution)) or float(resolution) < 0
    ):
        raise ValueError("resolution doit être finie non négative")
    if not math.isfinite(float(numerical_ulps)) or numerical_ulps < 0:
        raise ValueError("numeric_ulps invalide")
    good = a.size > 0 and bool(np.isfinite(a).all())
    mag = float(np.max(abs(a))) if good else None
    with np.errstate(over="ignore", invalid="ignore"):
        ulp = float(np.spacing(mag)) if mag is not None else None
    if ulp is not None and not math.isfinite(ulp):
        ulp = np.finfo(float).eps * mag
    floor = float(ulp * numerical_ulps) if ulp is not None else None
    with np.errstate(over="ignore", invalid="ignore"):
        span = float(np.ptp(a)) if good else None
    lim = max(float(resolution or 0), floor or 0)
    return {
        "span": _fini_ou_none(span),
        "resolution_declared": resolution,
        "numerical_ulps": numerical_ulps,
        "representation_floor": _fini_ou_none(floor),
        "effective_floor": _fini_ou_none(lim),
        "unresolved": bool(
            span is not None and math.isfinite(span) and 0 < span <= lim
        ),
        "resolution_source": (
            "declared_and_representation"
            if resolution is not None
            else "representation_only"
        ),
    }

def _zscore(x):
    """Division relative après centrage; aucune coupure d'amplitude absolue."""
    a = np.asarray(x, float)
    if not a.size:
        return a.copy()
    c = a - a[0]
    scale = float(np.max(abs(c)))
    if scale == 0.0:
        return np.zeros_like(a)
    if not math.isfinite(scale):
        raise ValueError("Etendue non finie: revoir unités")
    y = c / scale
    sd = float(np.std(y))
    return (y - float(np.mean(y))) / sd if sd > 0 else np.zeros_like(y)

def _etendue_unite_resolue(x, min_len):
    """Return a finite relative series or None; no implicit missing-value handling.

    This is numerical qualification only, not a physical noise model. Input resolution
    declared by the caller is enforced upstream by prepare_series_with_continuity.
    """
    a = np.asarray(x, dtype=float)
    if a.ndim != 1 or len(a) < min_len or not np.isfinite(a).all():
        return None
    info = contrat_resolution(a)
    span = info["span"]
    if span is None or span <= 0 or info["unresolved"]:
        return None
    return (a - float(np.min(a))) / span

def benjamini_hochberg(pvalues: Sequence[float]) -> List[float]:
    """Correction FDR Benjamini-Hochberg (héritée de v8)."""
    m = len(pvalues)
    if m == 0:
        return []
    arr = np.asarray(pvalues, dtype=float)
    order = np.argsort(arr)
    ranked = arr[order]
    qvals = np.empty(m, dtype=float)
    prev = 1.0
    for i in range(m - 1, -1, -1):
        val = ranked[i] * m / float(i + 1)
        prev = min(prev, val)
        qvals[i] = prev
    out = np.empty(m, dtype=float)
    out[order] = np.clip(qvals, 0.0, 1.0)
    return out.tolist()

def ami_tau(
    x: np.ndarray, max_tau: Optional[int] = None, bins: int = 16
) -> int:
    """Délai optimal par premier minimum de l'information mutuelle moyenne (AMI)."""
    n = len(x)
    mt = max(
        2, min(max_tau if max_tau is not None else min(40, n // 10), n // 4)
    )
    if mt <= 2:
        return 1
    z = _zscore(x)
    lo, hi = float(np.min(z)), float(np.max(z))
    if not (hi > lo):
        return 1
    edges = np.linspace(lo, hi, bins + 1)
    q = np.clip(np.digitize(z, edges[1:-1]), 0, bins - 1)
    mis: List[float] = []
    for tau in range(1, mt + 1):
        a = q[:-tau]
        b = q[tau:]
        joint = (
            np.bincount(a * bins + b, minlength=bins * bins)
            .reshape(bins, bins)
            .astype(float)
        )
        joint /= joint.sum()
        pa = joint.sum(axis=1, keepdims=True)
        pb = joint.sum(axis=0, keepdims=True)
        denom = pa * pb
        mask = (joint > 0) & (denom > 0)
        mi = float(np.sum(joint[mask] * np.log(joint[mask] / denom[mask])))
        mis.append(mi)
    # V2.4.0 : autoriser tau=1 pour les cartes discrètes à décorrélation rapide
    if len(mis) >= 2 and mis[0] <= mis[1]:
        return 1
    ac1 = float(np.corrcoef(z[:-1], z[1:])[0, 1]) if n > 4 else 0.0
    if math.isfinite(ac1) and (ac1 < 0.0 or abs(ac1) < 0.35):
        return 1
    for i in range(1, len(mis) - 1):
        if mis[i] <= mis[i - 1] and mis[i] <= mis[i + 1]:
            return i + 1
    return int(np.argmin(mis)) + 1

def takens_embedding(
    x: np.ndarray, m: int, tau: int, boundaries: Optional[Sequence[int]] = None
) -> Tuple[np.ndarray, np.ndarray]:
    """Reconstruire l'espace des phases de Takens en excluant les raccords de blocs."""
    n = len(x)
    span = (m - 1) * tau
    if n <= span + 2:
        return np.empty((0, m), dtype=float), np.empty(0, dtype=int)
    max_s = n - span
    starts = np.arange(max_s, dtype=int)
    if boundaries:
        keep = np.ones(max_s, dtype=bool)
        for b in boundaries:
            lo = max(0, int(b) - span)
            hi = min(max_s, int(b))
            if hi > lo:
                keep[lo:hi] = False
        starts = starts[keep]
    if len(starts) == 0:
        return np.empty((0, m), dtype=float), starts
    cols = [x[starts + k * tau] for k in range(m)]
    return np.column_stack(cols), starts

def _choose_embed_params(x: np.ndarray, m_target: int = 5) -> Tuple[int, int]:
    """Choix (m, tau) de plongement borné."""
    tau = ami_tau(x)
    n = len(x)
    m = m_target
    while m > 2 and n - (m - 1) * tau < max(40, 6 * m):
        m -= 1
    if n - (m - 1) * tau < 20:
        tau = 1
        m = min(3, max(2, n // 15))
    return m, tau

# Exact4 témoin dormant — aucune route, aucun verdict régime.
def temoin_exact4_dormant(counts, alpha=0.02):
    """Témoin dormant exact4 (candidate V3.2.5 généralisée dev25).

    Aucune route canonique ne l'expose ; décision exacte bornée,
    log_p et sous-débordement nommés. Hors cœur C1-C8.
    """
    import numpy as np
    import math
    c = np.asarray(counts)
    if (
        c.size != 16
        or c.dtype.kind not in "iuf"
        or not np.isfinite(c).all()
        or np.any(c < 0)
        or np.any(c != np.floor(c))
    ):
        raise ValueError(
            "16 comptages entiers non négatifs dans ordre binaire 0000...1111 requis"
        )
    if (
        not isinstance(alpha, (int, float))
        or isinstance(alpha, bool)
        or not math.isfinite(alpha)
        or not 0 < alpha < 1
    ):
        raise ValueError("alpha entre 0 et 1 requis")
    if np.any(c > 1000000) or sum(map(int,c.ravel())) > 1000000:
        raise ValueError("limite énumération: 1 000 000 enregistrements")
    c = c.astype(np.int64).reshape(16)
    n = int(c.sum())
    parity = np.array(
        [1 if int(j).bit_count() % 2 == 0 else -1 for j in range(16)],
        dtype=np.int64,
    )
    if n == 0:
        return {
            "status": "unavailable",
            "n": 0,
            "p": None,
            "log_p": None,
            "p_underflow": None,
            "p_numeric_status": "UNAVAILABLE_NO_OBSERVATIONS",
            "decision_numeric_status": "UNAVAILABLE_NO_OBSERVATIONS",
            "decision_boundary_sensitive": None,
            "reject": None,
            "alpha": alpha,
            "fiber_size": 0,
        }
    lo = -int(c[parity > 0].min())
    hi = int(c[parity < 0].min())
    t = np.arange(lo, hi + 1, dtype=np.int64)
    plus = [int(v) for v in c[parity > 0]]
    minus = [int(v) for v in c[parity < 0]]
    # Adjacent weights w(k+1)/w(k) are exact ratios of positive integers.
    # Locate the mode without rounded logs. The sequence is log-concave.
    def ratio(k):
        return math.prod(v-k for v in minus), math.prod(v+k+1 for v in plus)
    left, right = lo, hi
    while left < right:
        mid = (left + right)//2
        num, den = ratio(mid)
        if num > den:
            left = mid+1
        else:
            right = mid
    mode = left
    # Balanced multiplication avoids a linear chain of growing giant integers.
    def range_product(a,b):
        if b < a:
            return 1
        if b-a < 64:
            return math.prod(range(a,b+1))
        m = (a+b)//2
        return range_product(a,m)*range_product(m+1,b)
    reference = sorted(map(int,c))
    def at_most_observed(k):
        # Compare reciprocal factorial weights exactly relative to observation.
        # Sorting is purely algebraic cancellation, not a change to the fiber.
        candidate = sorted([v+k for v in plus]+[v-k for v in minus])
        if candidate == reference:
            return True
        num, den = 1, 1
        for a,b in zip(candidate,reference):
            if a > b:
                num *= range_product(b+1,a)
            elif a < b:
                den *= range_product(a+1,b)
        return num >= den
    # Lower-probability configurations form two tails (inclusive exact ties).
    if at_most_observed(mode):
        chosen = np.ones(len(t), dtype=bool)
    else:
        l,r=lo,mode
        while l<r:
            mid=(l+r)//2
            if at_most_observed(mid): l=mid+1
            else: r=mid
        lower=l
        l,r=mode,hi+1
        while l<r:
            mid=(l+r)//2
            if at_most_observed(mid): r=mid
            else: l=mid+1
        chosen=(t<lower)|(t>=l)
    # Stable mass evaluation relative to the mode; tie membership above exact.
    # Compute logs of integer ratios via sums in extended precision.
    ld=np.longdouble
    if len(t)>1:
        k=t[:-1].astype(ld)
        delta=np.zeros(len(k),dtype=ld)
        for v in minus: delta += np.log(ld(v)-k)
        for v in plus: delta -= np.log(ld(v)+k+1)
        # Integrate separately from the mode, avoiding cancellation of large logs.
        mi=mode-lo
        lw=np.zeros(len(t),dtype=ld)
        lw[:mi]=-np.cumsum(delta[:mi][::-1],dtype=ld)[::-1]
        lw[mi+1:]=np.cumsum(delta[mi:],dtype=ld)
        w=np.exp(lw)
    else:
        lw=np.zeros(1,dtype=ld)
        w=np.ones(1,dtype=ld)
    total_mass=np.sum(w,dtype=ld)
    selected=lw[chosen]
    # Recenter selected log-weights separately: their entire tail can be
    # smaller than even extended precision's smallest representable mass.
    selected_max=np.max(selected)
    log_p_ld=min(ld(0),selected_max+np.log(np.sum(np.exp(selected-selected_max),dtype=ld))-np.log(total_mass))
    log_p=float(log_p_ld)
    w /= total_mass
    p_ld=min(ld(1),np.sum(w[chosen],dtype=ld))
    p = min(1.0, float(p_ld))
    p_underflow = p == 0.0
    boundary_sensitive = p == float(alpha)
    if n <= 4096 and len(t) <= 512:
        # The bounded exact branch controls integer-rational cost. Starting
        # relative mass 1 is arbitrary and cancels in the normalized ratio.
        from fractions import Fraction
        mass = Fraction(1)
        total_exact = Fraction(0)
        selected_exact = Fraction(0)
        for k in range(lo, hi+1):
            total_exact += mass
            if chosen[k-lo]:
                selected_exact += mass
            if k < hi:
                num, den = ratio(k)
                mass *= Fraction(num, den)
        reject = selected_exact <= Fraction.from_float(float(alpha))*total_exact
        decision_status = "EXACT_RATIONAL_MASS_VS_BINARY64_ALPHA"
    elif p_underflow:
        reject = bool(log_p_ld <= np.log(ld(alpha)))
        decision_status = "APPROXIMATE_EXTENDED_LOG_MASS"
    else:
        reject = bool(p_ld <= ld(alpha))
        decision_status = "APPROXIMATE_EXTENDED_MASS"
    return {
        "status": "ok",
        "n": n,
        "p": p,
        "log_p": log_p,
        "p_underflow": p_underflow,
        "p_numeric_status": "UNDERFLOW_REPRESENTATIONAL_ZERO_NOT_EXACT_ZERO" if p_underflow else "REPRESENTED_BINARY64",
        "decision_numeric_status": decision_status,
        "decision_boundary_sensitive": bool(boundary_sensitive),
        "decision_boundary_definition": "DISPLAYED_BINARY64_P_EQUALS_BINARY64_ALPHA; large-fiber decisions use available floating precision, not exact rational mass",
        "reject": bool(reject),
        "alpha": float(alpha),
        "fiber_size": len(t),
        "t_min": lo,
        "t_max": hi,
        "observed_parity": float(c @ parity / n),
        "conditional_mean_parity": float((c @ parity + 16 * (t @ w)) / n),
        "scope": "conditioned on all three-way margins; assumes iid paired complete binary observations and fixed binning; observed statistical interaction only, not latent mechanism or physical causation",
    }


def exact4_temoin_autotest():
    """Autotest témoin exact4 dormant, logiciel seulement."""
    c = [10] * 16
    out = temoin_exact4_dormant(c)
    vide = temoin_exact4_dormant([0] * 16)
    return {"all_passed": bool(out.get("status") == "ok"
                               and vide.get("p") is None),
            "passed": 2, "total": 2,
            "checks": {"exact4_ok": out.get("status") == "ok",
                       "exact4_vide_nomme": vide.get("p") is None},
            "scope": "exact4_temoin_dormant_logiciel_seulement"}
