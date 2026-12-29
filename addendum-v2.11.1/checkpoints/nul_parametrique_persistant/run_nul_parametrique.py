import json, math, zlib, time
from pathlib import Path
import numpy as np

OUT = Path(__file__).parent
src = (OUT.parent / 'flux_derives_court' / 'run_flux_derives.py').read_text().split('records=[]')[0]
exec(src, globals())  # derived, t_profile, scan_from_profile (recettes lots precedents)

NS = [80, 320, 1280, 5120]; B = 49
PRE_FRAC = 0.40; MIN_PRE = 100
EX_IDX = [0, 1, 2, 3, 8, 9, 10, 11, 16]
_, FAM, _, EXFAM, _ = derived(np.random.default_rng(0).standard_normal((50, 2)))
_Q = {}

def residualize(x):
    n = len(x)
    if n not in _Q:
        u = np.linspace(0, 1, n)
        Bm = np.column_stack([np.ones(n), u, u*u, np.sin(2*np.pi*u), np.cos(2*np.pi*u),
                              np.sin(4*np.pi*u), np.cos(4*np.pi*u)])
        _Q[n], _ = np.linalg.qr(Bm)
    Q = _Q[n]; return x - Q @ (Q.T @ x)

def scores_all(base):
    allx, fam, ex, exfam, dup = derived(base); n = len(base); out = {}
    splits, prof = t_profile(residualize(allx))
    for name, idx, g in [('A', [0, 1], None), ('F', EX_IDX, exfam),
                         ('C', list(range(allx.shape[1])), fam)]:
        s, loc, w = scan_from_profile(splits, prof[:, idx], n, g); out[name] = (s, loc)
    return out

