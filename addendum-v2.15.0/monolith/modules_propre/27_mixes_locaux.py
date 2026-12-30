# Mixes locaux calibrés — 2026-12-30, sur le mot de Zackary :
# paires d'estimateurs à signes opposés calibrées localement,
# confirmées sous protocoles gelés sur domaines nommés séparés
# (porte complète avec gain sur charge électrique clients
# été->hiver ; reproduction locale parole no->yes). Deux claims
# séparés, jamais confondus : conditionnement (gain exigé selon
# protocole déclaré) et reproduction (gain descriptif, non
# garanti). Domaine nommé, calibration apprise hors monolithe
# sur unités disjointes, provenance déclarée, refus sans opt-in,
# domaine, calibration, ou en cas de fuite de groupe, estimateur
# ou strate inconnus. Sortie descriptive par paire x strate,
# jamais moyennée en verdict de classe, verdict régime None,
# prédiction NON_DEMONTREE, aucune conclusion clinique. Aucun
# domaine codé, aucun motif figé universel, référence 4 et
# T_log loi non démontrés.

STRATES_MIXES = ("bruit0_perbas", "bruit0_perhaut",
                 "bruitpos_perbas", "bruitpos_perhaut")


def mixes_locaux(cellules, calibration=None, domaine=None,
                 claim="reproduction", proportion_min=0.60,
                 gain_min=0.03, explicite=False,
                 input_sha256=None, calibration_sha256=None):
    """Lecture descriptive de paires calibrées localement.

    cellules : [{groupe, strate,
                 signes: {estimateur: [signe, reactif]}}]
    calibration : {domaine, provenance,
                   groupes_calibration, paires: [{a,b,strate}]}
    """
    base = {"mode": "mixes_locaux_opt_in",
            "verdict_regime": None,
            "prediction": "NON_DEMONTREE",
            "conclusion_clinique": None,
            "claim_declare": claim,
            "lecture": ("reproduction locale calibrée, domaine "
                        "nommé, calibration disjointe ; gain "
                        "non garanti sauf claim "
                        "conditionnement jugé sur gain déclaré"),
            "input_sha256": input_sha256,
            "calibration_sha256": calibration_sha256,
            "lien_theorie": (
                "qualification avant classes ; mixes de "
                "réactions C2-C6 sans moyenne de verdict ; "
                "aucun lien démontré référence 4 ni T_log loi")}

    def refuse(statut, raison):
        base.update({"statut": statut, "raison": raison})
        return base

    if not explicite:
        return refuse("REFUSE_SANS_OPTIN",
                      "--enable-mixes-locaux requis, "
                      "jamais automatique")
    if not domaine or not str(domaine).strip():
        return refuse("REFUSE_DOMAINE_ABSENT",
                      "domaine nommé obligatoire : aucune "
                      "calibration ne voyage sans domaine")
    if claim not in ("reproduction", "conditionnement"):
        return refuse("REFUSE_CLAIM_INCONNU",
                      "claim reproduction ou conditionnement "
                      "seulement, jamais confondus")
    if not calibration or not isinstance(calibration, dict):
        return refuse("REFUSE_CALIBRATION_ABSENTE",
                      "calibration locale obligatoire, "
                      "apprise sur unités disjointes")
    if str(calibration.get("domaine", "")).strip() != str(
            domaine).strip():
        return refuse("REFUSE_DOMAINE_CALIBRATION",
                      "domaine de calibration différent du "
                      "domaine déclaré")
    if not str(calibration.get("provenance", "")).strip():
        return refuse("REFUSE_PROVENANCE_CALIBRATION",
                      "provenance de calibration obligatoire")
    paires = calibration.get("paires") or []
    if not paires:
        return refuse("REFUSE_CALIBRATION_VIDE",
                      "aucune paire calibrée")
    connus = set()
    for groupe in CHAMPS_BATTERIE_PAR_GROUPE.values():
        connus.update(groupe)
    connus.discard("SpectralRegime")
    for p in paires:
        if (p.get("a") not in connus
                or p.get("b") not in connus
                or p.get("a") == p.get("b")):
            return refuse("REFUSE_ESTIMATEUR_INCONNU",
                          "paire hors batterie numérique "
                          "ou dégénérée")
        if p.get("strate") not in STRATES_MIXES:
            return refuse("REFUSE_STRATE_INCONNUE",
                          "strate hors des quatre strates "
                          "déclarées")
    groupes_cal = {str(g) for g in
                   (calibration.get("groupes_calibration")
                    or [])}
    if not groupes_cal:
        return refuse("REFUSE_GROUPES_CALIBRATION",
                      "groupes de calibration obligatoires "
                      "pour prouver la disjonction")
    cellules = list(cellules or [])
    if not cellules:
        return refuse("REFUSE_CELLULES_VIDES",
                      "aucune cellule jugée fournie")
    groupes_juges = {str(c.get("groupe")) for c in cellules}
    if groupes_cal & groupes_juges:
        return refuse("REFUSE_FUITE_GROUPE",
                      "chevauchement calibration / unités "
                      "jugées refusé")

    def evaluable(c, a, b):
        sa = (c.get("signes") or {}).get(a)
        sb = (c.get("signes") or {}).get(b)
        return bool(sa and sb and sa[1] and sb[1]
                    and sa[0] != 0 and sb[0] != 0)

    def opposee(c, a, b):
        return c["signes"][a][0] == -c["signes"][b][0]

    detail = []
    ev = opp = ev_all = opp_all = 0
    par_groupe = {}
    for p in paires:
        rr = [c for c in cellules
              if c.get("strate") == p["strate"]
              and evaluable(c, p["a"], p["b"])]
        o = sum(opposee(c, p["a"], p["b"]) for c in rr)
        ra = [c for c in cellules
              if evaluable(c, p["a"], p["b"])]
        oa = sum(opposee(c, p["a"], p["b"]) for c in ra)
        ev += len(rr); opp += o
        ev_all += len(ra); opp_all += oa
        detail.append({"a": p["a"], "b": p["b"],
                       "strate": p["strate"],
                       "evaluable": len(rr), "opposees": o,
                       "proportion": (o / len(rr)
                                      if rr else None)})
        for c in rr:
            d = par_groupe.setdefault(
                str(c.get("groupe")), [0, 0])
            d[0] += 1
            d[1] += int(opposee(c, p["a"], p["b"]))
    proportion = opp / ev if ev else None
    hors = opp_all / ev_all if ev_all else None
    gain = (proportion - hors
            if proportion is not None and hors is not None
            else None)
    if proportion is None:
        statut = "NON_EVALUABLE"
    elif claim == "conditionnement":
        statut = ("CONDITIONNEMENT_TENU"
                  if proportion >= proportion_min
                  and gain is not None and gain >= gain_min
                  else "CONDITIONNEMENT_NON_TENU")
    else:
        statut = ("REPRODUCTION_TENUE"
                  if proportion >= proportion_min
                  else "REPRODUCTION_NON_TENUE")
    base.update({
        "statut": statut,
        "domaine": str(domaine),
        "provenance_calibration":
            calibration.get("provenance"),
        "selections": len(paires),
        "cellules_evaluables": ev,
        "opposees": opp,
        "proportion": proportion,
        "hors_strate_proportion": hors,
        "hors_strate_evaluables": ev_all,
        "gain_vs_hors_strate": gain,
        "gain_exige": claim == "conditionnement",
        "gain_non_garanti": claim == "reproduction",
        "proportion_min_declaree": float(proportion_min),
        "gain_min_declare": float(gain_min),
        "groupes_juges_evaluables": len(
            [g for g, v in par_groupe.items() if v[0] > 0]),
        "par_groupe": {
            g: {"evaluable": v[0], "opposees": v[1],
                "proportion": v[1] / v[0]}
            for g, v in sorted(par_groupe.items())
            if v[0] > 0},
        "detail_paires": detail,
        "regle": ("calibration apprise hors monolithe sur "
                  "unités disjointes ; unités jugées jamais "
                  "utilisées pour sélectionner"),
        "limites": ("lecture descriptive dans le domaine "
                    "nommé seulement ; ni motif universel, "
                    "ni transfert sans recalibration, ni "
                    "régime, causalité, prédiction, "
                    "clinique")})
    return base


