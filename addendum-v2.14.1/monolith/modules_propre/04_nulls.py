# Nulls C7/C8, primitives — IAAFT, séries nulles, rang contre nul.

def iaaft(
    x: np.ndarray, rng: np.random.Generator, max_iter: int = 100
) -> np.ndarray:
    """Surrogate IAAFT : marginales exactes par rang, spectre approximatif."""
    n = len(x)
    x_sorted = np.sort(x)
    amp_ref = np.abs(np.fft.rfft(x))
    y = rng.permutation(x)
    for _ in range(max_iter):
        y_fft = np.fft.rfft(y)
        phase = np.angle(y_fft)
        z = np.fft.irfft(amp_ref * np.exp(1j * phase), n=n)
        order = np.argsort(z)
        y_new = np.empty_like(x_sorted)
        y_new[order] = x_sorted
        converged = np.array_equal(y_new, y)
        y = y_new
        if converged:
            break
    return y

NULLS_DEFAUT = ("blanc", "fbm_h05", "iaaft", "permutation")

# Nulls cascade sélectionnables (--nulls), génériques, aucun domaine.
# Défaut sûr pour un axe ordonné : sans permutation brute, qui exige
# une échangeabilité IID déclarée explicitement. blocs (permutation
# circulaire par blocs) et residus (permutation des résidus d'une
# tendance lisse) préservent une structure déclarée : pas d'IID requis.
NULLS_CASCADE_AUTORISES = ("blanc", "permutation", "fbm_h05",
                           "iaaft", "blocs", "residus")
NULLS_CASCADE_DEFAUT = ("iaaft", "blanc", "fbm_h05")
NULLS_CASCADE_ALIAS = {"fbm": "fbm_h05",
                       "permutation_blocs": "blocs",
                       "permutation_residus": "residus",
                       "résidus": "residus"}
# Nuls de permutation brute des lignes/valeurs : IID déclaré exigé.
# Les permutations structurées (blocs, résidus) n'en font pas partie.
NULLS_PERMUTATION_BRUTE = frozenset({
    "permutation", "permutation_lien", "permutation_rotations",
    "permutation_rotations_brutes", "permutation_rotations_familles"})

def parse_nulls_cascade(spec, exchangeability=None):
    """Liste --nulls normalisée, ou refus nommé.

    spec None ou "defaut" : défaut sûr sans permutation. Chaîne vide :
    aucun nul (choix explicite). Alias fbm -> fbm_h05. Doublons
    dédupliqués en gardant l'ordre déclaré (ordre RNG des ancres).
    exchangeability fourni : permutation sans iid refusée.
    """
    if spec is None or (isinstance(spec, str)
                        and spec.strip().lower() == "defaut"):
        kinds = list(NULLS_CASCADE_DEFAUT)
    elif isinstance(spec, str):
        kinds = []
        for brut in spec.split(","):
            k = brut.strip().lower()
            if not k:
                continue
            k = NULLS_CASCADE_ALIAS.get(k, k)
            if k not in NULLS_CASCADE_AUTORISES:
                raise ValueError(
                    "nul cascade inconnu : %r (autorisés : %s ; "
                    "alias fbm)" % (brut.strip(),
                                    ",".join(NULLS_CASCADE_AUTORISES)))
            if k not in kinds:
                kinds.append(k)
    else:
        kinds = []
        for brut in spec:
            k = str(brut).strip().lower()
            k = NULLS_CASCADE_ALIAS.get(k, k)
            if k not in NULLS_CASCADE_AUTORISES:
                raise ValueError("nul cascade inconnu : %r" % (brut,))
            if k not in kinds:
                kinds.append(k)
    if exchangeability is not None:
        if exchangeability not in ("undeclared", "iid"):
            raise ValueError(
                "exchangeability doit valoir undeclared ou iid")
        if "permutation" in kinds and exchangeability != "iid":
            raise ValueError(
                "permutation brute seulement explicite avec "
                "--exchangeability iid déclaré ; défaut sûr sans "
                "permutation : iaaft,blanc,fbm_h05, ou blocs/residus "
                "sans iid")
    return tuple(kinds)

