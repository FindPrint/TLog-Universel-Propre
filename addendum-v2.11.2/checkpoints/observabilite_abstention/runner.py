#!/usr/bin/env python3
"""Observabilite et abstention predictive TLog - protocole gele 2026-12-29.
Series synthetiques simulees, verite par construction. Rien publie."""
import json, math, os, hashlib
import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(HERE, "records"); os.makedirs(REC, exist_ok=True)
BASE_SEED = 20271601

# ---------- generateurs (definitions figees avec le protocole) ----------
def _ar(rng, n, coefs, burn=500):
    x = np.zeros(n + burn); e = rng.standard_normal(n + burn)
    for t in range(len(coefs), n + burn):
        x[t] = sum(c * x[t - i - 1] for i, c in enumerate(coefs)) + e[t]
    return x[burn:]
def _ma(rng, n, coefs, burn=100):
    e = rng.standard_normal(n + burn + len(coefs))
    x = e[len(coefs):].copy()
    for i, c in enumerate(coefs):
        x = x + c * e[len(coefs) - i - 1: len(coefs) - i - 1 + len(x)]
    return x[burn:]
def _arma(rng, n, ar, ma, burn=500):
    x = np.zeros(n + burn); e = rng.standard_normal(n + burn)
    for t in range(1, n + burn):
        v = e[t] + sum(c * e[t - i - 1] for i, c in enumerate(ma) if t - i - 1 >= 0)
        v += sum(c * x[t - i - 1] for i, c in enumerate(ar) if t - i - 1 >= 0)
        x[t] = v
    return x[burn:]
def _ode(rng, n, f, x0, dt, burn_steps=2000, stride=5):
    x = np.array(x0, float) + 0.01 * rng.standard_normal(len(x0)); out = []
    total = burn_steps + n * stride
    for t in range(total):
        k1 = f(x); k2 = f(x + dt/2*k1); k3 = f(x + dt/2*k2); k4 = f(x + dt*k3)
        x = x + dt/6*(k1 + 2*k2 + 2*k3 + k4)
        if t >= burn_steps and (t - burn_steps) % stride == 0: out.append(x[0])
    return np.array(out[:n])
