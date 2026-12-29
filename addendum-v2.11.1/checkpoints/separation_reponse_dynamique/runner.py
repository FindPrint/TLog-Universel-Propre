#!/usr/bin/env python3
"""Separation reponse/dynamique. Protocole gele 90c6f350... avant calcul."""
import importlib.util, json, os, time
import numpy as np
from multiprocessing import Pool
from scipy.stats import norm

BASE = os.path.dirname(os.path.abspath(__file__))
MONO = "/home/hatch/workspace/tlog-prive-niveau-superieur/monolith/TLog_Universel_Propre.py"
N = 3200

def load_mono():
    spec = importlib.util.spec_from_file_location("mono_sep", MONO)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def std(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x - x.mean()) / (x.std() + 1e-12)

def gaussianize(x):
    x = np.asarray(x, float)
    order = np.argsort(x, kind="mergesort")
    ranks = np.empty(len(x), float); ranks[order] = np.arange(1, len(x) + 1)
    # egalites : rang moyen
    sx = x[order]; i = 0
    r_sorted = np.arange(1, len(x) + 1, dtype=float)
    while i < len(x):
        j = i
        while j + 1 < len(x) and sx[j + 1] == sx[i]: j += 1
        if j > i: r_sorted[i:j + 1] = r_sorted[i:j + 1].mean()
        i = j + 1
    ranks[order] = r_sorted
    return std(norm.ppf((ranks - 0.5) / len(x)))

def ar(rng, coefs, n=N + 1000):
    p = len(coefs); x = np.zeros(n); e = rng.normal(size=n)
    for t in range(p, n): x[t] = sum(coefs[i] * x[t - 1 - i] for i in range(p)) + e[t]
    return x[1000:]

def spectral(rng, beta, n=N):
    f = np.fft.rfftfreq(n); f[0] = f[1]
    amp = f ** (-beta / 2); ph = rng.uniform(0, 2 * np.pi, len(f))
    return np.fft.irfft(amp * np.exp(1j * ph), n=n)

def ode(rng, f, x0, dt=0.02, sub=5):
    x = np.array(x0, float) + rng.normal(scale=0.05, size=len(x0)); out = []
    for i in range(N * sub + 5000):
        x = x + dt * np.array(f(x))
        if i >= 5000 and i % sub == 0: out.append(x[0])
    return np.array(out[:N])

