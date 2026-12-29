#!/usr/bin/env python3
"""Transversal structure hors amplitude — protocole gelé PROTOCOLE_GELE.md
(SHA-256 d49c50e1c2c9e6653c3b100861a1a395860bb427d4502a03deda1410c9076378).
EEGMMIDB v1.0.0 PhysioNet DOI 10.13026/C28G6P, ODC-By 1.0.
Rejouable : télécharge les EDF déclarés si absents (hashes conservés),
extrait les snapshots, rotation complète calibration, évaluation gardée.
--skip-rotation réutilise les JSON de rotation existants.
"""
import csv, hashlib, json, math, pathlib, subprocess, sys, urllib.request
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MONO = ROOT / "monolith/TLog_Universel_Propre.py"
RAW = HERE / "data_raw"
CAL = list(range(1, 13))          # S001-S012
RES = list(range(13, 33))         # S013-S032 réservés
RUNS = [4, 8, 12]
FS = 160
TRAITS = ["spectral_entropy_C3", "spectral_entropy_C4",
          "band_ratio_C3", "band_ratio_C4",
          "hjorth_mobility_C3", "hjorth_mobility_C4",
          "zero_cross_rate_C3", "zero_cross_rate_C4"]
FAM = [["spectral_entropy_C3", "spectral_entropy_C4", "band_ratio_C3", "band_ratio_C4"],
       ["hjorth_mobility_C3", "hjorth_mobility_C4", "zero_cross_rate_C3", "zero_cross_rate_C4"]]

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()

def download(subj, run):
    name = f"S{subj:03d}R{run:02d}.edf"
    url = f"https://physionet.org/files/eegmmidb/1.0.0/S{subj:03d}/{name}"
    path = RAW / name
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "tlog-transversal-structure/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            path.write_bytes(r.read())
    b = path.read_bytes()
    return name, url, len(b), sha256_bytes(b), path

def parse_edf(path):
    """EDF+ minimal : signaux physiques + annotations TAL."""
    raw = path.read_bytes()
    def field(off, n): return raw[off:off+n].decode("ascii", "replace").strip()
    header_bytes = int(field(184, 8)); nrec = int(field(236, 8))
    dur = float(field(244, 8)); ns = int(field(252, 4))
    off = 256
    def block(width):
        nonlocal off
        vals = [raw[off+i*width:off+(i+1)*width].decode("ascii", "replace").strip()
                for i in range(ns)]
        off += width * ns
        return vals
    labels = block(16); block(80); block(8)
    pmin = [float(x) for x in block(8)]; pmax = [float(x) for x in block(8)]
    dmin = [float(x) for x in block(8)]; dmax = [float(x) for x in block(8)]
    block(80); nr = [int(x) for x in block(8)]; block(32)
    assert off == header_bytes, (off, header_bytes)
    data = np.frombuffer(raw, dtype="<i2", offset=header_bytes)
    rec_len = sum(nr)
    assert len(data) >= nrec * rec_len, (len(data), nrec, rec_len)
    signals, annotations = {}, []
    starts = np.cumsum([0] + nr)
    for i, lab in enumerate(labels):
        chunks = [data[r*rec_len+starts[i]: r*rec_len+starts[i+1]] for r in range(nrec)]
        sig = np.concatenate(chunks)
        if lab == "EDF Annotations":
            annotations = parse_tal(sig.tobytes())
        else:
            scale = (pmax[i]-pmin[i]) / (dmax[i]-dmin[i])
            phys = (sig.astype(float) - dmin[i]) * scale + pmin[i]
            signals[lab.rstrip(".").strip()] = (phys, nr[i] / dur)
    return signals, annotations

def parse_tal(b):
    out = []
    for tal in b.split(b"\x00"):
        if not tal.strip():
            continue
        parts = tal.split(b"\x14")
        head = parts[0].decode("ascii", "replace")
        if "\x15" in head:
            onset, duration = head.split("\x15", 1)
            duration = float(duration) if duration else None
        else:
            onset, duration = head, None
        try:
            onset = float(onset)
        except ValueError:
            continue
        for txt in parts[1:]:
            t = txt.decode("ascii", "replace").strip()
            if t:
                out.append((onset, duration, t))
    return out