def gen(name, rng, n):
    if name == "ar1_05": return _ar(rng, n, [0.5])
    if name == "ar1_09": return _ar(rng, n, [0.9])
    if name == "ar1_02": return _ar(rng, n, [0.2])
    if name == "ar1_07": return _ar(rng, n, [0.7])
    if name == "ar1_neg": return _ar(rng, n, [-0.6])
    if name == "ar1_neg2": return _ar(rng, n, [-0.4])
    if name == "ar2_osc": return _ar(rng, n, [1.2, -0.6])
    if name == "ar2_b": return _ar(rng, n, [0.8, -0.3])
    if name == "ar3": return _ar(rng, n, [0.6, 0.2, -0.15])
    if name == "ma2": return _ma(rng, n, [0.8, 0.4])
    if name == "ma3": return _ma(rng, n, [0.6, 0.3, 0.15])
    if name == "ma1_neg": return _ma(rng, n, [-0.7])
    if name == "ma2_b": return _ma(rng, n, [-0.5, 0.3])
    if name == "arma11": return _arma(rng, n, [0.7], [0.4])
    if name == "arma21": return _arma(rng, n, [0.9, -0.3], [0.5])
    if name == "bruit_blanc": return rng.standard_normal(n)
    if name == "bruit_rose":
        w = rng.standard_normal(n); f = np.fft.rfft(w); fr = np.fft.rfftfreq(n)
        fr[0] = fr[1]; return np.fft.irfft(f / np.sqrt(fr), n)
    if name == "fgn_h07":  # Davies-Harte, H=0.7
        H = 0.7; k = np.arange(n)
        g = 0.5*(np.abs(k+1)**(2*H) - 2*np.abs(k)**(2*H) + np.abs(k-1)**(2*H))
        c = np.concatenate([g, g[-2:0:-1]]); lam = np.maximum(np.fft.fft(c).real, 0)
        z = (rng.standard_normal(len(c)) + 1j*rng.standard_normal(len(c))) / math.sqrt(2)
        return np.fft.ifft(np.sqrt(lam) * z).real[:n] * math.sqrt(len(c))
    if name == "logistique_39":
        x = np.empty(n + 500); x[0] = rng.uniform(0.1, 0.9)
        for t in range(1, n + 500): x[t] = 3.9 * x[t-1] * (1 - x[t-1])
        return x[500:]
    if name == "tente":
        x = np.empty(n + 500); x[0] = rng.uniform(0.05, 0.95)
        for t in range(1, n + 500): x[t] = 1 - 2*abs(x[t-1] - 0.5)
        return x[500:] + 0.001*rng.standard_normal(n)
    if name == "sine_map":
        x = np.empty(n + 500); x[0] = rng.uniform(0.1, 0.9)
        for t in range(1, n + 500): x[t] = np.sin(np.pi * x[t-1])
        return x[500:]
    if name == "henon":
        x = np.empty(n + 500); y = np.empty(n + 500); x[0], y[0] = 0.1, 0.1
        for t in range(1, n + 500):
            x[t] = 1 - 1.4*x[t-1]**2 + y[t-1]; y[t] = 0.3*x[t-1]
        return x[500:]
    if name == "ikeda":
        x = np.empty(n + 500); y = np.empty(n + 500); x[0], y[0] = 0.5, 0.5
        for t in range(1, n + 500):
            th = 0.4 - 6.0/(1 + x[t-1]**2 + y[t-1]**2)
            x[t] = 1 + 0.9*(x[t-1]*np.cos(th) - y[t-1]*np.sin(th))
            y[t] = 0.9*(x[t-1]*np.sin(th) + y[t-1]*np.cos(th))
        return x[500:]
    if name == "lorenz_x":
        return _ode(rng, n, lambda s: np.array([10*(s[1]-s[0]), s[0]*(28-s[2])-s[1], s[0]*s[1]-8/3*s[2]]),
                    [1, 1, 20], 0.01)
    if name == "rossler_x":
        return _ode(rng, n, lambda s: np.array([-s[1]-s[2], s[0]+0.2*s[1], 0.2+s[2]*(s[0]-5.7)]),
                    [1, 1, 0], 0.05)
    if name == "thomas":
        b = 0.208186
        return _ode(rng, n, lambda s: np.array([np.sin(s[1])-b*s[0], np.sin(s[2])-b*s[1], np.sin(s[0])-b*s[2]]),
                    [0.1, 0, 0], 0.05)
    if name == "chua":
        def f(s):
            h = -0.5*s[0] + 0.5*(-1.27+0.5)*(abs(s[0]+1)-abs(s[0]-1)) - 0.5*s[0]*0  # diode approx
            h = 0.5*(-1.27)*s[0] + 0.5*(-0.68+1.27)*(abs(s[0]+1)-abs(s[0]-1))
            return np.array([9*(s[1]-s[0]-h), s[0]-s[1]+s[2], -14.286*s[1]])
        return _ode(rng, n, f, [0.7, 0, 0], 0.01)
    if name == "mackey_glass":
        tau, dt = 17, 1.0; total = n + 1000; x = np.full(total + tau, 1.2)
        x[:tau] += 0.01*rng.standard_normal(tau)
        for t in range(tau, total + tau - 1):
            x[t+1] = x[t] + dt*(0.2*x[t-tau]/(1+x[t-tau]**10) - 0.1*x[t])
        return x[tau+1000:tau+1000+n]
    if name == "garch":
        x = np.zeros(n+500); s2 = np.ones(n+500); e = rng.standard_normal(n+500)
        for t in range(1, n+500):
            s2[t] = 0.05 + 0.10*x[t-1]**2 + 0.85*s2[t-1]; x[t] = math.sqrt(s2[t])*e[t]
        return x[500:]
    if name == "arch":
        x = np.zeros(n+500); e = rng.standard_normal(n+500)
        for t in range(1, n+500):
            x[t] = math.sqrt(0.2 + 0.75*x[t-1]**2)*e[t]
        return x[500:]
    if name == "setar":
        x = np.zeros(n+500); e = rng.standard_normal(n+500)
        for t in range(1, n+500):
            x[t] = (0.9*x[t-1] if x[t-1] <= 0 else -0.4*x[t-1]) + 0.5*e[t]
        return x[500:]
    if name == "bilineaire":
        x = np.zeros(n+500); e = rng.standard_normal(n+500)
        for t in range(1, n+500):
            x[t] = 0.5*x[t-1] + 0.4*x[t-1]*e[t-1] + e[t]
        return x[500:]
    if name == "nar_cubique":
        x = np.zeros(n+500); e = rng.standard_normal(n+500)
        for t in range(1, n+500):
            x[t] = 0.8*x[t-1] - 0.25*x[t-1]**3 + 0.4*e[t]
        return x[500:]
    if name == "narma":
        x = np.zeros(n+500); u = rng.uniform(0, 0.5, n+500)
        for t in range(10, n+500):
            x[t] = 0.3*x[t-1] + 0.05*x[t-1]*np.sum(x[t-10:t]) + 1.5*u[t-10]*u[t-1] + 0.1
        return x[500:]
    if name == "expar":
        x = np.zeros(n+500); e = rng.standard_normal(n+500)
        for t in range(1, n+500):
            x[t] = (0.9 - 0.7*np.exp(-x[t-1]**2))*x[t-1] + 0.4*e[t]
        return x[500:]
    if name == "tma":
        x = np.zeros(n+500); e = rng.standard_normal(n+500)
        for t in range(1, n+500):
            x[t] = e[t] + (0.8 if e[t-1] > 0 else -0.8)*e[t-1]
        return x[500:]
    raise ValueError(name)