def gen(name, rng):
    # --- connus lineaires
    if name == "ar1_neg": return ar(rng, [-0.55])
    if name == "ar3": return ar(rng, [0.55, 0.25, -0.12])
    if name == "ma3":
        e = rng.normal(size=N + 3); return e[3:] + 0.5 * e[2:-1] - 0.4 * e[1:-2] + 0.2 * e[:-3]
    if name == "blue_noise": return spectral(rng, -0.6)
    if name == "ar2_b": return ar(rng, [0.85, -0.30])
    if name == "exp_kernel":
        k = np.exp(-np.arange(200) / 8.0); k /= np.sqrt((k ** 2).sum())
        return np.convolve(rng.normal(size=N + 200), k, mode="valid")[:N]
    # --- connus non lineaires
    if name == "chebyshev3":
        x = rng.uniform(-0.9, 0.9); out = []
        for i in range(N + 500):
            x = 4 * x ** 3 - 3 * x
            if i >= 500: out.append(x)
        return np.array(out)
    if name == "ricker":
        x = 0.5 + abs(rng.normal(scale=0.1)); out = []
        for i in range(N + 500):
            x = x * np.exp(2.8 * (1 - x))
            if i >= 500: out.append(x)
        return np.array(out)
    if name == "gauss_map":
        x = rng.normal(scale=0.3); out = []
        for i in range(N + 500):
            x = np.exp(-5.0 * x * x) - 0.6
            if i >= 500: out.append(x)
        return np.array(out)
    if name == "vanderpol":
        return ode(rng, lambda s: [s[1], 1.5 * (1 - s[0] ** 2) * s[1] - s[0]], [1.0, 0.0], dt=0.01, sub=10)
    if name == "nose_hoover":
        return ode(rng, lambda s: [s[1], -s[0] + s[1] * s[2], 1 - s[1] ** 2], [0.0, 1.0, 0.0], dt=0.01, sub=10)
    if name == "chua":
        def f(s):
            h = -1.27 * s[0] + 0.5 * (-0.68 + 1.27) * (abs(s[0] + 1) - abs(s[0] - 1))
            return [10 * (s[1] - s[0] - h), s[0] - s[1] + s[2], -14.87 * s[1]]
        return ode(rng, f, [0.1, 0.0, 0.0], dt=0.005, sub=20)
    # --- connus mixtes
    if name == "arch1":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(1, N + 1000): x[t] = np.sqrt(0.2 + 0.75 * x[t - 1] ** 2) * e[t]
        return x[1000:]
    if name == "bilinear":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(1, N + 1000): x[t] = 0.5 * x[t - 1] + 0.6 * x[t - 1] * e[t - 1] + e[t]
        return x[1000:]
    if name == "rc_ar":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000); a = rng.uniform(-0.2, 0.95, N + 1000)
        for t in range(1, N + 1000): x[t] = a[t] * x[t - 1] + e[t]
        return x[1000:]
    if name == "threshold_ma":
        e = rng.normal(size=N + 1)
        return e[1:] + np.where(e[:-1] > 0, 0.8, -0.5) * e[:-1]
    if name == "hetero_ar":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(1, N + 1000):
            v = 0.3 + 0.8 * x[t - 1] ** 2 / (1 + x[t - 1] ** 2)
            x[t] = 0.6 * x[t - 1] + np.sqrt(v) * e[t]
        return x[1000:]
    if name == "markov_mean":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000); s = 0
        for t in range(1, N + 1000):
            if rng.random() < 0.01: s = 1 - s
            mu = 1.2 if s else -1.2
            x[t] = mu + 0.55 * (x[t - 1] - mu) + e[t]
        return x[1000:]
    # --- reserves lineaires
    if name == "arma21":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(2, N + 1000): x[t] = 0.9 * x[t - 1] - 0.4 * x[t - 2] + e[t] + 0.5 * e[t - 1]
        return x[1000:]
    if name == "long_ma":
        k = 1.0 / (1 + np.arange(120)); k /= np.sqrt((k ** 2).sum())
        return np.convolve(rng.normal(size=N + 120), k, mode="valid")[:N]
    if name == "ar2_negosc": return ar(rng, [-0.7, -0.35])
    if name == "fgn_b06": return spectral(rng, 0.6)
    if name == "quasiperiodic":
        t = np.arange(N)
        return np.sin(2 * np.pi * t / 37 + rng.uniform(0, 6)) + 0.7 * np.sin(2 * np.pi * t / 13.7) + 0.4 * rng.normal(size=N)
    if name == "seasonal_ar":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(12, N + 1000): x[t] = 0.3 * x[t - 1] + 0.6 * x[t - 12] + e[t]
        return x[1000:]
    # --- reserves non lineaires
    if name == "thomas":
        b = 0.208186
        return ode(rng, lambda s: [np.sin(s[1]) - b * s[0], np.sin(s[2]) - b * s[1], np.sin(s[0]) - b * s[2]],
                   [0.1, 0.0, 0.0], dt=0.02, sub=5)
    if name == "sprott_b":
        return ode(rng, lambda s: [s[1] * s[2], s[0] - s[1], 1 - s[0] * s[1]], [1.0, 1.0, 0.0], dt=0.01, sub=10)
    if name == "sprott_f":
        return ode(rng, lambda s: [s[1] + s[2], -s[0] + 0.5 * s[1], s[0] ** 2 - s[2]], [0.1, 0.0, 0.0], dt=0.01, sub=10)
    if name == "lorenz96":
        nvar, F = 8, 8.0
        x = F + rng.normal(scale=0.01, size=nvar); out = []; dt = 0.01
        for i in range(N * 5 + 5000):
            dx = (np.roll(x, -1) - np.roll(x, 2)) * np.roll(x, 1) - x + F
            x = x + dt * dx
            if i >= 5000 and i % 5 == 0: out.append(x[0])
        return np.array(out[:N])
    if name == "standard_map":
        th, p = rng.uniform(0, 6.28), rng.normal(scale=0.5); out = []
        for i in range(N + 500):
            p = p + 5.0 * np.sin(th); th = (th + p) % (2 * np.pi)
            if i >= 500: out.append(np.sin(th))
        return np.array(out)
    if name == "forced_vdp":
        # van der Pol force, phase explicite
        s = np.array([1.0, 0.0, 0.0]); out = []; dt = 0.01
        for i in range(N * 10 + 5000):
            d = np.array([s[1], 2.0 * (1 - s[0] ** 2) * s[1] - s[0] + 1.2 * np.cos(s[2]), 1.1])
            s = s + dt * d
            if i >= 5000 and i % 10 == 0: out.append(s[0])
        return np.array(out[:N])
    # --- reserves mixtes
    if name == "egarch":
        x = np.zeros(N + 1000); ls2 = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(1, N + 1000):
            z = e[t - 1]
            ls2[t] = -0.1 + 0.92 * ls2[t - 1] + 0.25 * (abs(z) - 0.7979) - 0.10 * z
            x[t] = np.exp(ls2[t] / 2) * e[t]
        return x[1000:]
    if name == "markov_switch_mv":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000); s = 0
        for t in range(1, N + 1000):
            if rng.random() < 0.012: s = 1 - s
            mu, sd = (0.9, 1.6) if s else (-0.9, 0.5)
            x[t] = mu + 0.45 * (x[t - 1] - mu) + sd * e[t]
        return x[1000:]
    if name == "threshold_var":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(1, N + 1000):
            x[t] = 0.5 * x[t - 1] + (1.6 if abs(x[t - 1]) > 1 else 0.5) * e[t]
        return x[1000:]
    if name == "moe_ar":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(1, N + 1000):
            a = 0.9 / (1 + np.exp(-x[t - 1])) - 0.45
            x[t] = a * x[t - 1] + 0.8 * e[t]
        return x[1000:]
    if name == "stoch_cycle":
        x = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(2, N + 1000):
            amp = 1.0 + 0.35 * np.sin(t / 300.0)
            x[t] = amp * 1.1 * x[t - 1] - 0.55 * x[t - 2] + 0.6 * e[t]
            x[t] = np.clip(x[t], -8, 8)
        return x[1000:]
    if name == "mix_sine_arch":
        a = np.zeros(N + 1000); e = rng.normal(size=N + 1000)
        for t in range(1, N + 1000): a[t] = np.sqrt(0.25 + 0.7 * a[t - 1] ** 2) * e[t]
        t = np.arange(N)
        return std(a[1000:]) + 0.9 * np.sin(2 * np.pi * t / 61 + rng.uniform(0, 6))
    raise ValueError(name)

