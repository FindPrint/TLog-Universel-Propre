#!/usr/bin/env python3
"""TEST 2 latéralisation sujets neufs — protocole gelé PROTOCOLE_GELE.md
(SHA-256 7140684e6de9a104aaa7d9e9d9098e0e460d9c9f710fd4d57462b26ab37562a5).
EEGMMIDB v1.0.0 PhysioNet DOI 10.13026/C28G6P, ODC-By 1.0.
Calibration S001-S012 réutilisée depuis transversal_structure/fenetres.csv
bloc 0 (déjà vus ; échelle z + directions secondaire + rotation seulement).
Réservés neufs S033-S052 téléchargés si absents (hashes conservés).
Parseur EDF+ et traits repris de transversal_structure/analyse.py
(SHA-256 9554069af5d90bc8f5ee54bbc193845105b668dac7cd17dc7eace43b61de6397).
--skip-rotation réutilise les JSON de rotation existants.
EDF bruts supprimés en fin de run sauf --keep-raw.
"""
import csv, hashlib, json, math, pathlib, statistics, subprocess, sys, urllib.request
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MONO = ROOT / "monolith/TLog_Universel_Propre.py"
CAL_CSV = HERE.parent / "transversal_structure" / "fenetres.csv"
CAL_CSV_SHA = "d0abb51cc33a6177906d0e34c9a306eeaec743d7367b169fc18d86843b60f544"
PROTOCOLE_SHA = "7140684e6de9a104aaa7d9e9d9098e0e460d9c9f710fd4d57462b26ab37562a5"
RAW = HERE / "data_raw"
CAL = list(range(1, 13))           # S001-S012 existants
RES = list(range(33, 53))          # S033-S052 neufs réservés
RUNS = [4, 8, 12]
FS = 160
BASES = ["spectral_entropy", "band_ratio", "hjorth_mobility", "zero_cross_rate"]
TRAITS = [f"{b}_{ch}" for b in BASES for ch in ("C3", "C4")]
# ordre historique du test précédent pour les colonnes traits
TRAITS = ["spectral_entropy_C3", "spectral_entropy_C4",
          "band_ratio_C3", "band_ratio_C4",
          "hjorth_mobility_C3", "hjorth_mobility_C4",
          "zero_cross_rate_C3", "zero_cross_rate_C4"]
CONTRASTES = [f"D_{b}" for b in BASES]
FAM = [["D_spectral_entropy", "D_band_ratio"],
       ["D_hjorth_mobility", "D_zero_cross_rate"]]

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()

def download(subj, run):
    name = f"S{subj:03d}R{run:02d}.edf"
    url = f"https://physionet.org/files/eegmmidb/1.0.0/S{subj:03d}/{name}"
    path = RAW / name
    if not path.exists():
        last = None
        for _ in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "tlog-lateralisation/1.0"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    path.write_bytes(r.read())
                break
            except Exception as e:  # réessai téléchargement seulement
                last = e
        else:
            raise last
    b = path.read_bytes()
    return name, url, len(b), sha256_bytes(b), path