def route_mixes_locaux(argv=None):
    """Route opt-in --mixes-locaux, calibration locale."""
    ap = argparse.ArgumentParser(
        description="Mixes locaux calibrés : domaine nommé "
                    "et calibration disjointe obligatoires, "
                    "claims séparés, jamais verdict",
        allow_abbrev=False)
    ap.add_argument("--input", required=True,
                    help="JSON cellules jugées")
    ap.add_argument("--calibration",
                    help="JSON calibration locale")
    ap.add_argument("--domaine")
    ap.add_argument("--claim", default="reproduction",
                    choices=("reproduction",
                             "conditionnement"))
    ap.add_argument("--proportion-min", type=float,
                    default=0.60)
    ap.add_argument("--gain-min", type=float, default=0.03)
    ap.add_argument("--output")
    ap.add_argument("--enable-mixes-locaux",
                    action="store_true")
    q = ap.parse_args(argv)
    cellules = json.loads(
        pathlib.Path(q.input).read_text(encoding="utf-8"))
    if isinstance(cellules, dict):
        cellules = cellules.get("cellules") or []
    calibration = None
    cal_sha = None
    if q.calibration:
        brut = pathlib.Path(q.calibration).read_bytes()
        cal_sha = hashlib.sha256(brut).hexdigest()
        calibration = json.loads(brut.decode("utf-8"))
    out = mixes_locaux(
        cellules, calibration=calibration, domaine=q.domaine,
        claim=q.claim, proportion_min=q.proportion_min,
        gain_min=q.gain_min,
        explicite=bool(q.enable_mixes_locaux),
        input_sha256=hashlib.sha256(
            pathlib.Path(q.input).read_bytes()).hexdigest(),
        calibration_sha256=cal_sha)
    out["source"] = q.input
    out["provenance"] = (
        "cellules et calibration fournies par l'appelant ; "
        "domaine, claim et seuils déclarés par l'appelant ; "
        "aucune donnée embarquée")
    emettre(out, q.output)
    return 2 if str(out.get("statut", "")).startswith(
        "REFUSE") else 0