SETS = {
 "A": [("ar1_05",0),("ar2_osc",0),("ma2",0),("ar1_neg",0),("ar2_b",0),("bruit_blanc",0),
       ("logistique_39",1),("henon",1),("lorenz_x",1),("garch",1),("setar",1),("tente",1)],
 "B": [("ar1_09",0),("arma11",0),("ma3",0),("ar1_02",0),("bruit_rose",0),("ma1_neg",0),
       ("rossler_x",1),("ikeda",1),("mackey_glass",1),("arch",1),("bilineaire",1),("nar_cubique",1)],
 "C": [("ar1_07",0),("arma21",0),("ma2_b",0),("ar3",0),("fgn_h07",0),("ar1_neg2",0),
       ("thomas",1),("chua",1),("narma",1),("expar",1),("tma",1),("sine_map",1)],
}
NREC = {"A": 12, "B": 12, "C": 16}

# ---------- traits lecteur ----------
def perm_entropy(x, m):
    idx = np.lib.stride_tricks.sliding_window_view(x, m)
    codes = np.argsort(idx, axis=1)
    key = np.zeros(len(idx), dtype=np.int64)
    for j in range(m): key = key * m + codes[:, j]
    _, counts = np.unique(key, return_counts=True); p = counts / counts.sum()
    return float(-np.sum(p*np.log(p)) / math.log(math.factorial(m)))
def sample_entropy(x, m=2):
    x = x[:800]; r = 0.2*np.std(x)
    def count(mm):
        v = np.lib.stride_tricks.sliding_window_view(x, mm); c = 0
        for i in range(0, len(v), 200):
            d = np.max(np.abs(v[i:i+200, None, :] - v[None, :, :]), axis=2)
            c += int(np.sum(d <= r)) - min(200, len(v)-i)
        return c
    b, a = count(m), count(m+1)
    return float(-math.log(a/b)) if a > 0 and b > 0 else float("nan")
def higuchi(x, kmax=8):
    n = len(x); L = []
    for k in range(1, kmax+1):
        lk = []
        for m in range(k):
            seg = x[m::k]; d = np.sum(np.abs(np.diff(seg)))
            lk.append(d * (n-1) / (k * (len(seg)-1) * k) if len(seg) > 1 else 0)
        L.append(np.mean(lk))
    return float(np.polyfit(np.log(1/np.arange(1, kmax+1)), np.log(np.maximum(L, 1e-12)), 1)[0])
def katz(x):
    d = np.abs(np.diff(x)); L = np.sum(d); dist = np.max(np.abs(x - x[0]))
    n = len(x) - 1
    return float(math.log10(n) / (math.log10(n) + math.log10(dist / (L/n)))) if L > 0 and dist > 0 else float("nan")
def lz76(x):
    s = (x > np.median(x)).astype(int); n = len(s); c, i, l = 1, 0, 1
    seen = set()
    while i + l <= n:
        sub = s[i:i+l].tobytes()
        if sub in seen: l += 1
        else:
            seen.add(sub); c += 1; i += l; l = 1
    return float(c / (n / math.log2(n)))
def spectral_entropy(x):
    p = np.abs(np.fft.rfft(x - np.mean(x)))**2; p = p[1:]; p = p / p.sum()
    return float(-np.sum(p*np.log(p+1e-15)) / math.log(len(p)))
