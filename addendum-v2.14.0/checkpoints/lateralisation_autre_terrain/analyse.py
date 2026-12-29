#!/usr/bin/env python3
"""Latéralisation AUTRE TERRAIN — protocole gelé PROTOCOLE_GELE.md
(SHA-256 6685cda9f2840c29da0736c82e03afc05e94059a9a0a2d9742638df0bed9c5cd),
gelé avant tout téléchargement du nouveau jeu et tout résultat.
Branche préférée BNCI2014-001 (BCI Competition IV 2a, CC BY-ND 4.0,
Tangermann et al. 2012, DOI 10.3389/fnins.2012.00055), 9 sujets neufs
A01-A09 sessions T+E, fenêtre [début essai+2,5 s, +5,5 s) = indice+0,5..3,5.
Repli déclaré si inaccessible sans compte : EEGMMIDB S053-S072.
Échelle z EEGMMIDB S001-S012 existante (AUC invariante à z monotone).
Primaire D_band_ratio=C4-C3 direction + physiologique jamais apprise,
baseline log_rms moyenne C3/C4, porte gain AUC réservée > 0,03,
évaluation gardée monolithe 2.13.0 groupe sujet. Bruts supprimés
après extraction sauf --keep-raw. --branche bnci|repli force une
branche (défaut auto : bnci, repli seulement si critère gelé rempli).
"""
import csv, hashlib, json, math, pathlib, statistics, subprocess, sys, urllib.request, urllib.error
import numpy as np
from scipy.io import loadmat

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MONO = ROOT / "monolith/TLog_Universel_Propre.py"
MONO_SHA = "5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56"
PROTOCOLE_SHA = "6685cda9f2840c29da0736c82e03afc05e94059a9a0a2d9742638df0bed9c5cd"
CAL_CSV = HERE.parent / "transversal_structure" / "fenetres.csv"
CAL_CSV_SHA = "d0abb51cc33a6177906d0e34c9a306eeaec743d7367b169fc18d86843b60f544"
RAW = HERE / "data_raw"
BASES = ["spectral_entropy", "band_ratio", "hjorth_mobility", "zero_cross_rate"]
TRAITS = [f"{b}_{ch}" for b in BASES for ch in ("C3", "C4")]
TRAITS = ["spectral_entropy_C3", "spectral_entropy_C4", "band_ratio_C3", "band_ratio_C4",
          "hjorth_mobility_C3", "hjorth_mobility_C4", "zero_cross_rate_C3", "zero_cross_rate_C4"]
CONTRASTES = [f"D_{b}" for b in BASES]
DIRS_SECONDAIRE = {"D_band_ratio": 1, "D_spectral_entropy": -1,
                   "D_hjorth_mobility": -1, "D_zero_cross_rate": -1}
CH_BNCI = ["Fz", "FC3", "FC1", "FCz", "FC2", "FC4", "C5", "C3", "C1", "Cz", "C2",
           "C4", "C6", "CP3", "CP1", "CPz", "CP2", "CP4", "P1", "Pz", "P2", "POz",
           "EOG1", "EOG2", "EOG3"]

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()

def traits_window(x, fs):
    """Formules gelées du test précédent, généralisées à fs."""
    n = len(x); t = np.arange(n)
    xd = x - np.polyval(np.polyfit(t, x, 1), t)
    spec_full = np.fft.rfft(xd); freqs = np.fft.rfftfreq(n, 1.0 / fs)
    band = (freqs >= 4) & (freqs <= 40)
    bp = np.fft.irfft(np.where(band, spec_full, 0), n)
    power = np.abs(np.fft.rfft(xd * np.hanning(n))) ** 2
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

def download_documented(name, urls, tentatives):
    """3 tentatives par URL déclarée, toutes consignées. Retourne path ou None."""
    path = RAW / name
    if path.exists() and path.stat().st_size > 0:
        tentatives.append(dict(fichier=name, url="local_existant", tentative=0,
                               statut="present", octets=path.stat().st_size))
        return path
    for url in urls:
        for k in range(1, 4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "tlog-lateralisation-autre-terrain/1.0"})
                with urllib.request.urlopen(req, timeout=180) as r:
                    data = r.read(); status = getattr(r, "status", 200)
                if len(data) < 10000:
                    tentatives.append(dict(fichier=name, url=url, tentative=k,
                                           statut=f"trop_petit_{len(data)}", octets=len(data)))
                    continue
                path.write_bytes(data)
                tentatives.append(dict(fichier=name, url=url, tentative=k,
                                       statut=f"http_{status}", octets=len(data)))
                return path
            except Exception as e:
                tentatives.append(dict(fichier=name, url=url, tentative=k,
                                       statut=f"erreur:{type(e).__name__}:{e}", octets=0))
    return None