def traits_window(x):
    """x: 480 échantillons 160 Hz. Retourne dict traits canal + log_rms canal."""
    n = len(x)
    t = np.arange(n)
    xd = x - np.polyval(np.polyfit(t, x, 1), t)          # détendage linéaire
    spec_full = np.fft.rfft(xd)
    freqs = np.fft.rfftfreq(n, 1.0 / FS)
    band = (freqs >= 4) & (freqs <= 40)
    bp = np.fft.irfft(np.where(band, spec_full, 0), n)   # passe-bande 4-40
    hann = np.hanning(n)
    power = np.abs(np.fft.rfft(xd * hann)) ** 2
    p = power[band]; p = p / p.sum()
    ent = float(-(p * np.log(p + 1e-12)).sum() / math.log(len(p)))
    mu = (freqs >= 8) & (freqs <= 13)
    band_ratio = float(power[mu].sum() / power[band].sum())
    d1, d2 = np.diff(bp), np.diff(np.diff(bp))
    mob = float(np.sqrt(d2.var() / max(d1.var(), 1e-12)))
    zc = float((np.diff(np.sign(bp - bp.mean())) != 0).mean())
    log_rms = float(np.log(np.sqrt((bp ** 2).mean())))
    return ent, band_ratio, mob, zc, log_rms

def auc(s, y):
    s, y = np.asarray(s, float), np.asarray(y, int)
    pos, neg = s[y == 1], s[y == 0]
    return float((pos[:, None] > neg).mean() + 0.5 * (pos[:, None] == neg).mean())