# ---------- generateurs systemes reserves (parametres neufs) ----------
def states(n, rng, pstay_pre, pstay_post=None):
    st = np.zeros(n, int)
    for i in range(1, n):
        p = pstay_pre if (pstay_post is None or i < n//2) else pstay_post
        st[i] = st[i-1] if rng.random() < p else 1 - st[i-1]
    return st

def gen(system, n, rng):
    p = 2; post = np.arange(n) >= n//2
    if system == 'markov_dwell40':
        st = states(n, rng, .975); mu = np.where(st == 1, .7, -.7)
        return mu[:, None] * [1., .75] + .7 * rng.standard_normal((n, p))
    if system == 'markov_var2':
        st = states(n, rng, .96); sd = np.where(st == 1, 1.3, .45)
        return sd[:, None] * rng.standard_normal((n, p))
    if system == 'regime_ar2':
        st = states(n, rng, .965); x = np.zeros((n, p)); e = rng.standard_normal((n, p))
        for i in range(1, n):
            rho = .8 if st[i] else .2
            x[i] = rho * x[i-1] + math.sqrt(1 - rho*rho) * e[i] + (.45 if st[i] else -.45)
        return x
    if system == 'regime_mean_shift2':
        st = states(n, rng, .97); mu = np.where(st == 1, .7, -.7) + np.where(post, .9, 0.)
        return mu[:, None] * [1., .75] + .65 * rng.standard_normal((n, p))
    if system == 'dwell_change2':
        st = states(n, rng, .92, .985); mu = np.where(st == 1, .7, -.7)
        return mu[:, None] * [1., .75] + .65 * rng.standard_normal((n, p))
    if system == 'level_shift_persist2':
        st = states(n, rng, .97); mu = np.where(st == 1, .55, -.55) + np.where(post, 1.1, 0.)
        return mu[:, None] * [1., .75] + .65 * rng.standard_normal((n, p))
    raise ValueError(system)

TRANS = ['regime_mean_shift2', 'dwell_change2', 'level_shift_persist2']
WIT = ['markov_dwell40', 'markov_var2', 'regime_ar2']

def seed_for(s0, system, n, rep):
    return s0 + zlib.crc32(f'{system}|{n}|{rep}'.encode()) % 100000000

def block_null(base, rng, L):
    n = len(base); starts = rng.integers(0, n, size=math.ceil(n / L))
    idx = np.concatenate([(np.arange(s, s + L) % n) for s in starts])[:n]
    return base[idx]

# ---------- modele Markov-switching AR(1), 2 etats, estime sur pre seulement ----------
def _floor_cov(S, floor):
    S = (S + S.T) / 2
    w, V = np.linalg.eigh(S)
    w = np.maximum(w, floor)
    return (V * w) @ V.T

def _regress(pre, w, floor):
    # x_t = a + rho x_{t-1}, rho scalaire, poids w[1:]
    xprev, xcur, ww = pre[:-1], pre[1:], w[1:]
    W = ww.sum()
    if W < 5:
        return pre.mean(0), 0.0, _floor_cov(np.cov(pre.T) + 1e-6*np.eye(2), floor)
    mp = (ww[:, None] * xprev).sum(0) / W
    mc = (ww[:, None] * xcur).sum(0) / W
    dp, dc = xprev - mp, xcur - mc
    den = float((ww[:, None] * dp * dp).sum())
    rho = float((ww[:, None] * dp * dc).sum() / den) if den > 1e-12 else 0.0
    rho = float(np.clip(rho, -0.95, 0.95))
    a = mc - rho * mp
    res = xcur - a[None, :] - rho * xprev
    Sig = (ww[:, None] * res).T @ res / W
    return a, rho, _floor_cov(Sig, floor)

def _log_emit(pre, a, rho, Sig):
    # (T,2) log densites; t=0 marginal stationnaire, t>=1 conditionnel
    T = len(pre); le = np.empty((T, 2))
    for s in range(2):
        mu = a[s] / (1 - rho[s])
        cov0 = Sig[s] / max(1 - rho[s]**2, 1e-6)
        for t_idx, (mean, cov) in enumerate([(mu, cov0)]):
            d = pre[0] - mean
            le[0, s] = -0.5 * (2*math.log(2*math.pi) + np.linalg.slogdet(cov)[1]
                               + d @ np.linalg.solve(cov, d))
        res = pre[1:] - a[s][None, :] - rho[s] * pre[:-1]
        inv = np.linalg.inv(Sig[s])
        le[1:, s] = -0.5 * (2*math.log(2*math.pi) + np.linalg.slogdet(Sig[s])[1]
                            + np.einsum('ti,ij,tj->t', res, inv, res))
    return le

def _forward_backward(le, P, pi):
    T = le.shape[0]
    mx = le.max(1); e = np.exp(le - mx[:, None])
    e0, e1 = e[:, 0].tolist(), e[:, 1].tolist()
    p00, p01, p10, p11 = float(P[0,0]), float(P[0,1]), float(P[1,0]), float(P[1,1])
    al0 = [0.0]*T; al1 = [0.0]*T; loglik = 0.0
    a0, a1 = pi[0]*e0[0], pi[1]*e1[0]; c = a0 + a1
    al0[0], al1[0] = a0/c, a1/c; loglik += math.log(c) + mx[0]
    for t in range(1, T):
        a0 = (al0[t-1]*p00 + al1[t-1]*p10) * e0[t]
        a1 = (al0[t-1]*p01 + al1[t-1]*p11) * e1[t]
        c = a0 + a1
        if c <= 0 or not math.isfinite(c):
            return None
        al0[t], al1[t] = a0/c, a1/c; loglik += math.log(c) + mx[t]
    be0 = [0.0]*T; be1 = [0.0]*T; be0[T-1] = be1[T-1] = 1.0
    for t in range(T-2, -1, -1):
        b0 = p00*e0[t+1]*be0[t+1] + p01*e1[t+1]*be1[t+1]
        b1 = p10*e0[t+1]*be0[t+1] + p11*e1[t+1]*be1[t+1]
        c = b0 + b1
        if c <= 0 or not math.isfinite(c):
            return None
        be0[t], be1[t] = b0/c, b1/c
    alpha = np.column_stack([al0, al1]); beta = np.column_stack([be0, be1])
    gamma = alpha * beta; gamma /= gamma.sum(1, keepdims=True)
    # xi somme
    xi = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            v = alpha[:-1, i] * P[i, j] * e[1:, j] * beta[1:, j]
            xi[i, j] = v.sum()  # normalisation par t approximee ci-dessous
    # renormalisation exacte par t
    denom = np.zeros(T-1)
    for i in range(2):
        for j in range(2):
            denom += alpha[:-1, i] * P[i, j] * e[1:, j] * beta[1:, j]
    xi = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            xi[i, j] = float((alpha[:-1, i] * P[i, j] * e[1:, j] * beta[1:, j]
                              / np.maximum(denom, 1e-300)).sum())
    return gamma, xi, loglik

def _em(pre, hard, floor):
    T = len(pre)
    a = []; rho = []; Sig = []
    for s in range(2):
        w = (hard == s).astype(float)
        if w.sum() < 10:
            w = np.ones(T) * 0.5
        aa, rr, SS = _regress(pre, w, floor); a.append(aa); rho.append(rr); Sig.append(SS)
    a = np.array(a); rho = np.array(rho); Sig = np.array(Sig)
    P = np.array([[.97, .03], [.03, .97]]); pi = np.array([.5, .5])
    prior = np.array([[2.0, 0.5], [0.5, 2.0]])
    prev_ll = -np.inf; gamma = None; iters = 0
    for it in range(60):
        iters = it + 1
        le = _log_emit(pre, a, rho, Sig)
        fb = _forward_backward(le, P, pi)
        if fb is None:
            return None
        gamma, xi, ll = fb
        if not math.isfinite(ll):
            return None
        if abs(ll - prev_ll) <= 1e-7 * (abs(ll) + 1) and it > 0:
            prev_ll = ll; break
        prev_ll = ll
        P = (xi + prior); P = P / P.sum(1, keepdims=True)
        pi = gamma[0] / gamma[0].sum()
        for s in range(2):
            a[s], rho[s], Sig[s] = _regress(pre, gamma[:, s], floor)
    return dict(a=a, rho=rho, Sig=Sig, P=P, pi=pi, loglik=float(prev_ll),
                occupancy=gamma.mean(0), iters=iters)

def estimate_pre(pre):
    """Ne recoit QUE la pre-periode. Retourne (modele, raison_abstention)."""
    if len(pre) < MIN_PRE:
        return None, 'pre_insuffisante'
    if not np.all(np.isfinite(pre)) or float(pre.var()) <= 1e-14:
        return None, 'pre_degeneree'
    floor = 1e-8 + 1e-6 * float(pre.var(0).mean())
    cen = pre - pre.mean(0)
    cov = np.cov(pre.T)
    evals, evecs = np.linalg.eigh(cov)
    proj = cen @ evecs[:, -1]
    hard1 = (proj > np.median(proj)).astype(int)
    q25, q75 = np.percentile(proj, [25, 75])
    hard2 = np.where(proj >= q75, 1, np.where(proj <= q25, 0,
                    (np.abs(proj - q75) < np.abs(proj - q25)).astype(int)))
    best = None
    for hard in (hard1, hard2):
        m = _em(pre, hard, floor)
        if m is not None and (best is None or m['loglik'] > best['loglik']):
            best = m
    if best is None:
        return None, 'em_echec'
    if float(best['occupancy'].min()) < 0.03:
        return None, 'occupation_faible'
    return best, None

def simulate_null(model, n, rng):
    P, a, rho, Sig = model['P'], model['a'], model['rho'], model['Sig']
    # distribution stationnaire
    w, V = np.linalg.eig(P.T); pi = np.abs(np.real(V[:, np.argmin(np.abs(w - 1))]))
    pi = pi / pi.sum()
    chol = [np.linalg.cholesky(Sig[s]) for s in range(2)]
    # etats par sejours geometriques
    st = np.empty(n, int); t = 0; s = int(rng.random() >= pi[0])
    while t < n:
        dwell = int(rng.geometric(1 - P[s, s]))
        st[t:t+dwell] = s; t += dwell; s = 1 - s
    eps = rng.standard_normal((n, 2))
    x = np.empty((n, 2))
    s0 = st[0]; mu0 = a[s0] / (1 - rho[s0])
    x[0] = mu0 + (chol[s0] @ eps[0]) / math.sqrt(max(1 - rho[s0]**2, 1e-6))
    a0 = a[:, 0].tolist(); a1 = a[:, 1].tolist(); rh = rho.tolist()
    c00 = [chol[s][0, 0] for s in range(2)]; c10 = [chol[s][1, 0] for s in range(2)]
    c11 = [chol[s][1, 1] for s in range(2)]
    e0 = eps[:, 0].tolist(); e1 = eps[:, 1].tolist(); stl = st.tolist()
    x0, x1 = float(x[0, 0]), float(x[0, 1])
    xs0 = [x0]; xs1 = [x1]
    for t in range(1, n):
        s = stl[t]
        x0 = a0[s] + rh[s]*x0 + c00[s]*e0[t]
        x1 = a1[s] + rh[s]*x1 + c10[s]*e0[t] + c11[s]*e1[t]
        xs0.append(x0); xs1.append(x1)
    return np.column_stack([xs0, xs1])

def parametric_route(base, declared, rng_null_base, system, n, rep):
    """Retourne (nulls dict set->scores ou None, raison, diagnostic)."""
    if not declared:
        return None, 'non_declare', {}
    pre_len = int(math.floor(PRE_FRAC * n))
    model, reason = estimate_pre(base[:pre_len])  # aucune donnee post ne passe ici
    if model is None:
        return None, reason, {'pre_len': pre_len}
    nulls = {s: [] for s in 'AFC'}
    for b in range(B):
        rb = np.random.default_rng(seed_for(rng_null_base, system, n, rep*1000 + b))
        sc = scores_all(simulate_null(model, n, rb))
        for s in 'AFC':
            nulls[s].append(sc[s][0])
    mu = model['a'] / (1 - model['rho'])[:, None]
    diag = {'pre_len': pre_len, 'pstay': [float(model['P'][0,0]), float(model['P'][1,1])],
            'rho': [float(v) for v in model['rho']],
            'mu_sep': float(np.linalg.norm(mu[1] - mu[0])),
            'occupancy_min': float(model['occupancy'].min()),
            'em_iters': model['iters'], 'loglik_pre': model['loglik']}
    return nulls, None, diag

def eval_task(args):
    system, n = args; rows = []; diags = []
    reps = 60 if n <= 320 else (40 if n == 1280 else 30)
    for rep in range(reps):
        rng = np.random.default_rng(seed_for(2026123101, system, n, rep))
        base = gen(system, n, rng); obs = scores_all(base)
        nulls = {'Np': {s: [] for s in 'AFC'}, 'Nold': {s: [] for s in 'AFC'}}
        for b in range(B):
            for meth, L, off in [('Np', max(25, n//4), 500000),
                                 ('Nold', max(4, round(n**(1/3))), 700000)]:
                rb = np.random.default_rng(seed_for(2027010101, system, n, rep*1000 + b) + off)
                sc = scores_all(block_null(base, rb, L))
                for s in 'AFC':
                    nulls[meth][s].append(sc[s][0])
        pnulls, reason, diag = parametric_route(base, True, 2027010101, system, n, rep)
        # abstention non declare: meme route, declared=False
        _, reason_undecl, _ = parametric_route(base, False, 2027010101, system, n, rep)
        diags.append(dict(system=system, n=n, rep=rep, abstain_reason=reason, **diag))
        for s in 'AFC':
            row = dict(system=system, transition=system in TRANS, n=n, rep=rep, set=s,
                       score=obs[s][0], loc=obs[s][1],
                       abstain_undeclared=(reason_undecl == 'non_declare'),
                       abstain_para=(pnulls is None), abstain_reason=reason)
            for meth in ['Np', 'Nold']:
                ns = np.array(nulls[meth][s])
                iqr = np.percentile(ns, 75) - np.percentile(ns, 25)
                row[f'p_{meth}'] = float((1 + np.sum(ns >= obs[s][0])) / (B + 1))
                row[f'z_{meth}'] = float((obs[s][0] - np.median(ns)) / max(iqr, 1e-12))
            if pnulls is None:
                row['p_para'] = None; row['z_para'] = None
            else:
                ns = np.array(pnulls[s])
                iqr = np.percentile(ns, 75) - np.percentile(ns, 25)
                row['p_para'] = float((1 + np.sum(ns >= obs[s][0])) / (B + 1))
                row['z_para'] = float((obs[s][0] - np.median(ns)) / max(iqr, 1e-12))
            rows.append(row)
    print(system, n, 'done', flush=True)
    return rows, diags

def auc(pos, neg):
    pos = np.array(pos); neg = np.array(neg)
    return float((np.sum(pos[:, None] > neg[None, :])
                  + .5*np.sum(pos[:, None] == neg[None, :])) / (len(pos)*len(neg)))

def anti_fuite_audit():
    rng = np.random.default_rng(424242)
    base = gen('markov_dwell40', 1280, rng)
    pre_len = int(math.floor(PRE_FRAC * 1280))
    m1, r1 = estimate_pre(base[:pre_len])
    perm = base.copy(); perm[pre_len:] = perm[pre_len:][rng.permutation(len(perm) - pre_len)]
    m2, r2 = estimate_pre(perm[:pre_len])
    same = (r1 == r2) and (m1 is None) == (m2 is None)
    if m1 is not None and m2 is not None:
        same = same and bool(np.allclose(m1['P'], m2['P']) and np.allclose(m1['a'], m2['a'])
                             and np.allclose(m1['rho'], m2['rho'])
                             and np.allclose(m1['Sig'], m2['Sig']))
    # abstentions unitaires
    _, r_undecl, _ = parametric_route(base, False, 1, 'x', 1280, 0)
    _, r_short = estimate_pre(base[:32])
    _, r_const = estimate_pre(np.ones((200, 2)))
    return {'post_perm_params_identiques': bool(same),
            'non_declare': r_undecl, 'pre_courte': r_short, 'pre_constante': r_const}

if __name__ == '__main__':
    from multiprocessing import Pool
    t0 = time.time()
    audit = anti_fuite_audit()
    print('audit', audit, flush=True)
    tasks = [(s, n) for s in TRANS + WIT for n in NS]
    with Pool(3) as pool:
        parts = pool.map(eval_task, tasks)
    rec = [r for rows, _ in parts for r in rows]
    diags = [d for _, ds in parts for d in ds]
    res = {'elapsed_s': round(time.time() - t0, 1), 'records': len(rec),
           'series': len(diags), 'audit_anti_fuite': audit}
    for band, ns_ in [('court', [80, 320]), ('long', [1280, 5120])]:
        res[band] = {}
        for s in 'AFC':
            wit = [r for r in rec if not r['transition'] and r['n'] in ns_ and r['set'] == s]
            tra = [r for r in rec if r['transition'] and r['n'] in ns_ and r['set'] == s]
            wit_p = [r for r in wit if r['p_para'] is not None]
            tra_p = [r for r in tra if r['p_para'] is not None]
            d = dict(
                n_wit=len(wit), n_tra=len(tra),
                couverture_para=float(np.mean([r['p_para'] is not None for r in wit + tra])),
                false_para=float(np.mean([r['p_para'] <= .05 for r in wit_p])) if wit_p else None,
                power_para=float(np.mean([r['p_para'] <= .05 for r in tra_p])) if tra_p else None,
                false_Np=float(np.mean([r['p_Np'] <= .05 for r in wit])),
                power_Np=float(np.mean([r['p_Np'] <= .05 for r in tra])),
                false_Nold=float(np.mean([r['p_Nold'] <= .05 for r in wit])),
                power_Nold=float(np.mean([r['p_Nold'] <= .05 for r in tra])),
                auc_z_para=auc([r['z_para'] for r in tra_p], [r['z_para'] for r in wit_p]) if wit_p and tra_p else None,
                loc_med=float(np.median([abs(r['loc'] - .5) for r in tra])),
                false_para_by_wit={w: (float(np.mean([r['p_para'] <= .05 for r in wit_p if r['system'] == w]))
                                       if any(r['system'] == w for r in wit_p) else None) for w in WIT},
                power_para_by_trans={w: (float(np.mean([r['p_para'] <= .05 for r in tra_p if r['system'] == w]))
                                         if any(r['system'] == w for r in tra_p) else None) for w in TRANS},
                power_Np_by_trans={w: float(np.mean([r['p_Np'] <= .05 for r in tra if r['system'] == w])) for w in TRANS},
                false_Np_by_wit={w: float(np.mean([r['p_Np'] <= .05 for r in wit if r['system'] == w])) for w in WIT},
            )
            res[band][s] = d
    res['abstention_undeclared'] = float(np.mean([r['abstain_undeclared'] for r in rec]))
    res['abstention_n80'] = float(np.mean([r['abstain_para'] for r in rec if r['n'] == 80]))
    # portes gelees, puissance d'abord
    portes = {}
    portes['1_puissance_longue_F_C>=0.50'] = bool(
        res['long']['F']['power_para'] >= 0.50 and res['long']['C']['power_para'] >= 0.50)
    portes['2_fausses<=0.075_court_et_long_F_C'] = bool(all(
        res[b][s]['false_para'] <= 0.075 for b in ['court', 'long'] for s in 'FC'))
    portes['2b_aucun_temoin_long>0.15_F_C'] = bool(all(
        v <= 0.15 for s in 'FC' for v in res['long'][s]['false_para_by_wit'].values()))
    portes['3_abstention_et_couverture'] = bool(
        res['abstention_undeclared'] == 1.0 and res['abstention_n80'] == 1.0
        and res['long']['F']['couverture_para'] >= 0.95
        and res['long']['C']['couverture_para'] >= 0.95)
    portes['4_localisation_mediane_longue_F_C<=0.25'] = bool(
        res['long']['F']['loc_med'] <= 0.25 and res['long']['C']['loc_med'] <= 0.25)
    res['portes'] = portes
    res['tenue'] = bool(all(portes.values()))
    (OUT / 'resultats.json').write_text(json.dumps(res, indent=1))
    (OUT / 'records.json').write_text(json.dumps(rec))
    (OUT / 'diagnostics.json').write_text(json.dumps(diags))
    print(json.dumps(res, indent=1))