def longueur_bloc_defaut(n):
    """Longueur de bloc par défaut : max(5, round(n^(1/3))), bornée."""
    n = int(n)
    return int(min(max(5, round(n ** (1.0 / 3.0))), max(1, n // 2)))

def _indices_blocs_circulaires(n, block_len, rng):
    """Indices d'une permutation circulaire par blocs (cassure v2).

    Départ circulaire aléatoire, blocs de longueur déclarée permutés,
    tronqué à n : l'ordre local intra-bloc est préservé.
    """
    n, block_len = int(n), int(block_len)
    if not 1 <= block_len < n:
        raise ValueError(
            "longueur de bloc : 1 <= block_len < n requis (%r, n=%d)"
            % (block_len, n))
    n_blocks = int(math.ceil(n / block_len))
    start = int(rng.integers(0, n))
    idx = (start + np.arange(n_blocks * block_len)) % n
    blocks = idx.reshape(n_blocks, block_len)
    return blocks[rng.permutation(n_blocks)].ravel()[:n]

def _tendance_lisse_residus(Y, z=None):
    """Tendance spline naturelle df4 et résidus, par colonne.

    z : abscisse normalisée [0,1] de l'axe trié ; défaut : rang/n.
    Même base que la cassure (base_spline, module familles).
    """
    y = np.asarray(Y, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    n = len(y)
    if z is None:
        z = np.arange(n, dtype=float) / max(n - 1, 1)
    basis = base_spline(np.asarray(z, dtype=float))
    q, _ = np.linalg.qr(basis)
    tendance = q @ (q.T @ y)
    return tendance, y - tendance

RANG_NUL_Z_STD_MIN_ABS = 1e-8

RANG_NUL_Z_STD_MIN_REL = 1e-8

def serie_nulle(x, kind, rng, block_len=None):
    """Un tirage nul explicite, même taille que x.

    blanc : gaussien même moyenne et écart-type que x.
    fbm_h05 (alias fbm) : mouvement brownien (H=0,5), renormalisé
    même moyenne et écart-type que x.
    iaaft : même distribution exacte et amplitudes spectrales que x.
    permutation : mêmes valeurs, ordre détruit (IID déclaré exigé
    par l'appelant, jamais ici en silence).
    blocs : permutation circulaire par blocs, longueur déclarée ou
    max(5, round(n^(1/3))) ; ordre local intra-bloc préservé.
    residus : tendance lisse spline df4 sur le rang + résidus
    permutés ; la tendance douce est gardée, pas le seuil.
    """
    x = np.asarray(x, dtype=float).ravel()
    n = len(x)
    kind = NULLS_CASCADE_ALIAS.get(str(kind).strip().lower(),
                                   str(kind).strip().lower())
    mu, sd = float(np.mean(x)), float(np.std(x))
    if kind == "blanc":
        return rng.normal(mu, sd if sd > 0 else 1.0, n)
    if kind == "fbm_h05":
        y = np.cumsum(rng.normal(0.0, 1.0, n))
        sy = float(np.std(y))
        if sy <= 0:
            return np.full(n, mu)
        return mu + (y - np.mean(y)) * (sd if sd > 0 else 1.0) / sy
    if kind == "iaaft":
        return surrogat_iaaft_residus(x[:, None], rng)[:, 0]
    if kind == "permutation":
        return rng.permutation(x)
    if kind == "blocs":
        longueur = (longueur_bloc_defaut(n) if block_len is None
                    else int(block_len))
        return x[_indices_blocs_circulaires(n, longueur, rng)]
    if kind == "residus":
        tendance, residus = _tendance_lisse_residus(x)
        return tendance[:, 0] + residus[rng.permutation(n), 0]
    raise ValueError("nul inconnu : %r" % (kind,))

def flux_nul(Y, kind, rng, block_len=None, z=None):
    """Matrice de flux nulle (n x familles), axe trié supposé.

    blanc/fbm_h05 : tirages indépendants par famille, même moyenne
    et écart-type par famille (corrélation croisée cassée, nommé).
    iaaft : phases conjointes, marginales exactes, spectres gardés.
    permutation/blocs : lignes permutées conjointement (corrélation
    croisée gardée, lien à l'axe cassé ; blocs garde l'ordre local).
    residus : tendance lisse par famille sur z (axe normalisé) +
    résidus permutés conjointement.
    """
    y = np.asarray(Y, dtype=float)
    if y.ndim == 1:
        y = y[:, None]
    n = len(y)
    kind = NULLS_CASCADE_ALIAS.get(str(kind).strip().lower(),
                                   str(kind).strip().lower())
    if kind in ("blanc", "fbm_h05"):
        return np.column_stack([
            serie_nulle(y[:, j], kind, rng) for j in range(y.shape[1])])
    if kind == "iaaft":
        return surrogat_iaaft_residus(y, rng)
    if kind == "permutation":
        return y[rng.permutation(n)]
    if kind == "blocs":
        longueur = (longueur_bloc_defaut(n) if block_len is None
                    else int(block_len))
        return y[_indices_blocs_circulaires(n, longueur, rng)]
    if kind == "residus":
        tendance, residus = _tendance_lisse_residus(y, z=z)
        return tendance + residus[rng.permutation(n)]
    raise ValueError("nul inconnu : %r" % (kind,))

def _rang_contre_nul(real, null_vals):
    """Rang/percentile du réel contre ses nulls, qualification, z gardé."""
    vals = [float(v) for v in null_vals
            if isinstance(v, (int, float)) and np.isfinite(v)]
    if real is None or not np.isfinite(real) or not vals:
        return {"reel": real if real is None else float(real),
                "mediane_nuls": None, "n_nuls_valides": len(vals),
                "percentile_contre_nul": None, "z_contre_nul": None,
                "qualification": "non_evaluable"}
    arr = np.asarray(vals, dtype=float)
    pct = float(np.mean(arr < real) + 0.5 * np.mean(arr == real))
    med = float(np.median(arr))
    sd = float(np.std(arr))
    seuil = RANG_NUL_Z_STD_MIN_ABS + RANG_NUL_Z_STD_MIN_REL * abs(med)
    z = float((real - med) / sd) if sd > seuil else None
    # hors nul : plus extrême que tous les tirages, des deux côtés
    if pct <= 0.0 or pct >= 1.0:
        qual = "hors_nul"
    elif pct <= 1.0 / (len(vals) + 1) or pct >= len(vals) / (len(vals) + 1):
        qual = "bord_du_nul"
    else:
        qual = "dans_le_nul"
    return {"reel": float(real), "mediane_nuls": med,
            "n_nuls_valides": len(vals),
            "percentile_contre_nul": pct, "z_contre_nul": z,
            "qualification": qual}