def main():
    skip_rotation = "--skip-rotation" in sys.argv
    RAW.mkdir(exist_ok=True)
    downloads, rows, exclusions = [], [], []
    for bloc, subjects in [(0, CAL), (1, RES)]:
        for subj in subjects:
            for run in RUNS:
                name, url, nbytes, sha, path = download(subj, run)
                downloads.append(dict(fichier=name, url=url, octets=nbytes, sha256=sha))
                try:
                    signals, anns = parse_edf(path)
                except Exception as e:
                    exclusions.append(dict(sujet=subj, run=run, raison=f"edf_illisible:{e}"))
                    continue
                if "C3" not in signals or "C4" not in signals:
                    exclusions.append(dict(sujet=subj, run=run, raison="canal_C3_C4_absent"))
                    continue
                for onset, duration, txt in anns:
                    if txt not in ("T1", "T2"):
                        continue
                    if duration is None or duration < 3.5:
                        exclusions.append(dict(sujet=subj, run=run, raison="duree_<3.5s",
                                               onset=onset, duree=duration, code=txt))
                        continue
                    i0 = int(round((onset + 0.5) * FS)); i1 = i0 + 480
                    vals, log_rms_ch = {}, []
                    ok = True
                    for ch in ("C3", "C4"):
                        sig, fs = signals[ch]
                        if fs != FS or i1 > len(sig):
                            ok = False; break
                        ent, br, mob, zc, lr = traits_window(sig[i0:i1])
                        vals[f"spectral_entropy_{ch}"] = ent
                        vals[f"band_ratio_{ch}"] = br
                        vals[f"hjorth_mobility_{ch}"] = mob
                        vals[f"zero_cross_rate_{ch}"] = zc
                        log_rms_ch.append(lr)
                    if not ok or not all(math.isfinite(v) for v in vals.values()):
                        exclusions.append(dict(sujet=subj, run=run, raison="fenetre_invalide",
                                               onset=onset, code=txt))
                        continue
                    rows.append(dict(bloc=bloc, groupe=subj, sujet=f"S{subj:03d}", run=run,
                                     onset_s=onset, duree_s=duration,
                                     label=1 if txt == "T2" else 0,
                                     log_rms=float(np.mean(log_rms_ch)), **vals))
    cal = [r for r in rows if r["bloc"] == 0]
    res = [r for r in rows if r["bloc"] == 1]
    # score gelé : directions et z sur calibration seulement
    dirs, mus, sds, auc_cal_trait = {}, {}, {}, {}
    lab_cal = [r["label"] for r in cal]
    for t in TRAITS:
        v = np.array([r[t] for r in cal])
        a = auc(v, lab_cal); auc_cal_trait[t] = a
        dirs[t] = 1 if a >= 0.5 else -1; mus[t] = float(v.mean()); sds[t] = float(v.std())
    for r in rows:
        r["score"] = float(np.mean([dirs[t] * (r[t] - mus[t]) / sds[t] for t in TRAITS]))
    # seuil Youden calibration (descriptif)
    sc = np.array([r["score"] for r in cal]); lc = np.array(lab_cal)
    cand = np.unique(sc)
    youden = max(cand, key=lambda th: (sc[lc == 1] >= th).mean() + (sc[lc == 0] < th).mean() - 1)
    # CSV
    with open(HERE / "fenetres.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["bloc", "groupe", "sujet", "run", "onset_s",
                                          "duree_s", "label", "score", "log_rms"] + TRAITS)
        w.writeheader(); w.writerows(rows)
    with open(HERE / "evaluation.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["score", "log_rms", "label", "groupe", "bloc"])
        for r in rows: w.writerow([r["score"], r["log_rms"], r["label"], r["groupe"], r["bloc"]])
    with open(HERE / "snapshots_calibration.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(TRAITS)
        for r in cal: w.writerow([r[t] for t in TRAITS])
    with open(HERE / "telechargements.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["fichier", "url", "octets", "sha256"])
        w.writeheader(); w.writerows(downloads)
    dico = [("bloc", "0 calibration S001-S012, 1 réservés S013-S032 (sujets disjoints)"),
            ("groupe", "numéro de sujet source (groupe déclaré évaluation gardée)"),
            ("sujet", "identifiant sujet source EEGMMIDB"),
            ("run", "run source 4, 8 ou 12 (imagerie poing gauche/droit)"),
            ("onset_s", "début annoté de l'essai, secondes dans le run"),
            ("duree_s", "durée annotée de l'essai, secondes"),
            ("label", "1 = T2 imagerie poing droit, 0 = T1 imagerie poing gauche"),
            ("score", "moyenne z calibration des 8 traits structure, directions AUC calibration"),
            ("log_rms", "baseline amplitude déclarée : moyenne log RMS passe-bande 4-40 Hz C3/C4")]
    for ch in ("C3", "C4"):
        dico += [(f"spectral_entropy_{ch}", f"entropie spectrale normalisée 4-40 Hz, canal {ch}"),
                 (f"band_ratio_{ch}", f"puissance 8-13 Hz / 4-40 Hz, canal {ch}"),
                 (f"hjorth_mobility_{ch}", f"mobilité de Hjorth passe-bande 4-40 Hz, canal {ch}"),
                 (f"zero_cross_rate_{ch}", f"taux de passages par zéro passe-bande, canal {ch}")]
    with open(HERE / "dictionnaire_colonnes.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["colonne", "definition", "nature", "source"])
        for c, d in dico:
            w.writerow([c, d, "mesure instrumentale dérivée (formule gelée)" if c not in
                        ("bloc", "groupe", "sujet", "run", "label") else "annotation/identifiant source",
                        "EEGMMIDB v1.0.0 PhysioNet DOI 10.13026/C28G6P ODC-By 1.0"])
    # rotation complète calibration
    def run_cmd(cmd, out):
        p = subprocess.run(cmd, capture_output=True, text=True)
        pathlib.Path(str(out) + ".stdout").write_text(p.stdout)
        pathlib.Path(str(out) + ".stderr").write_text(p.stderr)
        return p.returncode
    rotation = {}
    rot_rows = []
    for t in TRAITS:
        out = HERE / f"rotation_{t}.json"
        if not (skip_rotation and out.exists()):
            rc = run_cmd([sys.executable, str(MONO), "--rotation",
                          "--input", str(HERE / "snapshots_calibration.csv"),
                          "--control", t, "--seed", "20261229", "--n-null", "0",
                          "--n-boot", "50", "--families-json", json.dumps(FAM),
                          "--politique-primaire", "abstention",
                          "--output", str(out)], out)
        else:
            rc = 0
        d = json.loads(out.read_text()) if out.exists() else {}
        sp = d.get("selection_primaire") or {}
        rotation[t] = dict(rc=rc, statut_primaire=sp.get("statut"),
                           primaire=sp.get("primaire"),
                           maxsep_primaire=sp.get("maxsep_primaire"),
                           axes_non_eligibles=sp.get("axes_non_eligibles"),
                           classement=sp.get("classement_maxsep"))
        for loupe in ("rotations_familles", "rotations_brutes"):
            pc = ((d.get(loupe) or {}).get("par_controle") or {})
            for controle, v in pc.items():
                if not isinstance(v, dict):
                    continue
                rot_rows.append(dict(run_controle_entree=t, loupe=loupe, controle=controle,
                                     maxsep=v.get("maxsep"), seuil_controle=v.get("seuil_controle"),
                                     seuil_pct=v.get("seuil_pct"),
                                     statut_anti_bord=v.get("statut_anti_bord"),
                                     verdict_axe=v.get("verdict_axe"),
                                     p_permutation=v.get("p_permutation")))
        print("rotation", t, "rc", rc, sp.get("statut"), sp.get("primaire"), flush=True)
    with open(HERE / "rotation_par_controle.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["run_controle_entree", "loupe", "controle", "maxsep",
                                          "seuil_controle", "seuil_pct", "statut_anti_bord",
                                          "verdict_axe", "p_permutation"])
        w.writeheader(); w.writerows(rot_rows)
    # évaluation gardée
    out = HERE / "evaluation_gardee.json"
    rc_ev = run_cmd([sys.executable, str(MONO), "--evaluation-gardee",
                     "--enable-evaluation-gardee", "--input", str(HERE / "evaluation.csv"),
                     "--score", "score", "--baseline", "log_rms", "--label", "label",
                     "--groupe", "groupe", "--bloc", "bloc", "--gain-min", "0.03",
                     "--n-null", "199", "--seed", "20261229", "--output", str(out)], out)
    ev = json.loads(out.read_text()) if out.exists() else {}
    # par sujet réservé + seuil gelé descriptif
    par_sujet = []
    for subj in RES:
        rr = [r for r in res if r["groupe"] == subj]
        if not rr: continue
        lab = [r["label"] for r in rr]
        par_sujet.append(dict(sujet=f"S{subj:03d}", n=len(rr), n_droit=sum(lab),
                              n_gauche=len(lab) - sum(lab),
                              auc_score=auc([r["score"] for r in rr], lab),
                              auc_baseline=auc([r["log_rms"] for r in rr], lab)))
    with open(HERE / "evaluation_par_sujet.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sujet", "n", "n_droit", "n_gauche",
                                          "auc_score", "auc_baseline"])
        w.writeheader(); w.writerows(par_sujet)
    sr = np.array([r["score"] for r in res]); lr_ = np.array([r["label"] for r in res])
    result = dict(
        protocole_sha256="d49c50e1c2c9e6653c3b100861a1a395860bb427d4502a03deda1410c9076378",
        n_cal=len(cal), n_res=len(res),
        n_cal_droit=int(sum(lab_cal)), n_res_droit=int(lr_.sum()),
        sujets_cal=[f"S{s:03d}" for s in CAL], sujets_res=[f"S{s:03d}" for s in RES],
        exclusions=exclusions, n_exclusions=len(exclusions),
        directions=dirs, auc_calibration_trait=auc_cal_trait,
        auc_calibration_score=auc(sc, lc),
        auc_calibration_baseline_brute=auc([r["log_rms"] for r in cal], lab_cal),
        seuil_youden_calibration=float(youden),
        sensibilite_reservee_seuil_gel=float((sr[lr_ == 1] >= youden).mean()),
        specificite_reservee_seuil_gel=float((sr[lr_ == 0] < youden).mean()),
        rotation=rotation, evaluation_rc=rc_ev, evaluation=ev,
        par_sujet_reserve=par_sujet,
        monolithe_sha256=sha256_bytes(MONO.read_bytes()))
    (HERE / "resultats.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(json.dumps({k: result[k] for k in
                      ("n_cal", "n_res", "n_exclusions", "directions",
                       "auc_calibration_score", "auc_calibration_baseline_brute")},
                     indent=1, ensure_ascii=False))
    print(json.dumps(ev.get("hors_echantillon"), indent=1))
    print("statut", ev.get("statut"), "nul", json.dumps(ev.get("nul_transversal"))[:400])

if __name__ == "__main__":
    main()