def mixes_locaux_autotest():
    """Autotest logiciel mixes locaux, aucune science."""
    noms = []
    for groupe in CHAMPS_BATTERIE_PAR_GROUPE.values():
        noms.extend(groupe)
    noms = [n for n in noms if n != "SpectralRegime"]
    a, b = noms[0], noms[1]
    cellules = []
    for g in range(10):
        for strate in STRATES_MIXES:
            cellules.append({
                "groupe": f"juge{g}", "strate": strate,
                "signes": {a: [1, True], b: [-1, True]}})
    calibration = {
        "domaine": "domaine autotest",
        "provenance": "autotest logiciel, aucune donnée",
        "groupes_calibration": [f"cal{g}" for g in range(10)],
        "paires": [{"a": a, "b": b, "strate": s}
                   for s in STRATES_MIXES]}
    ok = mixes_locaux(cellules, calibration=calibration,
                      domaine="domaine autotest",
                      claim="reproduction", explicite=True)
    cond = mixes_locaux(cellules, calibration=calibration,
                        domaine="domaine autotest",
                        claim="conditionnement",
                        explicite=True)
    sans_optin = mixes_locaux(
        cellules, calibration=calibration,
        domaine="domaine autotest", explicite=False)
    sans_domaine = mixes_locaux(
        cellules, calibration=calibration, domaine=None,
        explicite=True)
    sans_cal = mixes_locaux(
        cellules, calibration=None,
        domaine="domaine autotest", explicite=True)
    fuite_cal = dict(calibration)
    fuite_cal["groupes_calibration"] = ["juge0"]
    fuite = mixes_locaux(cellules, calibration=fuite_cal,
                         domaine="domaine autotest",
                         explicite=True)
    tests = {
        "reproduction_tenue": (
            ok["statut"] == "REPRODUCTION_TENUE"
            and ok["proportion"] == 1.0
            and ok["gain_non_garanti"] is True),
        "conditionnement_gain_nul_non_tenu": (
            cond["statut"] == "CONDITIONNEMENT_NON_TENU"
            and cond["gain_vs_hors_strate"] == 0.0),
        "sans_optin_refuse": (
            sans_optin["statut"] == "REFUSE_SANS_OPTIN"),
        "sans_domaine_refuse": (
            sans_domaine["statut"]
            == "REFUSE_DOMAINE_ABSENT"),
        "sans_calibration_refuse": (
            sans_cal["statut"]
            == "REFUSE_CALIBRATION_ABSENTE"),
        "fuite_groupe_refusee": (
            fuite["statut"] == "REFUSE_FUITE_GROUPE"),
        "verrous": (ok["verdict_regime"] is None
                    and ok["prediction"] == "NON_DEMONTREE"
                    and ok["conclusion_clinique"] is None),
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()),
            "total": len(tests), "checks": tests,
            "scope": "mixes_locaux_logiciel_seulement"}