def as_list(v):
    if v is None: return []
    a = np.asarray(v, dtype=object).ravel()
    return list(a)

def extract_bnci(tentatives, downloads, exclusions, compteurs):
    """Retourne rows réservées ou lève RuntimeError(motif) si critère gelé."""
    rows = []
    for subj in range(1, 10):
        for sess in ("T", "E"):
            name = f"A{subj:02d}{sess}.mat"
            urls = [f"http://bnci-horizon-2020.eu/database/data-sets/001-2014/{name}",
                    f"https://bnci-horizon-2020.eu/database/data-sets/001-2014/{name}"]
            path = download_documented(name, urls, tentatives)
            if path is None:
                raise RuntimeError(f"fichier inaccessible sans compte apres tentatives documentees: {name}")
            b = path.read_bytes()
            downloads.append(dict(fichier=name, url=urls[0], octets=len(b), sha256=sha256_bytes(b)))
            try:
                mat = loadmat(path, struct_as_record=False, squeeze_me=True)
                runs = mat["data"]
                runs = list(np.asarray(runs, dtype=object).ravel()) if isinstance(runs, np.ndarray) else [runs]
            except Exception as e:
                raise RuntimeError(f"fichier illisible {name}: {type(e).__name__}: {e}")
            n_lr_file = 0
            for ri, run in enumerate(runs):
                trial = np.asarray(getattr(run, "trial", []), dtype=float).ravel()
                if trial.size == 0:
                    compteurs["runs_sans_essai"] += 1
                    continue
                y = np.asarray(getattr(run, "y", []), dtype=float).ravel()
                X = np.asarray(run.X, dtype=float)
                fs = float(np.asarray(run.fs).ravel()[0])
                classes = [str(c) for c in as_list(getattr(run, "classes", []))]
                chans = [str(c).strip() for c in as_list(getattr(run, "channels", []))]
                if chans and "C3" in chans and "C4" in chans:
                    i_c3, i_c4 = chans.index("C3"), chans.index("C4")
                    compteurs["canaux_depuis_fichier"] += 1
                    if chans[:len(CH_BNCI)] != CH_BNCI[:len(chans)]:
                        compteurs["ordre_canaux_ecart_declare"] += 1
                elif X.shape[1] >= 22:
                    i_c3, i_c4 = CH_BNCI.index("C3"), CH_BNCI.index("C4")
                    compteurs["canaux_ordre_declare_moabb"] += 1
                else:
                    raise RuntimeError(f"canaux C3/C4 non identifiables: {name} run {ri}")
                # mapping classes: nom si présent, sinon codes 1/2 déclarés
                code_left, code_right = 1.0, 2.0
                for ci, cname in enumerate(classes):
                    if "left" in cname.lower(): code_left = float(ci + 1)
                    if "right" in cname.lower(): code_right = float(ci + 1)
                artifacts = np.asarray(getattr(run, "artifacts", []), dtype=float).ravel()
                for ti, onset_samp in enumerate(trial):
                    if ti >= len(y) or not np.isfinite(y[ti]):
                        exclusions.append(dict(sujet=f"A{subj:02d}", session=sess, run=ri,
                                               raison="label_absent_ou_nan", essai=ti))
                        continue
                    if y[ti] not in (code_left, code_right):
                        compteurs["essais_classes_pieds_langue_exclus"] += 1
                        continue
                    label = 1 if y[ti] == code_right else 0
                    i0 = int(round(onset_samp - 1 + 2.5 * fs)); i1 = i0 + int(round(3.0 * fs))
                    if i0 < 0 or i1 > X.shape[0]:
                        exclusions.append(dict(sujet=f"A{subj:02d}", session=sess, run=ri,
                                               raison="fenetre_hors_signal", essai=ti))
                        continue
                    vals, lrs = {}, []
                    for ch, idx in (("C3", i_c3), ("C4", i_c4)):
                        ent, br, mob, zc, lr = traits_window(X[i0:i1, idx], fs)
                        vals[f"spectral_entropy_{ch}"] = ent; vals[f"band_ratio_{ch}"] = br
                        vals[f"hjorth_mobility_{ch}"] = mob; vals[f"zero_cross_rate_{ch}"] = zc
                        lrs.append(lr)
                    if not all(math.isfinite(v) for v in vals.values()):
                        exclusions.append(dict(sujet=f"A{subj:02d}", session=sess, run=ri,
                                               raison="trait_non_fini", essai=ti))
                        continue
                    if ti < len(artifacts) and np.isfinite(artifacts[ti]) and artifacts[ti] != 0:
                        compteurs["essais_gardes_flag_artefact"] += 1
                    # groupe 101-109: ids disjoints de la calibration 1-12 (correction encodage, PROVENANCE)
                    rows.append(dict(bloc=1, groupe=100+subj, sujet=f"A{subj:02d}", session=sess,
                                     run=ri, onset_s=float((onset_samp - 1) / fs), duree_s=6.0,
                                     label=label, log_rms=float(np.mean(lrs)), **vals))
                    n_lr_file += 1
            print("extrait", name, "essais gauche/droite", n_lr_file, flush=True)
            if n_lr_file == 0:
                raise RuntimeError(f"aucun essai main gauche/droite exploitable: {name}")
    return rows

