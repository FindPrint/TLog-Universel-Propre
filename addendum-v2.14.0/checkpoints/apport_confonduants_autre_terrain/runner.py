#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runner apport confondants, autre terrain neuf.

Protocole gelé PROTOCOLE_GELE.md avant téléchargement. Terrain
principal : multi-capteurs Rivas-Caicedo et al. 2025 (Zenodo v2,
CC BY 4.0), marche contre vélo stationnaire, confondants
âge/sexe/taille/poids. Repli déclaré au protocole si blocage
structurel : MotionSense (MIT), escaliers haut/bas.
Retélécharge, dérive les fenêtres, lance la route monolithe 2.14.0,
gardes, bootstrap par groupe, hétérogénéité par groupe.
Brut non conservé dans le checkpoint (cache hors checkpoint,
supprimé après dérivation sauf --keep-raw). Privé, rien publié.
"""
import argparse
import csv
import ctypes
import hashlib
import io
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MONOLITHE = ROOT / "monolith" / "TLog_Universel_Propre.py"
CACHE = ROOT / "data" / "apport_autre_terrain_cache"
WIN = 128
CAP = 30
MIN_WIN = 10
FS = 50.0

PRIMAIRE = {
    "nom": "multi_capteurs_rivas_caicedo_2025",
    "url": ("https://zenodo.org/api/records/15830858/files/"
            "DatasetHAR.rar/content"),
    "url_participants": ("https://zenodo.org/api/records/15830858/"
                         "files/Participants_info.csv/content"),
    "note_telechargement": ("endpoint files-archive documenté "
                            "répond 403 ; fichiers directs du même "
                            "enregistrement Zenodo utilisés, même "
                            "DOI, mécanique seulement"),
    "doi_jeu": "10.5281/zenodo.15830858",
    "doi_article": "10.3390/data10080129",
    "licence": "CC BY 4.0",
    "baseline": "log10_rms_acc_chest",
    "traits": ["freq_dom_hz", "entropie_spectrale",
               "autocorr_max_10_50", "log10_ratio_gyro_acc_chest",
               "log10_ratio_membre_tronc",
               "pas_angulaire_quat_chest"],
    "confondants": ["age_years", "sex_male", "height_m",
                    "weight_kg"],
    "hash_prefixe": "20261229-multisensor-har",
}
REPLI = {
    "nom": "motionsense_repli_declare",
    "url": ("https://github.com/mmalekzadeh/motion-sense/archive/"
            "261cb0d60611a049ab38127738e42cc510ed50f4.zip"),
    "doi_jeu": None,
    "doi_article": "10.1145/3302505.3310068",
    "licence": "MIT (dépôt)",
    "baseline": "log10_rms_useracc",
    "traits": ["freq_dom_hz", "entropie_spectrale",
               "autocorr_max_10_50", "log10_ratio_gyro_acc",
               "dispersion_gravite", "std_attitude_roll"],
    "confondants": ["age_years", "sex_male", "height_m",
                    "weight_kg"],
    "hash_prefixe": "20261229-motionsense",
}


class BlocageStructurel(Exception):
    pass


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def sha_text(t):
    return hashlib.sha256(t.encode()).hexdigest()


def auc(y, s):
    y = np.asarray(y, float)
    s = np.asarray(s, float)
    pos, neg = s[y == 1], s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    ordre = np.argsort(np.concatenate([pos, neg]), kind="mergesort")
    vals = np.concatenate([pos, neg])[ordre]
    rangs = np.empty(len(vals), float)
    i = 0
    while i < len(vals):
        j = i
        while j + 1 < len(vals) and vals[j + 1] == vals[i]:
            j += 1
        rangs[ordre[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((rangs[:len(pos)].sum()
                  - len(pos) * (len(pos) + 1) / 2)
                 / (len(pos) * len(neg)))


def telecharger(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    tmp = dest.with_suffix(dest.suffix + ".part")
    # curl respecte le proxy de la machine ; urllib y reçoit 403
    # de Zenodo (constaté avant résultats, mécanique seulement).
    if shutil.which("curl"):
        proc = subprocess.run(
            ["curl", "-fSL", "--retry", "3", "-o", str(tmp), url],
            capture_output=True, text=True)
        if proc.returncode != 0:
            raise BlocageStructurel(
                f"téléchargement curl échoué {url}: "
                f"{proc.stderr.strip()[-300:]}")
    else:
        req = urllib.request.Request(
            url, headers={"User-Agent": "tlog-prive-runner/1.0"})
        try:
            with urllib.request.urlopen(req) as r, \
                    open(tmp, "wb") as f:
                shutil.copyfileobj(r, f, length=1 << 20)
        except Exception as e:
            raise BlocageStructurel(
                f"téléchargement échoué {url}: {e}")
    tmp.replace(dest)
    return dest


# --- Extraction d'archives via libarchive (zip, rar, ...) ---
def extraire_libarchive(archive, dest):
    lib = ctypes.CDLL("libarchive.so.13")
    lib.archive_read_new.restype = ctypes.c_void_p
    lib.archive_entry_pathname.restype = ctypes.c_char_p
    lib.archive_entry_size.restype = ctypes.c_longlong
    lib.archive_entry_filetype.restype = ctypes.c_int
    a = lib.archive_read_new()
    lib.archive_read_support_format_all(ctypes.c_void_p(a))
    lib.archive_read_support_filter_all(ctypes.c_void_p(a))
    rc = lib.archive_read_open_filename(
        ctypes.c_void_p(a), str(archive).encode(), 10240)
    if rc != 0:
        lib.archive_read_free(ctypes.c_void_p(a))
        raise BlocageStructurel(
            f"libarchive: ouverture impossible {archive.name}")
    dest.mkdir(parents=True, exist_ok=True)
    entrees = []
    entry = ctypes.c_void_p()
    while True:
        rc = lib.archive_read_next_header(
            ctypes.c_void_p(a), ctypes.byref(entry))
        if rc == 1:  # EOF
            break
        if rc < 0:
            lib.archive_read_free(ctypes.c_void_p(a))
            raise BlocageStructurel(
                f"libarchive: en-tête illisible rc={rc}")
        nom = lib.archive_entry_pathname(entry).decode(
            "utf-8", "replace")
        taille = int(lib.archive_entry_size(entry))
        ftype = lib.archive_entry_filetype(entry)
        # Chemin sûr, sans traversée.
        parts = [p for p in pathlib.PurePosixPath(nom).parts
                 if p not in ("", ".", "..", "/")]
        if not parts or ftype != 0o100000:  # régulier seulement
            if taille > 0:
                lib.archive_read_data_skip(ctypes.c_void_p(a))
            continue
        cible = dest.joinpath(*parts)
        cible.parent.mkdir(parents=True, exist_ok=True)
        buf = ctypes.create_string_buffer(1 << 20)
        with open(cible, "wb") as f:
            reste = taille
            while reste > 0:
                n = lib.archive_read_data(
                    ctypes.c_void_p(a), buf,
                    min(len(buf), reste))
                if n <= 0:
                    break
                f.write(buf.raw[:n])
                reste -= n
        entrees.append(cible)
    lib.archive_read_free(ctypes.c_void_p(a))
    return entrees


def extraire_recursif(archive, dest, profondeur=0):
    if profondeur > 3:
        raise BlocageStructurel("archives imbriquées trop profondes")
    fichiers = extraire_libarchive(archive, dest)
    tous = list(fichiers)
    for f in fichiers:
        if f.suffix.lower() in (".rar", ".zip", ".7z", ".tar",
                                ".gz", ".tgz"):
            sous = dest / (f.stem + "_extrait")
            tous += extraire_recursif(f, sous, profondeur + 1)
    return tous


# --- Traits de fenêtre ---
def traits_spectre(mag):
    x = mag - mag.mean()
    spec = np.abs(np.fft.rfft(x)) ** 2
    freqs = np.fft.rfftfreq(len(x), d=1.0 / FS)
    bande = (freqs >= 0.3) & (freqs <= 5.0)
    p = spec[bande]
    f = freqs[bande]
    if p.sum() <= 0:
        return None
    freq_dom = float(f[int(np.argmax(p))])
    pn = p / p.sum()
    ent = float(-np.sum(pn[pn > 0] * np.log(pn[pn > 0]))
                / math.log(len(pn)))
    var = float(np.sum(x ** 2))
    if var <= 0:
        return None
    ac = [float(np.sum(x[:-lag] * x[lag:]) / var)
          for lag in range(10, 51)]
    return freq_dom, ent, max(ac)


def rms_mag(xyz):
    return float(np.sqrt(np.mean(np.sum(xyz ** 2, axis=1))))


def cap_indices(n, cap=CAP):
    if n <= cap:
        return list(range(n))
    return [int(math.floor((i + 0.5) * n / cap))
            for i in range(cap)]


def norm_cle(c):
    return re.sub(r"[^a-z0-9]", "", str(c).lower())


def parse_sexe(v):
    s = str(v).strip().lower()
    if s in ("1", "1.0", "m", "male", "man", "homme", "h"):
        return 1.0
    if s in ("0", "0.0", "f", "female", "woman", "femme"):
        return 0.0
    return 0.5


def lire_demographie(path):
    # Certains fichiers ont une ligne de titre avant l'en-tête :
    # chercher la ligne d'en-tête dans les 5 premières lignes
    # (mécanique de lecture, aucune valeur utilisée pour choisir).
    with open(path, encoding="utf-8", errors="replace") as fh:
        premieres = [next(fh, "") for _ in range(5)]
    skip = 0
    for i, ligne in enumerate(premieres):
        bas = ligne.lower()
        if "age" in bas and ("gender" in bas or "sex" in bas):
            skip = i
            break
    df = pd.read_csv(path, skiprows=skip)
    cols = {norm_cle(c): c for c in df.columns}

    def trouve(*noms):
        for n in noms:
            if n in cols:
                return cols[n]
        return None

    c_id = trouve("subjectid", "id", "code", "subject", "participantid")
    c_sexe = trouve("gender", "sex", "sexe")
    c_age = trouve("age", "ageyears")
    c_taille = trouve("height", "heightm", "heightcm", "taille")
    c_poids = trouve("weight", "weightkg", "poids")
    if not all([c_id, c_sexe, c_age, c_taille, c_poids]):
        raise BlocageStructurel(
            f"démographie incomplète: colonnes {list(df.columns)}")
    demo = {}
    for _, r in df.iterrows():
        try:
            sid = int(float(r[c_id]))
            age = float(r[c_age])
            taille = float(r[c_taille])
            poids = float(r[c_poids])
        except (ValueError, TypeError):
            continue
        if taille > 3:
            taille = taille / 100.0
        if not all(math.isfinite(v) for v in (age, taille, poids)):
            continue
        demo[sid] = {"age_years": age,
                     "sex_male": parse_sexe(r[c_sexe]),
                     "height_m": taille, "weight_kg": poids}
    if not demo:
        raise BlocageStructurel("démographie vide")
    return demo


# --- Terrain principal ---
def label_principal(v):
    s = re.sub(r"\s+", " ", str(v).strip().lower())
    if s in ("3", "3.0", "walking", "walk"):
        return 1
    if s in ("5", "5.0", "riding a bike", "ride a bike",
             "cycling", "biking", "bike"):
        return 0
    return None


def charger_principal(keep_raw):
    archive = telecharger(PRIMAIRE["url"],
                          CACHE / "DatasetHAR.rar")
    participants = telecharger(PRIMAIRE["url_participants"],
                               CACHE / "Participants_info.csv")
    info = {"archive_octets": archive.stat().st_size,
            "archive_sha256": sha_file(archive),
            "note_telechargement":
                PRIMAIRE["note_telechargement"],
            "participants_octets": participants.stat().st_size,
            "participants_sha256": sha_file(participants)}
    dest = CACHE / "primaire_extrait"
    if dest.exists():
        shutil.rmtree(dest)
    fichiers = extraire_recursif(archive, dest)
    # Démographie : fichier séparé du même enregistrement Zenodo,
    # copié dans l'arbre extrait pour un traitement uniforme.
    copie_demo = dest / "Participants_info.csv"
    if not copie_demo.exists():
        shutil.copyfile(participants, copie_demo)
        fichiers.append(copie_demo)
    csvs = [f for f in fichiers if f.suffix.lower() == ".csv"]
    demo_f = [f for f in csvs
              if "participants_info" in f.name.lower()]
    sujet_f = {}
    for f in csvs:
        m = re.search(r"subject\s*(\d+)", f.name, re.I)
        if m and "synchronized" in f.name.lower():
            sujet_f[int(m.group(1))] = f
    if not demo_f or not sujet_f:
        raise BlocageStructurel(
            f"structure inattendue: {len(csvs)} csv, "
            f"demo={len(demo_f)}, sujets={len(sujet_f)}")
    demo = lire_demographie(demo_f[0])
    info["fichiers_utilises"] = {
        str(demo_f[0].relative_to(dest)): sha_file(demo_f[0])}
    lignes, exclusions = [], {"fenetres_non_finies_ou_rms_nul": 0,
                              "etiquettes_hors_perimetre_lignes": 0}
    canaux_vus = None
    for sid in sorted(sujet_f):
        if sid not in demo:
            continue
        path = sujet_f[sid]
        info["fichiers_utilises"][str(path.relative_to(dest))] = \
            sha_file(path)
        with open(path, newline="", encoding="utf-8",
                  errors="replace") as fh:
            entete = next(csv.reader(fh))
        bas = {c.strip().lower(): c for c in entete}
        label_col = bas.get("label")
        if label_col is None:
            raise BlocageStructurel(f"label absent chez sujet {sid}")

        def canaux(motif):
            out = {}
            for nom_bas, nom in bas.items():
                m = re.match(motif, nom_bas)
                if m:
                    out[m.group(1)] = nom
            return out

        acc = canaux(r"^(?:a|acc|accel|acceleration)_([xyz])_"
                     r"(chest|left_hand|right_hand|left_knee|"
                     r"right_knee)$")
        # Regrouper par lieu.
        def par_lieu(motif):
            lieux = {}
            for nom_bas, nom in bas.items():
                m = re.match(motif, nom_bas)
                if m:
                    lieux.setdefault(m.group(2), {})[m.group(1)] = nom
            return {k: [v[a] for a in "xyz"]
                    for k, v in lieux.items()
                    if all(a in v for a in "xyz")}

        acc_lieux = par_lieu(
            r"^(?:a|acc|accel|acceleration)_([xyz])_"
            r"(chest|left_hand|right_hand|left_knee|right_knee)$")
        gyro_lieux = par_lieu(
            r"^(?:g|gyro|gyroscope)_([xyz])_"
            r"(chest|left_hand|right_hand|left_knee|right_knee)$")
        quat = {}
        for nom_bas, nom in bas.items():
            m = re.match(r"^q_([wxyz])_chest$", nom_bas)
            if m:
                quat[m.group(1)] = nom
        if ("chest" not in acc_lieux or "chest" not in gyro_lieux
                or len(quat) != 4
                or not [k for k in acc_lieux if k != "chest"]):
            raise BlocageStructurel(
                f"canaux requis absents sujet {sid}: "
                f"acc={sorted(acc_lieux)} gyro={sorted(gyro_lieux)} "
                f"quat={sorted(quat)} entete={entete}")
        if canaux_vus is None:
            canaux_vus = {"acc_lieux": sorted(acc_lieux),
                          "gyro_lieux": sorted(gyro_lieux),
                          "quat_chest": sorted(quat),
                          "entete": entete}
        cols = [label_col] + acc_lieux["chest"] \
            + gyro_lieux["chest"] \
            + [quat[a] for a in "wxyz"] \
            + [c for lieu, cs in sorted(acc_lieux.items())
               if lieu != "chest" for c in cs]
        df = pd.read_csv(path, usecols=cols)
        yv = np.array([label_principal(v) if v is not None else None
                       for v in df[label_col]], dtype=object)
        exclusions["etiquettes_hors_perimetre_lignes"] += int(
            sum(1 for v in yv if v is None))
        acc_chest = df[acc_lieux["chest"]].to_numpy(float)
        gyro_chest = df[gyro_lieux["chest"]].to_numpy(float)
        quat_chest = df[[quat[a] for a in "wxyz"]].to_numpy(float)
        membres = [df[cs].to_numpy(float)
                   for lieu, cs in sorted(acc_lieux.items())
                   if lieu != "chest"]
        # Segments contigus par classe, garde 128 + fenêtres 128.
        fenetres = {0: [], 1: []}
        i = 0
        n = len(df)
        while i < n:
            if yv[i] is None:
                i += 1
                continue
            j = i
            while j < n and yv[j] == yv[i]:
                j += 1
            debut, fin = i + WIN, j - WIN
            s = debut
            while s + WIN <= fin:
                fenetres[int(yv[i])].append(s)
                s += WIN
            i = j
        for classe in (0, 1):
            for s in [fenetres[classe][k]
                      for k in cap_indices(len(fenetres[classe]))]:
                sl = slice(s, s + WIN)
                a = acc_chest[sl]
                g = gyro_chest[sl]
                q = quat_chest[sl]
                mem = [m[sl] for m in membres]
                if not (np.isfinite(a).all()
                        and np.isfinite(g).all()
                        and np.isfinite(q).all()
                        and all(np.isfinite(m).all() for m in mem)):
                    exclusions["fenetres_non_finies_ou_rms_nul"] += 1
                    continue
                mag = np.sqrt(np.sum(a ** 2, axis=1))
                r_acc = rms_mag(a)
                r_gyro = rms_mag(g)
                r_mem = float(np.mean([rms_mag(m) for m in mem]))
                if r_acc <= 0 or r_gyro <= 0 or r_mem <= 0:
                    exclusions["fenetres_non_finies_ou_rms_nul"] += 1
                    continue
                spec = traits_spectre(mag)
                if spec is None:
                    exclusions["fenetres_non_finies_ou_rms_nul"] += 1
                    continue
                qn = q / np.maximum(
                    np.linalg.norm(q, axis=1, keepdims=True), 1e-12)
                dots = np.clip(np.abs(np.sum(
                    qn[:-1] * qn[1:], axis=1)), 0, 1)
                pas = float(np.mean(2 * np.arccos(dots)))
                lignes.append({
                    "groupe": sid, "y": classe,
                    "log10_rms_acc_chest": math.log10(r_acc),
                    "freq_dom_hz": spec[0],
                    "entropie_spectrale": spec[1],
                    "autocorr_max_10_50": spec[2],
                    "log10_ratio_gyro_acc_chest":
                        math.log10(r_gyro / r_acc),
                    "log10_ratio_membre_tronc":
                        math.log10(r_mem / r_acc),
                    "pas_angulaire_quat_chest": pas,
                    **demo[sid]})
    info["canaux"] = canaux_vus
    info["exclusions"] = exclusions
    if not keep_raw:
        shutil.rmtree(dest, ignore_errors=True)
        archive.unlink(missing_ok=True)
        participants.unlink(missing_ok=True)
    return lignes, info


# --- Repli MotionSense ---
def charger_repli(keep_raw):
    archive = telecharger(REPLI["url"], CACHE / "motionsense.zip")
    info = {"archive_octets": archive.stat().st_size,
            "archive_sha256": sha_file(archive)}
    dest = CACHE / "motionsense_extrait"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        z.extractall(dest)
    # Le dépôt contient des zip imbriqués par dossier de données.
    for zf in list(dest.rglob("*.zip")):
        try:
            with zipfile.ZipFile(zf) as z:
                z.extractall(zf.parent / (zf.stem + "_extrait"))
        except zipfile.BadZipFile:
            pass
    fichiers = list(dest.rglob("*"))
    demo = None
    for f in fichiers:
        if f.name == "data_subjects_info.csv":
            demo = lire_demographie(f)
            info["fichiers_utilises"] = {
                str(f.relative_to(dest)): sha_file(f)}
            break
    if demo is None:
        # Table README documentée : | code | weight | height | age | gender |
        readme = [f for f in fichiers if f.name == "README.md"]
        if not readme:
            raise BlocageStructurel("repli: démographie absente")
        texte = readme[0].read_text(encoding="utf-8",
                                    errors="replace")
        demo = {}
        for m in re.finditer(
                r"^\|\s*(\d+)\s*\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|"
                r"\s*([\d.]+)\s*\|\s*([01])\s*\|", texte, re.M):
            sid, poids, taille, age, sexe = m.groups()
            demo[int(sid)] = {
                "age_years": float(age), "sex_male": float(sexe),
                "height_m": float(taille) / 100.0,
                "weight_kg": float(poids)}
        info["fichiers_utilises"] = {
            str(readme[0].relative_to(dest)): sha_file(readme[0])}
        if len(demo) < 20:
            raise BlocageStructurel("repli: table README illisible")
    lignes = []
    exclusions = {"fenetres_non_finies_ou_rms_nul": 0,
                  "fichiers_absents": 0}
    essais = {1: ("ups", [3, 4, 12]), 0: ("dws", [1, 2, 11])}
    for sid in sorted(demo):
        par_classe = {0: [], 1: []}
        for classe, (act, trials) in essais.items():
            for trial in trials:
                cand = [f for f in fichiers
                        if f.name == f"sub_{sid}.csv"
                        and f.parent.name == f"{act}_{trial}"]
                if not cand:
                    exclusions["fichiers_absents"] += 1
                    continue
                path = cand[0]
                info["fichiers_utilises"][
                    str(path.relative_to(dest))] = sha_file(path)
                df = pd.read_csv(path)
                besoin = ["userAcceleration.x", "userAcceleration.y",
                          "userAcceleration.z", "rotationRate.x",
                          "rotationRate.y", "rotationRate.z",
                          "gravity.x", "gravity.y", "gravity.z",
                          "attitude.roll"]
                if not all(c in df.columns for c in besoin):
                    raise BlocageStructurel(
                        f"repli: colonnes absentes {path}")
                starts = list(range(0, len(df) - WIN + 1, WIN))
                for s in starts[1:-1]:
                    par_classe[classe].append((df, s))
        for classe in (0, 1):
            for k in cap_indices(len(par_classe[classe])):
                df, s = par_classe[classe][k]
                w = df.iloc[s:s + WIN]
                a = w[["userAcceleration.x", "userAcceleration.y",
                       "userAcceleration.z"]].to_numpy(float)
                g = w[["rotationRate.x", "rotationRate.y",
                       "rotationRate.z"]].to_numpy(float)
                grav = w[["gravity.x", "gravity.y",
                          "gravity.z"]].to_numpy(float)
                roll = w["attitude.roll"].to_numpy(float)
                if not (np.isfinite(a).all() and np.isfinite(g).all()
                        and np.isfinite(grav).all()
                        and np.isfinite(roll).all()):
                    exclusions["fenetres_non_finies_ou_rms_nul"] += 1
                    continue
                mag = np.sqrt(np.sum(a ** 2, axis=1))
                r_acc, r_gyro = rms_mag(a), rms_mag(g)
                if r_acc <= 0 or r_gyro <= 0:
                    exclusions["fenetres_non_finies_ou_rms_nul"] += 1
                    continue
                spec = traits_spectre(mag)
                if spec is None:
                    exclusions["fenetres_non_finies_ou_rms_nul"] += 1
                    continue
                rms_axes = np.sqrt(np.mean(grav ** 2, axis=0))
                lignes.append({
                    "groupe": sid, "y": classe,
                    "log10_rms_useracc": math.log10(r_acc),
                    "freq_dom_hz": spec[0],
                    "entropie_spectrale": spec[1],
                    "autocorr_max_10_50": spec[2],
                    "log10_ratio_gyro_acc":
                        math.log10(r_gyro / r_acc),
                    "dispersion_gravite": float(
                        rms_axes.std() / rms_axes.mean())
                    if rms_axes.mean() > 0 else 0.0,
                    "std_attitude_roll": float(roll.std()),
                    **demo[sid]})
    info["exclusions"] = exclusions
    if not keep_raw:
        shutil.rmtree(dest, ignore_errors=True)
        archive.unlink(missing_ok=True)
    return lignes, info


def finaliser(lignes, cfg, info, cause_repli=None):
    # Éligibilité et découpage par hash, gelés au protocole.
    par_sujet = {}
    for r in lignes:
        par_sujet.setdefault(r["groupe"], {0: 0, 1: 0})
        par_sujet[r["groupe"]][r["y"]] += 1
    eligibles = sorted(s for s, c in par_sujet.items()
                       if c[0] >= MIN_WIN and c[1] >= MIN_WIN)
    ineligibles = sorted(set(par_sujet) - set(eligibles))
    if cfg is PRIMAIRE and len(eligibles) < 40:
        raise BlocageStructurel(
            f"sujets éligibles {len(eligibles)} < 40")
    if len(eligibles) < 9:
        raise BlocageStructurel(
            f"sujets éligibles {len(eligibles)} trop peu")
    tri = sorted(eligibles,
                 key=lambda s: sha_text(
                     f"{cfg['hash_prefixe']}-{s}"))
    n_cal = math.ceil(2 * len(tri) / 3)
    cal_sujets, res_sujets = tri[:n_cal], tri[n_cal:]
    bloc_de = {s: 0 for s in cal_sujets}
    bloc_de.update({s: 1 for s in res_sujets})
    retenues = [dict(r, bloc=bloc_de[r["groupe"]])
                for r in lignes if r["groupe"] in bloc_de]
    retenues.sort(key=lambda r: (r["bloc"], r["groupe"], r["y"]))
    cols = ([cfg["baseline"]] + cfg["traits"] + cfg["confondants"]
            + ["y", "groupe", "bloc"])
    eval_csv = HERE / "evaluation_apport.csv"
    with eval_csv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in retenues:
            w.writerow({c: r[c] for c in cols})

    def route(extra, sortie):
        cmd = [sys.executable, str(MONOLITHE), "--apport-structure",
               "--enable-apport-structure", "--input", str(eval_csv),
               "--baseline", cfg["baseline"],
               "--traits", ",".join(cfg["traits"]),
               "--label", "y", "--groupe", "groupe",
               "--bloc", "bloc", "--gain-min", "0.03",
               "--l2", "1.0", "--output", str(sortie)] + extra
        proc = subprocess.run(cmd, capture_output=True, text=True)
        return proc.returncode, json.loads(
            pathlib.Path(sortie).read_text())

    code, out = route(["--confondants",
                       ",".join(cfg["confondants"])],
                      HERE / "apport_monolithe.json")
    code_sans, out_sans = route(
        [], HERE / "garde_sans_declaration.json")
    code_aucun, out_aucun = route(
        ["--aucun-confondu-connu"],
        HERE / "garde_aucun_declare.json")
    if code != 0:
        raise RuntimeError(f"route refusée: {out.get('statut')}")

    # Réplication scores A_conf/B_conf, bootstrap, hétérogénéité.
    mat = {c: np.array([r[c] for r in retenues], float)
           for c in cols}
    y, bloc = mat["y"], mat["bloc"]
    mcal, mres = bloc == 0, bloc == 1
    directions, structure = {}, np.zeros(len(retenues))
    for t in cfg["traits"]:
        a = auc(y[mcal], mat[t][mcal])
        directions[t] = 1 if a >= 0.5 else -1
        v = mat[t]
        structure += directions[t] * (v - v[mcal].mean()) \
            / v[mcal].std()
    structure /= len(cfg["traits"])

    def z(v):
        return (v - v[mcal].mean()) / v[mcal].std()

    design_ols = np.column_stack(
        [np.ones(len(y)), z(mat[cfg["baseline"]])]
        + [z(mat[c]) for c in cfg["confondants"]])
    coef, *_ = np.linalg.lstsq(design_ols[mcal], structure[mcal],
                               rcond=None)
    residu_aj = structure - design_ols @ coef
    modeles = out["modeles"]

    def score(nom, X):
        w = np.array(modeles[nom]["coefficients"], float)
        return np.column_stack([np.ones(len(y)), X]) @ w

    X_a = np.column_stack([z(mat[cfg["baseline"]])]
                          + [z(mat[c]) for c in cfg["confondants"]])
    X_b = np.column_stack([X_a, z(residu_aj)])
    s_a = score("A_avec_confonduants", X_a)
    s_b = score("B_avec_confonduants_plus_residu_ajuste", X_b)
    gain_rep = auc(y[mres], s_b[mres]) - auc(y[mres], s_a[mres])
    gain_route = out["hors_echantillon"]["gain_avec_confonduants"]
    rng = np.random.default_rng(20261229)
    groupes_res = sorted(set(mat["groupe"][mres].astype(int)))
    gains_boot = []
    idx_par_groupe = {g: np.where(mres & (mat["groupe"] == g))[0]
                      for g in groupes_res}
    for _ in range(2000):
        tirage = rng.choice(groupes_res, size=len(groupes_res),
                            replace=True)
        idx = np.concatenate([idx_par_groupe[g] for g in tirage])
        if len(np.unique(y[idx])) < 2:
            continue
        gains_boot.append(auc(y[idx], s_b[idx])
                          - auc(y[idx], s_a[idx]))
    gains_boot = np.array(gains_boot)
    hetero = []
    for g in groupes_res:
        idx = idx_par_groupe[g]
        aa = auc(y[idx], s_a[idx])
        bb = auc(y[idx], s_b[idx])
        hetero.append({"groupe": int(g), "n": int(len(idx)),
                       "positifs": int(y[idx].sum()),
                       "auc_A_conf": aa, "auc_B_conf": bb,
                       "gain": bb - aa})
    gains_g = np.array([h["gain"] for h in hetero])
    with (HERE / "scores_reserve.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["groupe", "y", "score_A_conf", "score_B_conf"])
        for i in np.where(mres)[0]:
            w.writerow([int(mat["groupe"][i]), int(y[i]),
                        s_a[i], s_b[i]])
    with (HERE / "heterogeneite_groupes_reserve.csv").open(
            "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(hetero[0].keys()))
        w.writeheader()
        w.writerows(hetero)

    resultats = {
        "terrain": cfg["nom"],
        "cause_repli": cause_repli,
        "protocole_sha256": sha_file(HERE / "PROTOCOLE_GELE.md"),
        "monolithe_sha256": sha_file(MONOLITHE),
        "source_url": cfg["url"], "doi_jeu": cfg["doi_jeu"],
        "doi_article": cfg["doi_article"],
        "licence": cfg["licence"],
        "archive_octets": info.get("archive_octets"),
        "archive_sha256": info.get("archive_sha256"),
        "note_telechargement": info.get("note_telechargement"),
        "participants_octets": info.get("participants_octets"),
        "participants_sha256": info.get("participants_sha256"),
        "fichiers_utilises_sha256": info.get("fichiers_utilises"),
        "canaux": info.get("canaux"),
        "exclusions": info.get("exclusions"),
        "sujets_avec_fenetres": len(par_sujet),
        "sujets_eligibles": len(eligibles),
        "sujets_ineligibles": ineligibles,
        "sujets_calibration": cal_sujets,
        "sujets_reserve": res_sujets,
        "lignes_retenues": len(retenues),
        "baseline": cfg["baseline"], "traits": cfg["traits"],
        "confondants": cfg["confondants"],
        "effectifs": out.get("effectifs"),
        "statut_route": out.get("statut"), "code_route": code,
        "auc_calibration": out.get("auc_calibration"),
        "auc_reserve": out.get("auc_reserve"),
        "hors_echantillon": out.get("hors_echantillon"),
        "directions_traits_calibration": directions,
        "gain_replique_runner": gain_rep,
        "ecart_gain_runner_route": gain_rep - gain_route,
        "bootstrap_groupe_reserve": {
            "tirages": int(len(gains_boot)), "graine": 20261229,
            "mediane": float(np.median(gains_boot)),
            "ic95": [float(np.percentile(gains_boot, 2.5)),
                     float(np.percentile(gains_boot, 97.5))],
            "fraction_gain_positif": float(np.mean(gains_boot > 0)),
            "fraction_gain_sup_003": float(
                np.mean(gains_boot > 0.03))},
        "heterogeneite_reserve": {
            "groupes": hetero,
            "gain_median": float(np.median(gains_g)),
            "gain_q1": float(np.percentile(gains_g, 25)),
            "gain_q3": float(np.percentile(gains_g, 75)),
            "gain_min": float(gains_g.min()),
            "gain_max": float(gains_g.max()),
            "fraction_groupes_gain_positif": float(
                np.mean(gains_g > 0))},
        "gardes": {
            "sans_declaration": {
                "code": code_sans,
                "statut": out_sans.get("statut")},
            "aucun_declare_controle_logiciel": {
                "code": code_aucun,
                "statut": out_aucun.get("statut"),
                "gain_sans": out_aucun.get(
                    "hors_echantillon", {}).get(
                        "gain_sans_confonduants"),
                "gain_avec": out_aucun.get(
                    "hors_echantillon", {}).get(
                        "gain_avec_confonduants")}},
    }
    (HERE / "resultats.json").write_text(
        json.dumps(resultats, indent=2, ensure_ascii=False))
    ecrire_dictionnaire(cfg)
    ecrire_provenance(cfg, info, resultats, cause_repli)
    ecrire_manifest()
    print(json.dumps({
        "terrain": cfg["nom"], "statut": out.get("statut"),
        "gain_sans": out["hors_echantillon"]
        ["gain_sans_confonduants"],
        "gain_avec": gain_route,
        "effectifs": out.get("effectifs"),
        "bootstrap_ic95": resultats["bootstrap_groupe_reserve"]
        ["ic95"]}, indent=2, ensure_ascii=False))
    return resultats


def ecrire_dictionnaire(cfg):
    defs = {
        cfg["baseline"]: ("baseline", "log10 RMS amplitude, fenêtre 128"),
        "freq_dom_hz": ("trait", "fréquence dominante 0,3-5 Hz (Hz)"),
        "entropie_spectrale": ("trait", "entropie spectrale normalisée"),
        "autocorr_max_10_50": ("trait", "autocorrélation max retards 10-50"),
        "log10_ratio_gyro_acc_chest": ("trait", "log10 RMS gyro/RMS acc poitrine"),
        "log10_ratio_gyro_acc": ("trait", "log10 RMS gyro/RMS acc"),
        "log10_ratio_membre_tronc": ("trait", "log10 RMS acc membres/RMS acc poitrine"),
        "pas_angulaire_quat_chest": ("trait", "pas angulaire quaternion moyen rad/échantillon"),
        "dispersion_gravite": ("trait", "dispersion RMS axes gravité / moyenne"),
        "std_attitude_roll": ("trait", "écart-type attitude.roll fenêtre"),
        "age_years": ("confondu", "âge déclaré (ans)"),
        "sex_male": ("confondu", "1 homme, 0 femme, 0,5 autre/manquant"),
        "height_m": ("confondu", "taille (m)"),
        "weight_kg": ("confondu", "poids (kg)"),
        "y": ("label", "1 classe positive déclarée, 0 classe négative"),
        "groupe": ("groupe", "identifiant sujet, indépendance"),
        "bloc": ("bloc", "0 calibration, 1 réservé jamais vu"),
    }
    cols = ([cfg["baseline"]] + cfg["traits"] + cfg["confondants"]
            + ["y", "groupe", "bloc"])
    with (HERE / "dictionnaire_colonnes.csv").open(
            "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["colonne", "role", "definition"])
        for c in cols:
            role, definition = defs.get(c, ("", ""))
            w.writerow([c, role, definition])


def ecrire_provenance(cfg, info, resultats, cause_repli):
    lignes = [
        "# Provenance — apport confondants, autre terrain neuf",
        "",
        f"- Terrain retenu : `{cfg['nom']}`"
        + (f" (repli, cause : {cause_repli})" if cause_repli else ""),
        f"- Source téléchargée : {cfg['url']}",
        f"- DOI jeu : {cfg['doi_jeu']} ; DOI article : "
        f"{cfg['doi_article']} ; licence : {cfg['licence']}.",
        "- Attribution principal : Rivas-Caicedo, Saldaña-Aristizabal, "
        "Niño-Tejada & Patarroyo-Montenegro, Data 2025, 10(8), 129 ; "
        "jeu Zenodo v2 DOI 10.5281/zenodo.15830858, CC BY 4.0.",
        "- Attribution repli éventuel : Malekzadeh, Clegg, Cavallaro "
        "& Haddadi, MotionSense, dépôt GitHub licence MIT, commit "
        "261cb0d60611a049ab38127738e42cc510ed50f4.",
        f"- Archive téléchargée : {info.get('archive_octets')} "
        f"octets, SHA-256 `{info.get('archive_sha256')}`. Brut non "
        "conservé dans le checkpoint ; retéléchargement à la source, "
        "dérivés et hachages consignés.",
        "- Nature des lignes : fenêtres de 128 échantillons (2,56 s à "
        "50 Hz) de mesures inertielles instrumentales, étiquette "
        "d'activité scriptée des auteurs du jeu, confondants "
        "démographiques déclarés par sujet. Aucune mesure clinique, "
        "aucun diagnostic.",
        "- Production des valeurs : baseline et traits calculés par "
        "`runner.py` selon les formules gelées au protocole ; "
        "directions, standardisations, résidualisations et modèles "
        "appris en calibration seulement par la route "
        "`--apport-structure` du monolithe 2.14.0 "
        f"(SHA-256 `{resultats['monolithe_sha256']}`).",
        f"- Protocole gelé avant téléchargement, SHA-256 "
        f"`{resultats['protocole_sha256']}`.",
        f"- Sujets éligibles {resultats['sujets_eligibles']}, "
        f"calibration {len(resultats['sujets_calibration'])}, "
        f"réservé {len(resultats['sujets_reserve'])}, lignes "
        f"{resultats['lignes_retenues']}.",
        "- Ce qui manque : vitesse de tapis / résistance vélo, "
        "placement exact des capteurs, ordre fixe des activités, "
        "session unique par sujet ; confondance résiduelle possible.",
        "",
        "## Fichiers sources utilisés (SHA-256)",
        "",
    ]
    for nom, h in sorted((info.get("fichiers_utilises") or {}).items()):
        lignes.append(f"- `{nom}` : `{h}`")
    (HERE / "PROVENANCE.md").write_text("\n".join(lignes) + "\n")


def ecrire_manifest():
    noms = sorted(p.name for p in HERE.iterdir()
                  if p.is_file() and p.name != "MANIFEST_SHA256.txt")
    with (HERE / "MANIFEST_SHA256.txt").open("w") as f:
        for nom in noms:
            f.write(f"{sha_file(HERE / nom)}  {nom}\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep-raw", action="store_true")
    args = ap.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    try:
        lignes, info = charger_principal(args.keep_raw)
        finaliser(lignes, PRIMAIRE, info)
    except BlocageStructurel as e:
        cause = f"terrain principal bloqué: {e}"
        print(cause, file=sys.stderr)
        lignes, info = charger_repli(args.keep_raw)
        finaliser(lignes, REPLI, info, cause_repli=cause)


if __name__ == "__main__":
    main()