OBS = {
    "id": lambda x: x,
    "tanh1": lambda x: np.tanh(1.0 * std(x)),
    "arctan3": lambda x: np.arctan(3.0 * std(x)),
    "sign_sqrt": lambda x: np.sign(x) * np.sqrt(np.abs(std(x))),
    "sigmoid15": lambda x: 1 / (1 + np.exp(-1.5 * std(x))),
    "softclip": lambda x: std(x) / np.sqrt(1 + std(x) ** 2),
    "cube_std": lambda x: std(x) ** 3,
    "exp06": lambda x: np.exp(0.6 * std(x)),
    "sinh08": lambda x: np.sinh(0.8 * std(x)),
    "abs": lambda x: np.abs(std(x)),
    "square": lambda x: std(x) ** 2,
    "fold_cos": lambda x: np.cos(1.5 * std(x)),
    "abs_sqrt": lambda x: np.sqrt(np.abs(std(x))),
}
MONO_OBS = {"tanh1", "arctan3", "sign_sqrt", "sigmoid15", "softclip", "cube_std", "exp06", "sinh08"}
NONMONO = {"abs", "square", "fold_cos", "abs_sqrt"}

# (systeme, dynamique, reponse reelle, declaration)
KNOWN = [
    ("ar1_neg", "LINEAIRE", "id", "LINEAIRE"), ("ar3", "LINEAIRE", "id", "LINEAIRE"),
    ("ma3", "LINEAIRE", "id", "LINEAIRE"), ("blue_noise", "LINEAIRE", "tanh1", "MONOTONE"),
    ("ar2_b", "LINEAIRE", "arctan3", "MONOTONE"), ("exp_kernel", "LINEAIRE", "sign_sqrt", "MONOTONE"),
    ("chebyshev3", "NON_LINEAIRE", "id", "LINEAIRE"), ("ricker", "NON_LINEAIRE", "id", "LINEAIRE"),
    ("gauss_map", "NON_LINEAIRE", "id", "LINEAIRE"), ("vanderpol", "NON_LINEAIRE", "sigmoid15", "MONOTONE"),
    ("nose_hoover", "NON_LINEAIRE", "softclip", "MONOTONE"), ("chua", "NON_LINEAIRE", "cube_std", "MONOTONE"),
    ("arch1", "MIXTE", "id", "LINEAIRE"), ("bilinear", "MIXTE", "id", "LINEAIRE"),
    ("rc_ar", "MIXTE", "id", "LINEAIRE"), ("threshold_ma", "MIXTE", "exp06", "MONOTONE"),
    ("hetero_ar", "MIXTE", "sinh08", "MONOTONE"), ("markov_mean", "MIXTE", "tanh1", "MONOTONE"),
]
RESERVED = [
    ("arma21", "LINEAIRE", "id", "LINEAIRE"), ("long_ma", "LINEAIRE", "id", "LINEAIRE"),
    ("ar2_negosc", "LINEAIRE", "arctan3", "MONOTONE"), ("fgn_b06", "LINEAIRE", "cube_std", "MONOTONE"),
    ("quasiperiodic", "LINEAIRE", "abs", "NON_MONOTONE"),
    ("seasonal_ar", "LINEAIRE", "sigmoid15", "NON_DECLAREE"),
    ("thomas", "NON_LINEAIRE", "id", "LINEAIRE"), ("sprott_b", "NON_LINEAIRE", "id", "LINEAIRE"),
    ("sprott_f", "NON_LINEAIRE", "softclip", "MONOTONE"), ("lorenz96", "NON_LINEAIRE", "exp06", "MONOTONE"),
    ("standard_map", "NON_LINEAIRE", "square", "NON_MONOTONE"),
    ("forced_vdp", "NON_LINEAIRE", "fold_cos", "NON_DECLAREE"),
    ("egarch", "MIXTE", "id", "LINEAIRE"), ("markov_switch_mv", "MIXTE", "id", "LINEAIRE"),
    ("threshold_var", "MIXTE", "sign_sqrt", "MONOTONE"), ("moe_ar", "MIXTE", "sinh08", "MONOTONE"),
    ("stoch_cycle", "MIXTE", "fold_cos", "NON_MONOTONE"),
    ("mix_sine_arch", "MIXTE", "abs_sqrt", "NON_DECLAREE"),
]