# --- repli EEGMMIDB (parseur repris du test précédent) ---
def parse_edf(path):
    raw = path.read_bytes()
    def field(off, n): return raw[off:off+n].decode("ascii", "replace").strip()
    header_bytes = int(field(184, 8)); nrec = int(field(236, 8))
    dur = float(field(244, 8)); ns = int(field(252, 4)); off = 256
    def block(width):
        nonlocal off
        vals = [raw[off+i*width:off+(i+1)*width].decode("ascii", "replace").strip() for i in range(ns)]
        off += width * ns; return vals
    labels = block(16); block(80); block(8)
    pmin = [float(x) for x in block(8)]; pmax = [float(x) for x in block(8)]
    dmin = [float(x) for x in block(8)]; dmax = [float(x) for x in block(8)]
    block(80); nr = [int(x) for x in block(8)]; block(32)
    assert off == header_bytes
    data = np.frombuffer(raw, dtype="<i2", offset=header_bytes)
    rec_len = sum(nr); signals, annotations = {}, []
    starts = np.cumsum([0] + nr)
    for i, lab in enumerate(labels):
        sig = np.concatenate([data[r*rec_len+starts[i]:r*rec_len+starts[i+1]] for r in range(nrec)])
        if lab == "EDF Annotations":
            for tal in sig.tobytes().split(b"\x00"):
                if not tal.strip(): continue
                parts = tal.split(b"\x14"); head = parts[0].decode("ascii", "replace")
                if "\x15" in head:
                    onset, duration = head.split("\x15", 1)
                    duration = float(duration) if duration else None
                else:
                    onset, duration = head, None
                try: onset = float(onset)
                except ValueError: continue
                for txt in parts[1:]:
                    t = txt.decode("ascii", "replace").strip()
                    if t: annotations.append((onset, duration, t))
        else:
            scale = (pmax[i]-pmin[i]) / (dmax[i]-dmin[i])
            signals[lab.rstrip(".").strip()] = ((sig.astype(float)-dmin[i])*scale+pmin[i], nr[i]/dur)
    return signals, annotations

def extract_repli(tentatives, downloads, exclusions, compteurs):
    rows = []
    for subj in range(53, 73):
        for run in (4, 8, 12):
            name = f"S{subj:03d}R{run:02d}.edf"
            url = f"https://physionet.org/files/eegmmidb/1.0.0/S{subj:03d}/{name}"
            path = download_documented(name, [url], tentatives)
            if path is None:
                raise RuntimeError(f"repli inaccessible: {name}")
            b = path.read_bytes()
            downloads.append(dict(fichier=name, url=url, octets=len(b), sha256=sha256_bytes(b)))
            signals, anns = parse_edf(path)
            for onset, duration, txt in anns:
                if txt not in ("T1", "T2"): continue
                if duration is None or duration < 3.5:
                    exclusions.append(dict(sujet=f"S{subj:03d}", session="", run=run,
                                           raison="duree_<3.5s", essai=onset)); continue
                i0 = int(round((onset + 0.5) * 160)); i1 = i0 + 480
                vals, lrs, ok = {}, [], True
                for ch in ("C3", "C4"):
                    sig, fs = signals[ch]
                    if fs != 160 or i1 > len(sig): ok = False; break
                    ent, br, mob, zc, lr = traits_window(sig[i0:i1], 160)
                    vals[f"spectral_entropy_{ch}"] = ent; vals[f"band_ratio_{ch}"] = br
                    vals[f"hjorth_mobility_{ch}"] = mob; vals[f"zero_cross_rate_{ch}"] = zc
                    lrs.append(lr)
                if not ok or not all(math.isfinite(v) for v in vals.values()):
                    exclusions.append(dict(sujet=f"S{subj:03d}", session="", run=run,
                                           raison="fenetre_invalide", essai=onset)); continue
                rows.append(dict(bloc=1, groupe=subj, sujet=f"S{subj:03d}", session="",
                                 run=run, onset_s=onset, duree_s=duration,
                                 label=1 if txt == "T2" else 0,
                                 log_rms=float(np.mean(lrs)), **vals))
            print("extrait", name, flush=True)
    return rows