def dfa(x):
    y = np.cumsum(x - np.mean(x)); scales = np.unique(np.logspace(math.log10(4), math.log10(len(x)//4), 12).astype(int))
    F = []
    for s in scales:
        m = len(y)//s; seg = y[:m*s].reshape(m, s); t = np.arange(s)
        coef = np.polyfit(t, seg.T, 1); fit = (coef[0][:, None]*t + coef[1][:, None])
        F.append(np.sqrt(np.mean((seg-fit)**2)))
    return float(np.polyfit(np.log(scales), np.log(F), 1)[0])
def reader_traits(x):
    return [perm_entropy(x,3), perm_entropy(x,4), sample_entropy(x), higuchi(x),
            katz(x), lz76(x), spectral_entropy(x), dfa(x)]
TRAIT_NAMES = ["permEnt3","permEnt4","sampleEn","higuchi","katz","lz76","specEnt","dfa"]

# ---------- qualification ----------
def autocorr_obs(x, lag):
    a, b = x[:-lag], x[lag:]; m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 30 or np.std(a[m]) == 0 or np.std(b[m]) == 0: return float("nan")
    return float(np.corrcoef(a[m], b[m])[0,1])
def block_series(x, b):
    m = len(x)//b; seg = x[:m*b].reshape(m, b)
    cnt = np.isfinite(seg).sum(axis=1)
    out = np.where(cnt >= max(1, b//2), np.nanmean(np.where(np.isfinite(seg), seg, np.nan), axis=1), np.nan)
    return out
def qualification(x, declared, monotone_decl):
    n = len(x); obs = x[np.isfinite(x)]
    sd = np.std(obs); d = np.diff(x); d = d[np.isfinite(d)]
    mad = np.median(np.abs(d - np.median(d))) * 1.4826
    acs = []
    for b in (1, 4, 16):
        bs = x if b == 1 else block_series(x, b)
        acs.append(autocorr_obs(bs, 1))
    sd_meso = np.nanstd(block_series(x, 4)); sd_macro = np.nanstd(block_series(x, 16))
    return [math.log10(n), float(mad/(math.sqrt(2)*sd)) if sd > 0 else float("nan"),
            abs(autocorr_obs(x,1)), abs(autocorr_obs(x,5)),
            float(declared), float(monotone_decl), float(np.mean(~np.isfinite(x))),
            float(np.nanstd(acs)), float(abs(sd_meso-sd)/sd + abs(sd_macro-sd)/sd) if sd > 0 else float("nan")]
QUAL_NAMES = ["log10n","bruit_estime","abs_ac1","abs_ac5","declaree","monotone_declaree",
              "fraction_manquante","stabilite_echelle_ac","ecart_sigma_echelles"]

# ---------- records ----------
def make_record(ens, si, name, label, ri):
    seed = BASE_SEED + {"A":0,"B":100000,"C":200000}[ens] + si*1000 + ri
    rng = np.random.default_rng(seed)
    n = int(rng.choice([300, 800, 2000]))
    noise_ratio = float(rng.choice([0.0, 0.3, 0.8, 1.5]))
    u = rng.random()
    if u < 0.25: resp, declared, mono = "identite", 1, 1
    elif u < 0.60: resp, declared, mono = str(rng.choice(["cube","tanh"])), 1, 1
    elif u < 0.80: resp, declared, mono = "carre", 1, 0
    else: resp, declared, mono = str(rng.choice(["cube","carre"])), 0, 0
    miss = float(rng.choice([0.0, 0.05, 0.20]))
    sig = gen(name, rng, n).astype(float)
    sig = (sig - np.mean(sig)) / (np.std(sig) + 1e-12)
    if resp == "cube": y = sig**3
    elif resp == "tanh": y = np.tanh(1.5*sig)
    elif resp == "carre": y = sig**2
    else: y = sig.copy()
    y = (y - np.mean(y)) / (np.std(y) + 1e-12)
    y = y + noise_ratio * rng.standard_normal(n)
    x = y.copy()
    if miss > 0: x[rng.random(n) < miss] = np.nan
    qual = qualification(x, declared, mono)
    # pretraitement lecteur
    xi = x.copy(); idx = np.arange(n); ok = np.isfinite(xi)
    xi[~ok] = np.interp(idx[~ok], idx[ok], xi[ok])
    if declared and mono:
        ranks = stats.rankdata(xi); xi = stats.norm.ppf((ranks - 0.5)/n)
    xi = (xi - np.mean(xi)) / (np.std(xi) + 1e-12)
    traits = reader_traits(xi)
    return {"ensemble": ens, "systeme": name, "etiquette": int(label), "record": ri,
            "graine": seed, "n": n, "bruit_ratio_vrai": noise_ratio,
            "reponse_reelle": resp, "reponse_declaree": declared, "monotone_declaree": mono,
            "manquants_cible": miss, "qualification": qual, "traits_lecteur": traits,
            "flux_effectif": 1}

def auc(scores, y):
    y = np.asarray(y); s = np.asarray(scores, float)
    pos, neg = s[y==1], s[y==0]
    if len(pos)==0 or len(neg)==0: return float("nan")
    r = stats.rankdata(np.concatenate([pos, neg]))
    return float((r[:len(pos)].sum() - len(pos)*(len(pos)+1)/2) / (len(pos)*len(neg)))

def main():
    records = {}
    for ens in "ABC":
        records[ens] = []
        for si, (name, label) in enumerate(SETS[ens]):
            for ri in range(NREC[ens]):
                rec = make_record(ens, si, name, label, ri)
                records[ens].append(rec)
                with open(os.path.join(REC, f"{ens}_{name}_{ri:02d}.json"), "w") as f:
                    json.dump(rec, f, indent=1)
        print(ens, len(records[ens]), flush=True)
    # lecteur : centroïdes appris sur A
    XA = np.array([r["traits_lecteur"] for r in records["A"]], float)
    yA = np.array([r["etiquette"] for r in records["A"]])
    med = np.nanmedian(XA, axis=0); iqr = np.nanpercentile(XA,75,axis=0)-np.nanpercentile(XA,25,axis=0)
    iqr[iqr==0] = 1.0
    def std_traits(X):
        X = np.where(np.isfinite(X), X, med); return (X-med)/iqr
    ZA = std_traits(XA); cent = {c: ZA[yA==c].mean(axis=0) for c in (0,1)}
    for ens in "ABC":
        for r in records[ens]:
            z = std_traits(np.array([r["traits_lecteur"]], float))[0]
            d0, d1 = np.sum((z-cent[0])**2), np.sum((z-cent[1])**2)
            r["prediction_lecteur"] = int(d1 < d0); r["erreur"] = int(r["prediction_lecteur"] != r["etiquette"])
            with open(os.path.join(REC, f"{ens}_{r['systeme']}_{r['record']:02d}.json"), "w") as f:
                json.dump(r, f, indent=1)
    # regle d'abstention : logistique L2 (lambda=1, IRLS) apprise sur B
    QB = np.array([r["qualification"] for r in records["B"]], float)
    eB = np.array([r["erreur"] for r in records["B"]], float)
    qmed = np.nanmedian(QB, axis=0); qiqr = np.nanpercentile(QB,75,axis=0)-np.nanpercentile(QB,25,axis=0)
    qiqr[qiqr==0] = 1.0
    def std_qual(Q):
        Q = np.where(np.isfinite(Q), Q, qmed); return (Q-qmed)/qiqr
    ZB = std_qual(QB); Xd = np.column_stack([np.ones(len(ZB)), ZB])
    w = np.zeros(Xd.shape[1])
    for _ in range(100):
        p = 1/(1+np.exp(-Xd@w)); W = np.maximum(p*(1-p), 1e-9)
        g = Xd.T@(p-eB) + np.concatenate([[0], w[1:]]) * 1.0
        H = Xd.T@(Xd*W[:,None]) + np.diag(np.concatenate([[0], np.ones(len(w)-1)])) * 1.0
        step = np.linalg.solve(H, g); w -= step
        if np.max(np.abs(step)) < 1e-10: break
    def risk(ens):
        Q = np.array([r["qualification"] for r in records[ens]], float)
        X = np.column_stack([np.ones(len(Q)), std_qual(Q)])
        return 1/(1+np.exp(-X@w))
    riskB, riskC = risk("B"), risk("C")
    seuil = float(np.quantile(riskB, 0.70))
    seuil_n = float(np.quantile([-r["qualification"][0] for r in records["B"]], 0.70))
    for r, s in zip(records["C"], riskC): r["score_risque"] = float(s)
    # metriques C
    C = records["C"]; err = np.array([r["erreur"] for r in C]); lab = np.array([r["etiquette"] for r in C])
    pred = np.array([r["prediction_lecteur"] for r in C])
    abst = riskC > seuil; kept = ~abst
    abst_n = np.array([-r["qualification"][0] for r in C]) > seuil_n
    def bal_acc(mask):
        return float(np.mean([np.mean(pred[mask & (lab==c)] == c) for c in (0,1)]))
    rng = np.random.default_rng(20271699); k = int(abst.sum())
    rand_err = [float(np.mean(err[np.setdiff1d(np.arange(len(C)), rng.choice(len(C), k, replace=False))]))
                for _ in range(2000)] if 0 < k < len(C) else [float("nan")]
    mono_mask = np.array([r["monotone_declaree"]==1 for r in C])
    n_err_mono, n_ok_mono = int(err[mono_mask].sum()), int((1-err[mono_mask]).sum())
    auc_mono = auc(riskC[mono_mask], err[mono_mask]) if n_err_mono>=10 and n_ok_mono>=10 else float("nan")
    m = {
      "n_C": len(C), "erreur_globale": float(err.mean()), "erreur_A": float(np.mean([r["erreur"] for r in records["A"]])),
      "erreur_B": float(eB.mean()), "couverture": float(kept.mean()), "n_abstenus": int(abst.sum()),
      "erreur_gardes": float(err[kept].mean()), "erreur_abstenus": float(err[abst].mean()) if abst.any() else None,
      "auc_risque": auc(riskC, err), "auc_risque_B": auc(riskB, eB),
      "auc_mono_declare": auc_mono, "n_mono": int(mono_mask.sum()),
      "erreurs_mono": n_err_mono, "corrects_mono": n_ok_mono,
      "exactitude_equilibree_gardes": bal_acc(kept),
      "sensibilite_gardes": {str(c): float(np.mean(pred[kept & (lab==c)]==c)) for c in (0,1)},
      "erreur_gardes_baseline_n": float(err[~abst_n].mean()), "couverture_baseline_n": float((~abst_n).mean()),
      "erreur_gardes_aleatoire_sim_moy": float(np.mean(rand_err)),
      "erreur_gardes_aleatoire_sim_q05_q95": [float(np.quantile(rand_err,0.05)), float(np.quantile(rand_err,0.95))],
      "seuil_risque_B_q70": seuil, "poids_logistique": w.tolist(),
      "traits_qualification": QUAL_NAMES, "traits_lecteur": TRAIT_NAMES,
      "erreur_par_systeme_C": {name: float(np.mean([r["erreur"] for r in C if r["systeme"]==name]))
                               for name,_ in SETS["C"]},
      "abstention_par_systeme_C": {name: float(np.mean([bool(a) for r,a in zip(C,abst) if r["systeme"]==name]))
                                   for name,_ in SETS["C"]},
    }
    portes = {
      "1a_auc>=0.70": bool(m["auc_risque"] >= 0.70),
      "1b_err_abstenus>=err_gardes+0.15": bool(m["erreur_abstenus"] is not None and m["erreur_abstenus"] >= m["erreur_gardes"]+0.15),
      "2_auc_mono>=0.65": bool(np.isfinite(auc_mono) and auc_mono >= 0.65),
      "3_err_gardes<=globale-0.10_et<=0.25": bool(m["erreur_gardes"] <= m["erreur_globale"]-0.10 and m["erreur_gardes"] <= 0.25),
      "4_balacc_gardes>=0.75_et_sens>=0.65": bool(m["exactitude_equilibree_gardes"]>=0.75 and min(m["sensibilite_gardes"].values())>=0.65),
      "5_couverture_0.60_0.85": bool(0.60 <= m["couverture"] <= 0.85),
      "6_bat_baselines": bool(m["erreur_gardes"] <= m["erreur_gardes_baseline_n"]-0.02 and m["erreur_gardes"] <= m["erreur_globale"]-0.05),
    }
    out = {"metriques": m, "portes": portes, "toutes_portes_tenues": bool(all(portes.values())),
           "protocole_sha256": hashlib.sha256(open(os.path.join(HERE,"PROTOCOLE_GELE.md"),"rb").read()).hexdigest()}
    with open(os.path.join(HERE, "resultats.json"), "w") as f: json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
