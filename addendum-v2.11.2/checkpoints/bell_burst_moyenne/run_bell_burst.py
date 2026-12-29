#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bell-peak burst de moyenne seulement — runner du protocole gelé
PROTOCOLE_GELE.md (SHA c47925633dab384bd45d6d0530ba3033983d0670c37f1d4eb8047f5e431cec45).
Données 100 % synthétiques, graines famille 202729xx. Privé, rien publié.
Aucun seuil/générateur/graine ne change après le gel."""
import hashlib
import json
import math
import os

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
N = 600
CENTRES = [0.35, 0.5, 0.65, 0.42, 0.58, 0.35, 0.5, 0.65]


# ---------- lecteur gelé ----------
def _mad_sd(x):
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def lecteur(s):
    s = np.asarray(s, dtype=float)
    n = len(s)
    sd_rob = max(_mad_sd(s), 1e-12)
    blocs = s[: (n // 12) * 12].reshape(12, -1).mean(axis=1)
    taille_bloc = n // 12
    sigma_m = max(_mad_sd(blocs), 0.5 * sd_rob / math.sqrt(taille_bloc), 1e-12)
    csum = np.concatenate([[0.0], np.cumsum(s)])

    def moyenne(a, b):
        return (csum[b] - csum[a]) / (b - a)

    meilleur = None
    for L in (50, 80, 120):
        flanc = L // 2
        sd_c = sigma_m * math.sqrt(100.0 / L)
        for a in range(flanc, n - L - flanc + 1, 10):
            m_in = moyenne(a, a + L)
            m_g = moyenne(a - flanc, a)
            m_d = moyenne(a + L, a + L + flanc)
            c = m_in - 0.5 * (m_g + m_d)
            bump = abs(c) / sd_c
            if meilleur is None or bump > meilleur["bump"]:
                sgn = 1.0 if c >= 0 else -1.0
                retour = min(sgn * (m_in - m_g),
                             sgn * (m_in - m_d)) / sd_c
                meilleur = {"bump": float(bump), "retour": float(retour),
                            "amplitude": float(abs(c) / sd_rob),
                            "contraste": float(c), "zone": [int(a), int(a + L)],
                            "L": int(L), "signe": int(sgn)}
    tiers = n // 3
    durable_like = abs(s[-tiers:].mean() - s[:tiers].mean()) / sd_rob >= 1.0
    meilleur["durable_like"] = bool(durable_like)
    meilleur["sigma_m"] = float(sigma_m)
    meilleur["sd_rob"] = float(sd_rob)
    return meilleur


def alerte(rec, seuils):
    return bool(rec["bump"] >= seuils[0] and rec["retour"] >= seuils[1]
                and rec["amplitude"] >= seuils[2])


def baselines(s):
    s = np.asarray(s, dtype=float)
    n = len(s)
    sd_rob = max(_mad_sd(s), 1e-12)
    csum = np.concatenate([[0.0], np.cumsum(s)])
    cusum = 0.0
    for k in range(n // 10, n - n // 10 + 1, 5):
        d = abs((csum[n] - csum[k]) / (n - k) - csum[k] / k) / sd_rob
        cusum = max(cusum, d)
    med = np.median(s)
    fen = 0.0
    for a in range(0, n - 60 + 1, 10):
        d = abs(s[a:a + 60].mean() - med) / (sd_rob / math.sqrt(60))
        fen = max(fen, d)
    return {"cusum": float(cusum), "fenetre60": float(fen)}


# ---------- générateurs synthétiques ----------
def ar1(rng, rho, n=N):
    s = np.zeros(n)
    s[0] = rng.normal(0, 1)
    e = rng.normal(0, math.sqrt(1 - rho * rho), n)
    for i in range(1, n):
        s[i] = rho * s[i - 1] + e[i]
    return s


def ar2(rng, n=N):
    m = n + 2000
    s = np.zeros(m)
    e = rng.normal(0, 1, m)
    for i in range(2, m):
        s[i] = 1.0 * s[i - 1] - 0.3 * s[i - 2] + e[i]
    s = s / np.std(s)  # normalisation sd 1 sur la longue trajectoire
    return s[-n:]


def garch(rng, omega, alpha, beta, n=N):
    s = np.zeros(n)
    v = np.full(n, omega / (1 - alpha - beta))
    e = rng.normal(0, 1, n)
    s[0] = math.sqrt(v[0]) * e[0]
    for i in range(1, n):
        v[i] = omega + alpha * s[i - 1] ** 2 + beta * v[i - 1]
        s[i] = math.sqrt(v[i]) * e[i]
    return s


def markov_moyenne(rng, p_stay, mu, sd, n=N):
    st = np.zeros(n, dtype=int)
    st[0] = rng.integers(0, 2)
    u = rng.random(n)
    for i in range(1, n):
        st[i] = st[i - 1] if u[i] < p_stay else 1 - st[i - 1]
    return np.where(st == 0, -mu, mu) + rng.normal(0, sd, n)


def markov_variance(rng, p_stay, sd0, sd1, n=N):
    st = np.zeros(n, dtype=int)
    st[0] = rng.integers(0, 2)
    u = rng.random(n)
    for i in range(1, n):
        st[i] = st[i - 1] if u[i] < p_stay else 1 - st[i - 1]
    return np.where(st == 0, sd0, sd1) * rng.normal(0, 1, n)


def memoire_longue(rng, d, n=N):
    freqs = np.fft.rfftfreq(n)
    amp = np.zeros(len(freqs))
    amp[1:] = freqs[1:] ** (-d)
    phases = rng.uniform(0, 2 * np.pi, len(freqs))
    spec = amp * np.exp(1j * phases)
    spec[0] = 0
    s = np.fft.irfft(spec, n=n)
    return s / np.std(s)


def gen_calibration(kind, seed):
    rng = np.random.default_rng(seed)
    if kind == "blanc":
        return rng.normal(0, 1, N)
    if kind == "ar1_045":
        return ar1(rng, 0.45)
    if kind == "ar2":
        return ar2(rng)
    if kind == "garch_doux":
        return garch(rng, 0.05, 0.05, 0.90)
    if kind == "markov_098":
        return markov_moyenne(rng, 0.98, 0.9, 0.6)
    if kind == "memoire_longue_d025":
        return memoire_longue(rng, 0.25)
    raise ValueError(kind)


def gen_temoin(kind, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(N)
    if kind == "ar1_085":
        return ar1(rng, 0.85)
    if kind == "ar1_moins04":
        return ar1(rng, -0.4)
    if kind == "garch_fort":
        return garch(rng, 0.02, 0.14, 0.84)
    if kind == "memoire_longue_d04":
        return memoire_longue(rng, 0.4)
    if kind == "markov_persistant_0992":
        return markov_moyenne(rng, 0.992, 1.0, 0.55)
    if kind == "regime_variance_persistant":
        return markov_variance(rng, 0.99, 0.5, 1.6)
    if kind == "burst_variance_retour":
        s = rng.normal(0, 1, N)
        s[250:350] = rng.normal(0, 2.2, 100)
        return s
    if kind == "burst_frequence_retour":
        s = 0.4 * np.sin(2 * np.pi * t / 40) + rng.normal(0, 0.5, N)
        s[250:350] = (1.6 * np.sin(2 * np.pi * t[250:350] / 6)
                      + rng.normal(0, 0.5, 100))
        return s
    if kind == "tendance_lente":
        return np.linspace(-0.75, 0.75, N) + rng.normal(0, 1, N)
    if kind == "student_t4":
        return rng.standard_t(4, N) * math.sqrt(2.0 / 4.0)
    raise ValueError(kind)


def profil_burst(forme, duree, centre):
    debut = int(round(centre - duree / 2))
    prof = np.zeros(N)
    for t in range(debut, debut + duree):
        if forme == "plateau":
            prof[t] = 1.0
        else:  # trapèze, rampes 15 pas
            prof[t] = min(1.0, (t - debut + 1) / 15.0,
                          (debut + duree - t) / 15.0)
    return prof, debut


def gen_burst(cellule, seed, i):
    forme, duree, amp, base = cellule
    rng = np.random.default_rng(seed)
    s = rng.normal(0, 1, N) if base == "blanc" else ar1(rng, 0.5)
    centre = CENTRES[i] * N
    signe = 1.0 if i % 2 == 0 else -1.0
    prof, debut = profil_burst(forme, duree, centre)
    return s + signe * amp * prof, centre, debut


def gen_durable(kind, seed):
    rng = np.random.default_rng(seed)
    if kind == "shift_moyenne_blanc":
        s = rng.normal(0, 1, N); s[300:] += 1.8; return s
    if kind == "shift_moyenne_ar1":
        s = ar1(rng, 0.5); s[300:] += 1.8; return s
    if kind == "rampe_niveau":
        return np.linspace(0, 2, N) + rng.normal(0, 1, N)
    if kind == "shift_variance":
        s = rng.normal(0, 1, N); s[300:] = rng.normal(0, 2.2, 300); return s
    raise ValueError(kind)


def mesurer(groupe, kind, seed, s, extra=None):
    rec = {"groupe": groupe, "type": kind, "seed": int(seed)}
    rec.update(lecteur(s))
    rec.update(baselines(s))
    if extra:
        rec.update(extra)
    return rec


def main():
    cal_kinds = ["blanc", "ar1_045", "ar2", "garch_doux", "markov_098",
                 "memoire_longue_d025"]
    cal = []
    for idx, kind in enumerate(cal_kinds):
        for i in range(24):
            seed = 20272901 + 1000 * idx + i
            cal.append(mesurer("calibration", kind, seed,
                               gen_calibration(kind, seed)))
    # calibration des seuils, règle gelée
    grille = [(b, r, a) for b in (3.0, 3.5, 4.0, 4.5, 5.0)
              for r in (1.5, 2.0, 2.5, 3.0) for a in (0.5, 0.7, 0.9)]
    candidats = []
    for seuils in grille:
        fp = float(np.mean([alerte(r, seuils) for r in cal]))
        candidats.append((seuils, fp))
    valides = [(s, fp) for s, fp in candidats if fp <= 0.05]
    if valides:
        seuils, cal_fp = min(
            valides,
            key=lambda sf: (sf[0][0] / 3 + sf[0][1] / 1.5 + sf[0][2] / 0.5,
                            sf[0][0], sf[0][1], sf[0][2]))
        cal_ok = True
    else:
        seuils = (5.0, 3.0, 0.9)
        cal_fp = float(np.mean([alerte(r, seuils) for r in cal]))
        cal_ok = False
    # baselines : plus petit seuil grille fausses calibration <= 5 %
    seuils_base = {}
    for nom in ("cusum", "fenetre60"):
        choisi = 8.0
        for th in np.arange(2.0, 8.01, 0.5):
            if np.mean([r[nom] >= th for r in cal]) <= 0.05:
                choisi = float(th)
                break
        seuils_base[nom] = choisi

    temoin_kinds = ["ar1_085", "ar1_moins04", "garch_fort",
                    "memoire_longue_d04", "markov_persistant_0992",
                    "regime_variance_persistant", "burst_variance_retour",
                    "burst_frequence_retour", "tendance_lente", "student_t4"]
    temoins = []
    for idx, kind in enumerate(temoin_kinds):
        for i in range(24):
            seed = 20272951 + 1000 * idx + i
            temoins.append(mesurer("temoin_reserve", kind, seed,
                                   gen_temoin(kind, seed)))

    cellules = [(forme, duree, amp, base)
                for forme in ("plateau", "trapeze")
                for duree in (60, 120) for amp in (1.4, 2.0)
                for base in ("blanc", "ar1_05")]
    bursts = []
    for idx, cellule in enumerate(cellules):
        forme, duree, amp, base = cellule
        nom = "%s_d%d_A%s_%s" % (forme, duree, str(amp).replace(".", "p"), base)
        for i in range(8):
            seed = 20272981 + 1000 * idx + i
            s, centre, debut = gen_burst(cellule, seed, i)
            bursts.append(mesurer(
                "burst_reserve", nom, seed, s,
                {"forme": forme, "duree": duree, "amplitude_vraie": amp,
                 "base": base, "centre_vrai": centre, "debut_vrai": debut,
                 "signe_vrai": 1 if i % 2 == 0 else -1}))

    durable_kinds = ["shift_moyenne_blanc", "shift_moyenne_ar1",
                     "rampe_niveau", "shift_variance"]
    durables = []
    for idx, kind in enumerate(durable_kinds):
        for i in range(16):
            seed = 20272991 + 1000 * idx + i
            durables.append(mesurer("durable_reserve", kind, seed,
                                    gen_durable(kind, seed)))

    tous = cal + temoins + bursts + durables
    for rec in tous:
        rec["alerte"] = alerte(rec, seuils)
        rec["etiquette"] = ("BURST_MOYENNE" if rec["alerte"] else "ABSTENTION")
        rec["raison_abstention"] = (
            None if rec["alerte"] else
            ("durable_like" if rec["durable_like"]
             else "sous_seuil_ou_retour_insuffisant"))
        for nom in ("cusum", "fenetre60"):
            rec["alerte_" + nom] = bool(rec[nom] >= seuils_base[nom])
    for rec in bursts:
        rec["zone_contient_centre"] = bool(
            rec["zone"][0] <= rec["centre_vrai"] <= rec["zone"][1])
        rec["erreur_centre_zone"] = float(
            abs(0.5 * (rec["zone"][0] + rec["zone"][1]) - rec["centre_vrai"]))

    def taux(recs, cle="alerte"):
        return float(np.mean([r[cle] for r in recs])) if recs else None

    def par_type(recs):
        out = {}
        for kind in sorted({r["type"] for r in recs}):
            rs = [r for r in recs if r["type"] == kind]
            out[kind] = {"n": len(rs),
                         "alertes": int(sum(r["alerte"] for r in rs)),
                         "taux": taux(rs)}
        return out

    detectes = [r for r in bursts if r["alerte"]]
    portes = {
        "calibration_fausses": cal_fp,
        "calibration_ok": bool(cal_ok and cal_fp <= 0.05),
        "fausses_temoins_pool": taux(temoins),
        "fausses_temoins_max_type": max(
            v["taux"] for v in par_type(temoins).values()),
        "abstention_temoins": 1.0 - taux(temoins),
        "puissance_burst_pool": taux(bursts),
        "puissance_par_amplitude": {
            str(a): taux([r for r in bursts if r["amplitude_vraie"] == a])
            for a in (1.4, 2.0)},
        "puissance_par_duree": {
            str(d): taux([r for r in bursts if r["duree"] == d])
            for d in (60, 120)},
        "zone_contient_centre_detectes": (
            float(np.mean([r["zone_contient_centre"] for r in detectes]))
            if detectes else None),
        "n_detectes": len(detectes),
        "erreur_centre_zone_mediane_detectes": (
            float(np.median([r["erreur_centre_zone"] for r in detectes]))
            if detectes else None),
        "durable_classe_burst": taux(durables),
    }
    portes["toutes_tenues"] = bool(
        portes["calibration_ok"]
        and portes["fausses_temoins_pool"] <= 0.075
        and portes["fausses_temoins_max_type"] <= 1.0 / 3.0
        and portes["puissance_burst_pool"] >= 0.80
        and all(v >= 0.70 for v in portes["puissance_par_amplitude"].values())
        and all(v >= 0.70 for v in portes["puissance_par_duree"].values())
        and (portes["zone_contient_centre_detectes"] or 0) >= 0.80
        and portes["durable_classe_burst"] <= 0.10)

    baselines_out = {}
    for nom in ("cusum", "fenetre60"):
        cle = "alerte_" + nom
        baselines_out[nom] = {
            "seuil_calibration": seuils_base[nom],
            "fausses_calibration": taux(cal, cle),
            "fausses_temoins_reserves": taux(temoins, cle),
            "puissance_burst": taux(bursts, cle),
            "durable_classe_alerte": taux(durables, cle)}

    proto_sha = hashlib.sha256(
        open(os.path.join(BASE, "PROTOCOLE_GELE.md"), "rb").read()).hexdigest()
    out = {
        "protocole_sha256": proto_sha,
        "seuils_choisis_calibration": {
            "T_bump": seuils[0], "T_retour": seuils[1], "T_amp": seuils[2]},
        "calibration": {"n": len(cal), "fausses": cal_fp,
                        "par_type": par_type(cal)},
        "temoins_reserves": {"n": len(temoins), "par_type": par_type(temoins)},
        "burst_reserve": {"n": len(bursts), "par_cellule": par_type(bursts)},
        "durable_reserve": {"n": len(durables),
                            "par_type": par_type(durables)},
        "portes": portes,
        "baselines": baselines_out,
        "records": tous,
    }
    with open(os.path.join(BASE, "resultats.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    rec_dir = os.path.join(BASE, "records")
    os.makedirs(rec_dir, exist_ok=True)
    for j, rec in enumerate(tous):
        nom = "%04d_%s_%s_%d.json" % (j, rec["groupe"], rec["type"],
                                      rec["seed"])
        with open(os.path.join(rec_dir, nom), "w") as f:
            json.dump(rec, f, indent=1, ensure_ascii=False)
    print(json.dumps({"seuils": seuils, "portes": portes,
                      "baselines": baselines_out}, indent=1,
                     ensure_ascii=False))
    print("temoins", json.dumps(par_type(temoins), ensure_ascii=False))
    print("burst", json.dumps(par_type(bursts), ensure_ascii=False))
    print("durable", json.dumps(par_type(durables), ensure_ascii=False))
    print("calibration", json.dumps(par_type(cal), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