def main():
    keep_raw = "--keep-raw" in sys.argv
    branche_forcee = None
    if "--branche" in sys.argv:
        branche_forcee = sys.argv[sys.argv.index("--branche") + 1]
    assert sha256_bytes(MONO.read_bytes()) == MONO_SHA, "monolithe modifie avant lot"
    assert sha256_bytes((HERE / "PROTOCOLE_GELE.md").read_bytes()) == PROTOCOLE_SHA, "protocole modifie"
    assert sha256_bytes(CAL_CSV.read_bytes()) == CAL_CSV_SHA, "hash calibration inattendu"
    # calibration EEGMMIDB S001-S012 bloc 0 : échelle z + bloc 0 évaluation
    cal = []
    with open(CAL_CSV, newline="") as f:
        for r in csv.DictReader(f):
            if int(r["bloc"]) != 0: continue
            cal.append(dict(bloc=0, groupe=int(r["groupe"]), sujet=r["sujet"], session="",
                            run=int(r["run"]), onset_s=float(r["onset_s"]),
                            duree_s=float(r["duree_s"]), label=int(r["label"]),
                            log_rms=float(r["log_rms"]), **{t: float(r[t]) for t in TRAITS}))
    assert len(cal) == 540
    for r in cal:
        for bname in BASES: r[f"D_{bname}"] = r[f"{bname}_C4"] - r[f"{bname}_C3"]
    mus = {c: float(np.mean([r[c] for r in cal])) for c in CONTRASTES}
    sds = {c: float(np.std([r[c] for r in cal])) for c in CONTRASTES}  # ddof=0
    # vérification contre les valeurs gelées du test précédent
    assert abs(mus["D_band_ratio"] - (-0.009917712723473146)) < 1e-12
    assert abs(sds["D_band_ratio"] - 0.08045267515155659) < 1e-12
    RAW.mkdir(exist_ok=True)
    tentatives, downloads, exclusions = [], [], []
    compteurs = dict(runs_sans_essai=0, essais_classes_pieds_langue_exclus=0,
                     essais_gardes_flag_artefact=0, canaux_depuis_fichier=0,
                     canaux_ordre_declare_moabb=0, ordre_canaux_ecart_declare=0)
    branche, motif_repli = "bnci2014_001", None
    if branche_forcee == "repli":
        branche, motif_repli = "repli_eegmmidb_s053_s072", "branche forcee par --branche repli (hors protocole auto)"
        res = extract_repli(tentatives, downloads, exclusions, compteurs)
    else:
        try:
            res = extract_bnci(tentatives, downloads, exclusions, compteurs)
        except RuntimeError as e:
            if branche_forcee == "bnci":
                raise
            branche, motif_repli = "repli_eegmmidb_s053_s072", str(e)
            print("REPLI DECLARE:", motif_repli, flush=True)
            downloads, exclusions = [], []
            compteurs = {k: 0 for k in compteurs}
            res = extract_repli(tentatives, downloads, exclusions, compteurs)
    rows = cal + res
    for r in rows:
        for bname in BASES: r[f"D_{bname}"] = r[f"{bname}_C4"] - r[f"{bname}_C3"]
        r["score_primaire"] = float((r["D_band_ratio"] - mus["D_band_ratio"]) / sds["D_band_ratio"])
        r["score_secondaire"] = float(np.mean(
            [DIRS_SECONDAIRE[c] * (r[c] - mus[c]) / sds[c] for c in CONTRASTES]))
    def aucs(sub):
        lab = [r["label"] for r in sub]
        return dict(primaire=auc([r["score_primaire"] for r in sub], lab),
                    secondaire=auc([r["score_secondaire"] for r in sub], lab),
                    baseline=auc([r["log_rms"] for r in sub], lab))
    auc_cal, auc_res = aucs(cal), aucs(res)
    gain_p = auc_res["primaire"] - auc_res["baseline"]
    gain_s = auc_res["secondaire"] - auc_res["baseline"]
    porte = bool(gain_p > 0.03)
    sujets_res = sorted({r["sujet"] for r in res})
    par_sujet = []
    for s in sujets_res:
        rr = [r for r in res if r["sujet"] == s]; a = aucs(rr); lab = [r["label"] for r in rr]
        par_sujet.append(dict(sujet=s, n=len(rr), n_droit=sum(lab), n_gauche=len(lab)-sum(lab),
                              auc_primaire=a["primaire"], auc_secondaire=a["secondaire"],
                              auc_baseline=a["baseline"], gain_primaire=a["primaire"]-a["baseline"]))
    cols = (["bloc", "groupe", "sujet", "session", "run", "onset_s", "duree_s", "label",
             "score_primaire", "score_secondaire", "log_rms"] + TRAITS + CONTRASTES)
    with open(HERE / "fenetres.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for r in rows: w.writerow({c: r[c] for c in cols})
    with open(HERE / "evaluation.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["score_primaire", "log_rms", "label", "groupe", "bloc"])
        for r in rows: w.writerow([r["score_primaire"], r["log_rms"], r["label"], r["groupe"], r["bloc"]])
    with open(HERE / "evaluation_par_sujet.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sujet", "n", "n_droit", "n_gauche", "auc_primaire",
                                          "auc_secondaire", "auc_baseline", "gain_primaire"])
        w.writeheader(); w.writerows(par_sujet)
    with open(HERE / "telechargements.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["fichier", "url", "octets", "sha256"])
        w.writeheader(); w.writerows(downloads)
    with open(HERE / "tentatives_acces.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["fichier", "url", "tentative", "statut", "octets"])
        w.writeheader(); w.writerows(tentatives)
    source = ("BNCI2014-001 BCI Competition IV 2a, CC BY-ND 4.0, Tangermann et al. 2012 "
              "DOI 10.3389/fnins.2012.00055" if branche == "bnci2014_001" else
              "EEGMMIDB v1.0.0 PhysioNet DOI 10.13026/C28G6P ODC-By 1.0 (repli, meme jeu nouvelle cohorte)")
    dico = [("bloc", "0 calibration EEGMMIDB S001-S012 deja vus (echelle z, directions secondaire, bloc 0 evaluation), 1 reserves neufs autre terrain"),
            ("groupe", "identifiant sujet disjoint: calibration EEGMMIDB 1-12, reserves BNCI 101-109 (A01-A09), repli 53-72 (groupe declare evaluation gardee)"),
            ("sujet", "identifiant sujet source (A01-A09 BNCI ou S053-S072 repli; S001-S012 calibration)"),
            ("session", "session source T/E (BNCI), vide sinon"),
            ("run", "run source dans la session/fichier"),
            ("onset_s", "debut d'essai annote, secondes dans le run (BNCI: champ trial; fenetre = onset+2,5 a +5,5)"),
            ("duree_s", "duree d'essai declaree/annotee, secondes"),
            ("label", "1 = imagerie main/poing droit, 0 = gauche"),
            ("score_primaire", "z echelle EEGMMIDB S001-S012 de D_band_ratio, direction + physiologique gelee; AUC invariante a z monotone"),
            ("score_secondaire", "moyenne z des 4 contrastes, directions du test precedent (descriptif)"),
            ("log_rms", "baseline amplitude declaree: moyenne log RMS passe-bande 4-40 Hz C3/C4")]
    for ch in ("C3", "C4"):
        dico += [(f"spectral_entropy_{ch}", f"entropie spectrale normalisee 4-40 Hz, canal {ch}"),
                 (f"band_ratio_{ch}", f"puissance mu 8-13 Hz / 4-40 Hz, canal {ch}"),
                 (f"hjorth_mobility_{ch}", f"mobilite de Hjorth passe-bande 4-40 Hz, canal {ch} (depend de fs)"),
                 (f"zero_cross_rate_{ch}", f"taux de passages par zero passe-bande, canal {ch} (depend de fs)")]
    for bname in BASES:
        dico.append((f"D_{bname}", f"contraste lateral declare {bname}_C4 - {bname}_C3"))
    with open(HERE / "dictionnaire_colonnes.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["colonne", "definition", "nature", "source"])
        for c, d in dico:
            w.writerow([c, d, "annotation/identifiant source" if c in
                        ("bloc", "groupe", "sujet", "session", "run", "label")
                        else "mesure instrumentale derivee (formule gelee)",
                        source if c not in ("bloc",) else
                        "bloc 0: EEGMMIDB ODC-By 1.0; bloc 1: " + source])
    # évaluation gardée monolithe 2.13.0, groupe sujet
    out = HERE / "evaluation_gardee.json"
    p = subprocess.run([sys.executable, str(MONO), "--evaluation-gardee",
                        "--enable-evaluation-gardee", "--input", str(HERE / "evaluation.csv"),
                        "--score", "score_primaire", "--baseline", "log_rms", "--label", "label",
                        "--groupe", "groupe", "--bloc", "bloc", "--gain-min", "0.03",
                        "--n-null", "199", "--seed", "20261229", "--output", str(out)],
                       capture_output=True, text=True)
    pathlib.Path(str(out) + ".stdout").write_text(p.stdout)
    pathlib.Path(str(out) + ".stderr").write_text(p.stderr)
    ev = json.loads(out.read_text()) if out.exists() else {}
    mono_apres = sha256_bytes(MONO.read_bytes())
    assert mono_apres == MONO_SHA, "monolithe modifie pendant le lot"
    result = dict(
        protocole_sha256=PROTOCOLE_SHA, branche=branche, motif_repli=motif_repli,
        autre_jeu=bool(branche == "bnci2014_001"),
        calibration="EEGMMIDB S001-S012 bloc 0 transversal_structure/fenetres.csv (echelle z + directions secondaire + bloc 0)",
        calibration_sha256=CAL_CSV_SHA, n_cal=len(cal), n_res=len(res),
        n_cal_droit=int(sum(r["label"] for r in cal)), n_res_droit=int(sum(r["label"] for r in res)),
        sujets_reserves=sujets_res, exclusions=exclusions, n_exclusions=len(exclusions),
        compteurs=compteurs,
        echelle_z_moyennes=mus, echelle_z_ecarts_types=sds,
        note_z="AUC invariante a la transformation z monotone croissante (sd>0)",
        directions_secondaire=DIRS_SECONDAIRE,
        direction_primaire="+ physiologique gelee (jamais apprise)",
        auc_calibration=auc_cal, auc_reserve=auc_res,
        gain_primaire_reserve=gain_p, gain_secondaire_reserve=gain_s,
        auc_primaire_moins_0_5=auc_res["primaire"] - 0.5,
        porte_gain_superieur_0_03=porte,
        medianes_par_sujet_reserve=dict(
            primaire=statistics.median([q["auc_primaire"] for q in par_sujet]),
            secondaire=statistics.median([q["auc_secondaire"] for q in par_sujet]),
            baseline=statistics.median([q["auc_baseline"] for q in par_sujet])),
        n_sujets_primaire_superieur_baseline=int(sum(1 for q in par_sujet if q["auc_primaire"] > q["auc_baseline"])),
        n_sujets_primaire_auc_au_moins_0_60=int(sum(1 for q in par_sujet if q["auc_primaire"] >= 0.60)),
        n_sujets_primaire_auc_sous_0_50=int(sum(1 for q in par_sujet if q["auc_primaire"] < 0.50)),
        evaluation_rc=p.returncode, evaluation=ev, par_sujet_reserve=par_sujet,
        telechargements_n=len(downloads),
        telechargements_octets_total=int(sum(d["octets"] for d in downloads)),
        monolithe_sha256_avant=MONO_SHA, monolithe_sha256_apres=mono_apres)
    (HERE / "resultats.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print(json.dumps({k: result[k] for k in
                      ("branche", "motif_repli", "n_cal", "n_res", "n_exclusions", "compteurs",
                       "auc_calibration", "auc_reserve", "gain_primaire_reserve",
                       "gain_secondaire_reserve", "porte_gain_superieur_0_03")},
                     indent=1, ensure_ascii=False))
    print("evaluation monolithe rc", p.returncode, "statut", ev.get("statut"),
          "directions", json.dumps(ev.get("directions_apprises_calibration")),
          "hors_echantillon", json.dumps(ev.get("hors_echantillon")),
          "nul", json.dumps(ev.get("nul_transversal"))[:600])
    if not keep_raw:
        for q in RAW.glob("*"):
            if q.is_file(): q.unlink()
        try: RAW.rmdir()
        except OSError: pass
        print("bruts supprimes apres extraction (hashes conserves)")

if __name__ == "__main__":
    main()