def parse_edf(path):
    """EDF+ minimal : signaux physiques + annotations TAL (repris tel quel)."""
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
    """x: 480 échantillons 160 Hz. Traits canal + log_rms canal (repris tel quel)."""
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
    keep_raw = "--keep-raw" in sys.argv
    # calibration existante, hash vérifié, bloc 0 seulement
    assert sha256_bytes(CAL_CSV.read_bytes()) == CAL_CSV_SHA, "hash calibration inattendu"
    rows = []
    with open(CAL_CSV, newline="") as f:
        for r in csv.DictReader(f):
            if int(r["bloc"]) != 0:
                continue
            rows.append(dict(bloc=0, groupe=int(r["groupe"]), sujet=r["sujet"],
                             run=int(r["run"]), onset_s=float(r["onset_s"]),
                             duree_s=float(r["duree_s"]), label=int(r["label"]),
                             log_rms=float(r["log_rms"]),
                             **{t: float(r[t]) for t in TRAITS}))
    assert len(rows) == 540 and sorted({r["groupe"] for r in rows}) == CAL
    # réservés neufs : téléchargement + extraction, mêmes fenêtres/traits
    RAW.mkdir(exist_ok=True)
    downloads, exclusions = [], []
    for subj in RES:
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
                rows.append(dict(bloc=1, groupe=subj, sujet=f"S{subj:03d}", run=run,
                                 onset_s=onset, duree_s=duration,
                                 label=1 if txt == "T2" else 0,
                                 log_rms=float(np.mean(log_rms_ch)), **vals))
            print("extrait", name, flush=True)
    cal = [r for r in rows if r["bloc"] == 0]
    res = [r for r in rows if r["bloc"] == 1]
    # contrastes déclarés D = C4 - C3
    for r in rows:
        for b in BASES:
            r[f"D_{b}"] = r[f"{b}_C4"] - r[f"{b}_C3"]
    # échelle z + directions secondaire : calibration seulement
    lab_cal = [r["label"] for r in cal]
    mus, sds, dirs_secondaire, auc_cal_contraste = {}, {}, {}, {}
    for c in CONTRASTES:
        v = np.array([r[c] for r in cal])
        a = auc(v, lab_cal); auc_cal_contraste[c] = a
        dirs_secondaire[c] = 1 if a >= 0.5 else -1
        mus[c] = float(v.mean()); sds[c] = float(v.std())  # ddof=0
    for r in rows:
        # primaire : direction + physiologique gelée, jamais apprise
        r["score_primaire"] = float((r["D_band_ratio"] - mus["D_band_ratio"]) / sds["D_band_ratio"])
        r["score_secondaire"] = float(np.mean(
            [dirs_secondaire[c] * (r[c] - mus[c]) / sds[c] for c in CONTRASTES]))
    # AUC déclarées (directions gelées : primaire +, baseline brute)
    def aucs(sub):
        lab = [r["label"] for r in sub]
        return dict(primaire=auc([r["score_primaire"] for r in sub], lab),
                    secondaire=auc([r["score_secondaire"] for r in sub], lab),
                    baseline=auc([r["log_rms"] for r in sub], lab))
    auc_cal, auc_res = aucs(cal), aucs(res)
    gain_primaire = auc_res["primaire"] - auc_res["baseline"]
    gain_secondaire = auc_res["secondaire"] - auc_res["baseline"]
    porte = bool(gain_primaire > 0.03)
    # CSV
    cols = (["bloc", "groupe", "sujet", "run", "onset_s", "duree_s", "label",
             "score_primaire", "score_secondaire", "log_rms"] + TRAITS + CONTRASTES)
    with open(HERE / "fenetres.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in rows: w.writerow({c: r[c] for c in cols})
    with open(HERE / "evaluation.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["score_primaire", "log_rms", "label", "groupe", "bloc"])
        for r in rows: w.writerow([r["score_primaire"], r["log_rms"], r["label"], r["groupe"], r["bloc"]])
    with open(HERE / "snapshots_calibration_contrastes.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(CONTRASTES)
        for r in cal: w.writerow([r[c] for c in CONTRASTES])
    with open(HERE / "telechargements.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["fichier", "url", "octets", "sha256"])
        w.writeheader(); w.writerows(downloads)
    dico = [("bloc", "0 calibration S001-S012 existants deja vus, 1 reserves neufs S033-S052 (sujets disjoints)"),
            ("groupe", "numero de sujet source (groupe declare evaluation gardee)"),
            ("sujet", "identifiant sujet source EEGMMIDB"),
            ("run", "run source 4, 8 ou 12 (imagerie poing gauche/droit)"),
            ("onset_s", "debut annote de l'essai, secondes dans le run"),
            ("duree_s", "duree annotee de l'essai, secondes"),
            ("label", "1 = T2 imagerie poing droit, 0 = T1 imagerie poing gauche"),
            ("score_primaire", "z calibration de D_band_ratio, direction + physiologique gelee"),
            ("score_secondaire", "moyenne z calibration des 4 contrastes, directions signe AUC calibration (descriptif)"),
            ("log_rms", "baseline amplitude declaree : moyenne log RMS passe-bande 4-40 Hz C3/C4")]
    for ch in ("C3", "C4"):
        dico += [(f"spectral_entropy_{ch}", f"entropie spectrale normalisee 4-40 Hz, canal {ch}"),
                 (f"band_ratio_{ch}", f"puissance 8-13 Hz / 4-40 Hz, canal {ch}"),
                 (f"hjorth_mobility_{ch}", f"mobilite de Hjorth passe-bande 4-40 Hz, canal {ch}"),
                 (f"zero_cross_rate_{ch}", f"taux de passages par zero passe-bande, canal {ch}")]
    for b in BASES:
        dico.append((f"D_{b}", f"contraste lateral declare {b}_C4 - {b}_C3"))
    with open(HERE / "dictionnaire_colonnes.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["colonne", "definition", "nature", "source"])
        for c, d in dico:
            w.writerow([c, d, "mesure instrumentale derivee (formule gelee)" if c not in
                        ("bloc", "groupe", "sujet", "run", "label") else "annotation/identifiant source",
                        "EEGMMIDB v1.0.0 PhysioNet DOI 10.13026/C28G6P ODC-By 1.0"])
    # rotation complète calibration, 4 contrastes seulement
    def run_cmd(cmd, out):
        p = subprocess.run(cmd, capture_output=True, text=True)
        pathlib.Path(str(out) + ".stdout").write_text(p.stdout)
        pathlib.Path(str(out) + ".stderr").write_text(p.stderr)
        return p.returncode
    rotation, rot_rows = {}, []
    for c in CONTRASTES:
        out = HERE / f"rotation_{c}.json"
        if not (skip_rotation and out.exists()):
            rc = run_cmd([sys.executable, str(MONO), "--rotation",
                          "--input", str(HERE / "snapshots_calibration_contrastes.csv"),
                          "--control", c, "--seed", "20261229", "--n-null", "0",
                          "--n-boot", "50", "--families-json", json.dumps(FAM),
                          "--politique-primaire", "abstention",
                          "--output", str(out)], out)
        else:
            rc = 0
        d = json.loads(out.read_text()) if out.exists() else {}
        sp = d.get("selection_primaire") or {}
        rotation[c] = dict(rc=rc, statut_primaire=sp.get("statut"),
                           primaire=sp.get("primaire"),
                           maxsep_primaire=sp.get("maxsep_primaire"),
                           axes_non_eligibles=sp.get("axes_non_eligibles"),
                           classement=sp.get("classement_maxsep"))
        for loupe in ("rotations_familles", "rotations_brutes"):
            pc = ((d.get(loupe) or {}).get("par_controle") or {})
            for controle, v in pc.items():
                if not isinstance(v, dict):
                    continue
                rot_rows.append(dict(run_controle_entree=c, loupe=loupe, controle=controle,
                                     maxsep=v.get("maxsep"), seuil_controle=v.get("seuil_controle"),
                                     seuil_pct=v.get("seuil_pct"),
                                     statut_anti_bord=v.get("statut_anti_bord"),
                                     verdict_axe=v.get("verdict_axe"),
                                     p_permutation=v.get("p_permutation")))
        print("rotation", c, "rc", rc, sp.get("statut"), sp.get("primaire"), flush=True)
    with open(HERE / "rotation_par_controle.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["run_controle_entree", "loupe", "controle", "maxsep",
                                          "seuil_controle", "seuil_pct", "statut_anti_bord",
                                          "verdict_axe", "p_permutation"])
        w.writeheader(); w.writerows(rot_rows)
    # évaluation gardée monolithe, primaire vs baseline
    out = HERE / "evaluation_gardee.json"
    rc_ev = run_cmd([sys.executable, str(MONO), "--evaluation-gardee",
                     "--enable-evaluation-gardee", "--input", str(HERE / "evaluation.csv"),
                     "--score", "score_primaire", "--baseline", "log_rms", "--label", "label",
                     "--groupe", "groupe", "--bloc", "bloc", "--gain-min", "0.03",
                     "--n-null", "199", "--seed", "20261229", "--output", str(out)], out)
    ev = json.loads(out.read_text()) if out.exists() else {}
    # par sujet réservé, directions déclarées
    par_sujet = []
    for subj in RES:
        rr = [r for r in res if r["groupe"] == subj]
        if not rr: continue
        a = aucs(rr); lab = [r["label"] for r in rr]
        par_sujet.append(dict(sujet=f"S{subj:03d}", n=len(rr), n_droit=sum(lab),
                              n_gauche=len(lab) - sum(lab),
                              auc_primaire=a["primaire"], auc_secondaire=a["secondaire"],
                              auc_baseline=a["baseline"],
                              gain_primaire=a["primaire"] - a["baseline"]))
    with open(HERE / "evaluation_par_sujet.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sujet", "n", "n_droit", "n_gauche", "auc_primaire",
                                          "auc_secondaire", "auc_baseline", "gain_primaire"])
        w.writeheader(); w.writerows(par_sujet)
    result = dict(
        protocole_sha256=PROTOCOLE_SHA,
        calibration_source="transversal_structure/fenetres.csv bloc 0",
        calibration_source_sha256=CAL_CSV_SHA,
        n_cal=len(cal), n_res=len(res),
        n_cal_droit=int(sum(lab_cal)), n_res_droit=int(sum(r["label"] for r in res)),
        sujets_cal=[f"S{s:03d}" for s in CAL], sujets_res=[f"S{s:03d}" for s in RES],
        exclusions=exclusions, n_exclusions=len(exclusions),
        contrastes="D = trait_C4 - trait_C3 pour chaque trait",
        moyenne_calibration_contraste=mus, ecart_type_calibration_contraste=sds,
        auc_calibration_contraste=auc_cal_contraste,
        directions_secondaire=dirs_secondaire,
        direction_primaire="+ physiologique gelee (jamais apprise)",
        auc_calibration=auc_cal, auc_reserve=auc_res,
        gain_primaire_reserve=gain_primaire, gain_secondaire_reserve=gain_secondaire,
        auc_primaire_moins_0_5=auc_res["primaire"] - 0.5,
        porte_gain_superieur_0_03=porte,
        medianes_par_sujet_reserve=dict(
            primaire=statistics.median([p["auc_primaire"] for p in par_sujet]),
            secondaire=statistics.median([p["auc_secondaire"] for p in par_sujet]),
            baseline=statistics.median([p["auc_baseline"] for p in par_sujet])),
        n_sujets_primaire_superieur_baseline=int(
            sum(1 for p in par_sujet if p["auc_primaire"] > p["auc_baseline"])),
        n_sujets_primaire_auc_au_moins_0_60=int(
            sum(1 for p in par_sujet if p["auc_primaire"] >= 0.60)),
        rotation=rotation, evaluation_rc=rc_ev, evaluation=ev,
        par_sujet_reserve=par_sujet,
        telechargements_octets_total=int(sum(d["octets"] for d in downloads)),
        monolithe_sha256=sha256_bytes(MONO.read_bytes()))
    (HERE / "resultats.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(json.dumps({k: result[k] for k in
                      ("n_cal", "n_res", "n_exclusions", "auc_calibration_contraste",
                       "directions_secondaire", "auc_calibration", "auc_reserve",
                       "gain_primaire_reserve", "gain_secondaire_reserve",
                       "porte_gain_superieur_0_03")}, indent=1, ensure_ascii=False))
    print("evaluation monolithe statut", ev.get("statut"),
          "directions", json.dumps(ev.get("directions_apprises_calibration")),
          "hors_echantillon", json.dumps(ev.get("hors_echantillon")),
          "nul", json.dumps(ev.get("nul_transversal"))[:500])
    if not keep_raw:
        for p in RAW.glob("*.edf"):
            p.unlink()
        try:
            RAW.rmdir()
        except OSError:
            pass
        print("EDF bruts supprimes apres extraction (hashes conserves)")

if __name__ == "__main__":
    main()