def block_mean(x, k): return x[:len(x) // k * k].reshape(-1, k).mean(axis=1)

def baselines(x):
    lag1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
    X = np.column_stack([x[5 - i - 1:len(x) - i - 1] for i in range(5)]); y = x[5:]
    X1 = np.column_stack([np.ones(len(y)), X])
    coef, *_ = np.linalg.lstsq(X1, y, rcond=None); pred = X1 @ coef
    r2 = float(1 - np.var(y - pred) / np.var(y))
    t = np.arange(len(x)); slope = float(np.polyfit(t, x, 1)[0] * len(x) / (x.std() + 1e-12))
    return {"lag1": lag1, "ar5_r2": r2, "diff_ratio": float(np.std(np.diff(x)) / (x.std() + 1e-12)),
            "trend_slope": slope, "skew": float(np.mean(((x - x.mean()) / (x.std() + 1e-12)) ** 3))}

def one(task):
    split, idx, seed = task
    systems = KNOWN if split == "connu" else RESERVED
    name, dyn, obs, decl = systems[idx]
    path = os.path.join(BASE, "records", f"{split}_{idx}_{seed}.json")
    if os.path.exists(path): return path
    rec = {"split": split, "system": name, "dyn": dyn, "obs_name": obs,
           "declaration": decl, "seed": seed, "n": N,
           "scorable": decl in ("LINEAIRE", "MONOTONE")}
    if rec["scorable"]:
        m = load_mono(); rng = np.random.default_rng(seed)
        raw = gen(name, rng); x = std(OBS[obs](raw))[:N]
        g = gaussianize(x)  # separation : inversion par rangs, avant toute lecture
        rec["fields_micro"] = m.batterie_champs(g)
        rec["c1"] = m.c1_confinement(g); rec["c4"] = m.c4_ralentissement(g)
        rec["baselines"] = baselines(g)
        meso = std(block_mean(g, 4))
        rec["fields_meso"] = m.batterie_champs(meso)
        rng2 = np.random.default_rng(seed + 99991)
        rec["iaaft_meso"] = [m.batterie_champs(std(m.iaaft(meso, rng2))) for _ in range(3)]
    else:
        # abstention par construction du lecteur : aucune lecture de dynamique
        rec["fields_micro"] = None
    tmp = path + ".tmp"
    with open(tmp, "w") as f: json.dump(rec, f)
    os.replace(tmp, path); return path

def main():
    tasks = []
    for i in range(len(KNOWN)):
        for s in range(4): tasks.append(("connu", i, 20271401 + i * 100 + s))
    for i in range(len(RESERVED)):
        for s in range(3): tasks.append(("reserve", i, 20271501 + i * 100 + s))
    t = time.time()
    with Pool(2) as pool:
        for j, p in enumerate(pool.imap_unordered(one, tasks), 1):
            print(j, "/", len(tasks), os.path.basename(p), round(time.time() - t, 1), flush=True)
    print("DONE", len(tasks), round(time.time() - t, 1))

if __name__ == "__main__": main()
