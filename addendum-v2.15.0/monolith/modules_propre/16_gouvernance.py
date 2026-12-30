# Gouvernance des contrats — contrats exhaustifs, parse exact,
# qualification avant mesure, provenance des calibrations.
CALIBRATIONS_PROVENANCE = {'seuil_bruit_aiguillage': {'valeur': 0.04206727548990689, 'provenance': 'dev20, calibration A TFIM/sigmoide/Ising/sigmoide AR, 2026-12-27', 'domaine_validite': 'systemes dev20 ; pas universel, recalibrer hors domaine'}, 'anti_bord': {'valeur': 'groupe >= max(15, ceil(0,10 n)), rang (2,98)', 'provenance': 'choix gele 2026-12-27, non calibre population', 'domaine_validite': 'garde descriptive, pas un seuil physique'}, 'cassure_lag1': {'valeur': 0.2, 'provenance': 'dev7 cassure deux etages', 'domaine_validite': 'residus de cassure, pas universel'}, 'traits_rang': {'valeur': 'C2 Higuchi, C4 lag1, C6 SampleEn orientes', 'provenance': 'dev15 transfert, choix sur transfert mesure', 'domaine_validite': 'domaines dev15 ; rang, pas alarme'}, 'garde_m': {'valeur': 'balayage m + rang C7 exiges avant alerte seuil 4', 'provenance': 'dev8/dev9 artefact reconstruction', 'domaine_validite': 'estimateurs delay-embedding'}}
ARGS_GOUVERNANCE = {"--order": ("str", "undeclared"),
                    "--exchangeability": ("str", "undeclared")}
_NOMS_INDEX = ("step", "index", "t", "time", "temps")

# Contrat exhaustif par route canonique : arguments exacts
# (aucune abréviation), défauts effectifs, types de nuls
# internes, ordre, échangeabilité, schéma. Les arguments
# --order/--exchangeability sont acceptés par toutes les
# routes lisant un tableau.
CONTRATS_ROUTES = {
 '--aiguillage': {"schema": ('tlog-clean-aiguillage-v2', {'aiguillage': 'bruite scan / lisse pics familles / abstention'}), "args": {'--input': ('str', None), '--control': ('str', None), '--output': ('str', None), '--pas-valeur': ('float', None), '--pas-unite': ('str', None), '--pas-provenance': ('str', None), '--sous-echantillonnages': ('str', '1,2,5,10')}, "flags": (),
        "requis": ('--input',), "colonne": 'controle_optionnel_lignes_declarees', "ordre": 'axe_controle_ou_lignes',
        "nuls": 'aucun'},
 '--ancres': {"schema": ('tlog-clean-ancres-v1', CLASSES_C1_C8), "args": {'--input': ('str', None), '--column': ('str', None), '--n-null': ('int', 0), '--seed': ('int', 0), '--order': ('str', 'undeclared'), '--exchangeability': ('str', 'undeclared'), '--figures': ('str', None), '--output': ('str', None)}, "flags": (),
        "requis": ('--input',), "colonne": 'requise_si_ambigue', "ordre": 'temporel_degrade_si_undeclared',
        "nuls": 'ancres_c1_c8'},
 '--axe': {"schema": ('tlog-clean-axe-v2', {'LIEN': 'permutation axe', 'CASSURE': 'spline+permutation residus', 'REGIME': 'non etabli'}), "args": {'--input': ('str', None), '--control': ('str', None), '--seed': ('int', 20261227), '--figures': ('str', None), '--output': ('str', None), '--families-json': ('str', None), '--pas-valeur': ('float', None), '--pas-unite': ('str', None), '--pas-provenance': ('str', None)}, "flags": ('--no-lien', '--rotations-familles'),
        "requis": ('--input', '--control'), "colonne": 'controle_requis', "ordre": 'axe_controle',
        "nuls": 'axe_interne'},
 '--cascade': {"schema": ('tlog-clean-cascade-v3', CLASSES_C1_C8), "args": {'--input': ('str', None), '--control': ('str', None), '--column': ('str', None), '--seed': ('int', 0), '--n-boot': ('int', 200), '--n-null': ('int', 5), '--nulls': ('str', 'iaaft,blanc,fbm_h05'), '--exchangeability': ('str', 'undeclared'), '--block-len': ('int', None), '--horizons': ('str', '1,3,6,12'), '--telemetry': ('str', None), '--workers': ('int', None), '--families-json': ('str', None), '--figures': ('str', None), '--output': ('str', None), '--pas-valeur': ('float', None), '--pas-unite': ('str', None), '--pas-provenance': ('str', None)}, "flags": ('--descriptive-bord',),
        "requis": ('--input',), "colonne": 'controle_ou_colonne_requis_si_ambigue', "ordre": 'axe_controle_ou_lignes',
        "nuls": 'cascade'},
 '--cassure': {"schema": ('tlog-clean-cassure-v1', {'LIEN': 'permutation axe', 'CASSURE': 'deux etages spline/IAAFT', 'REGIME': 'non etabli'}), "args": {'--input': ('str', None), '--control': ('str', None), '--seed': ('int', 20261227), '--output': ('str', None)}, "flags": ('--no-lien',),
        "requis": ('--input', '--control'), "colonne": 'controle_requis', "ordre": 'axe_controle',
        "nuls": 'cassure_interne'},
 '--hybride': {"schema": ('tlog-clean-hybride-v1', {'hybride': 'supervise explicite, non certifie, jamais diagnostic'}), "args": {'--input': ('str', None), '--label': ('str', None), '--group': ('str', None), '--center': ('str', None), '--l2': ('float', 1.0), '--folds': ('int', 5), '--seed': ('int', 0), '--calibration': ('str', 'platt'), '--target-recall': ('float', 0.98), '--cost-fn': ('float', 20.0), '--output': ('str', None)}, "flags": ('--enable-hybride', '--descriptive-bord'),
        "requis": ('--input', '--label'), "colonne": 'label_requis', "ordre": 'transversal',
        "nuls": 'hybride'},
 '--mono': {"schema": ('tlog-clean-mono-v2', CLASSES_C1_C8), "args": {'--input': ('str', None), '--column': ('str', None), '--control': ('str', None), '--seed': ('int', 0), '--n-boot': ('int', 200), '--n-null': ('int', 0), '--figures': ('str', None), '--output': ('str', None), '--pas-valeur': ('float', None), '--pas-unite': ('str', None), '--pas-provenance': ('str', None)}, "flags": ('--all-columns', '--descriptive-bord'),
        "requis": ('--input',), "colonne": 'requise_si_ambigue', "ordre": 'axe_controle_ou_lignes',
        "nuls": 'mono'},
 '--evaluate-gates': {"schema": ('tlog-clean-evaluate-gates-v1', CLASSES_C1_C8), "args": {'--input': ('str', None), '--control': ('str', None), '--column': ('str', None), '--protocol': ('str', None), '--calibration': ('str', None), '--output': ('str', None)}, "flags": (),
        "requis": ('--input', '--protocol'), "colonne": 'controle_ou_colonne_requis_si_ambigue', "ordre": 'axe_controle_ou_lignes',
        "nuls": 'portes'},
 '--tlog-conditions': {"schema": ('tlog-clean-tlog-conditions-v2', {'conditions_tlog': 'operateur/axe D/multi-echelles declares ou calibration jeu A/B, refus sinon, jamais reference figee, statut calibre gradue hors echantillon si calibration externe'}), "args": {'--input': ('str', None), '--column': ('str', None), '--protocol': ('str', None), '--calibration': ('str', None), '--output': ('str', None)}, "flags": (),
        "requis": ('--input', '--protocol'), "colonne": 'controle_ou_colonne_requis_si_ambigue', "ordre": 'axe_declare_protocole',
        "nuls": 'conditions_tlog'},
 '--survie': {"schema": ('tlog-clean-survie-v1', {'survie': 'duree/evenement, censure a droite explicite, KM/log-rank/Cox propre, baselines, hors echantillon, non certifie jamais diagnostic'}), "args": {'--input': ('str', None), '--duree': ('str', None), '--evenement': ('str', None), '--groupe': ('str', None), '--id': ('str', None), '--covariables': ('str', None), '--horizon': ('float', None), '--tau': ('float', None), '--alpha': ('float', 0.05), '--folds': ('int', 5), '--n-perm': ('int', 0), '--seed': ('int', 0), '--output': ('str', None)}, "flags": ('--groupe-dans-cox',),
        "requis": ('--input', '--duree', '--evenement'), "colonne": 'survie_duree_evenement', "ordre": 'transversal_duree_evenement',
        "nuls": 'survie'},
 '--calibration-d': {"schema": ('tlog-clean-calibration-d-v2', {'calibration_d': 'formule soeur T_log, decoupage temporel/blocs declare, apprend R et s sur A, evalue et inverse D sur B, refus de fuite, domaine de validite nomme, jamais reference figee, statut calibre gradue hors echantillon seuils geles B'}), "args": {'--input': ('str', None), '--column': ('str', None), '--protocol': ('str', None), '--output': ('str', None)}, "flags": ('--enable-calibration-d',),
        "requis": ('--input', '--protocol'), "colonne": 'controle_ou_colonne_requis_si_ambigue', "ordre": 'decoupage_declare_protocole',
        "nuls": 'calibration_d'},
 '--multi-references': {"schema": ('tlog-clean-multi-references-v1', {'multi_references': 'flot couple deux observables, dc1/dc2 apprises separement sur A, evaluees sur B, refus non identifiable, statut calibre gradue hors echantillon seuils geles'}), "args": {'--input': ('str', None), '--column': ('str', None), '--protocol': ('str', None), '--output': ('str', None)}, "flags": ('--enable-multi-references',),
        "requis": ('--input', '--protocol'), "colonne": 'controle_ou_colonne_requis_si_ambigue', "ordre": 'decoupage_declare_protocole',
        "nuls": 'multi_references'},
 '--direction-rang': {"schema": ('tlog-clean-direction-rang-v1', {'direction_rang': 'd_erank/d_pr deux familles separees jamais moyennees, descriptif seulement, jamais verdict'}), "args": {'--input': ('str', None), '--columns': ('str', None), '--windows': ('int', 6), '--output': ('str', None)}, "flags": ('--enable-direction-rang',),
        "requis": ('--input',), "colonne": 'multivarie_declare', "ordre": 'lignes_ordonnees_declarees',
        "nuls": 'aucun'},
 '--evaluation-gardee': {"schema": ('tlog-clean-evaluation-gardee-v1', {'evaluation_gardee': 'baseline simple declaree obligatoire, gain hors echantillon score jamais seul, qualification groupe avant mesure, nul intra-groupe ou abstention, jamais verdict'}), "args": {'--input': ('str', None), '--score': ('str', None), '--baseline': ('str', None), '--label': ('str', None), '--groupe': ('str', None), '--bloc': ('str', None), '--gain-min': ('float', 0.03), '--n-null': ('int', 199), '--seed': ('int', 0), '--output': ('str', None)}, "flags": ('--enable-evaluation-gardee',),
        "requis": ('--input', '--score', '--label', '--bloc'), "colonne": 'score_declare', "ordre": 'transversal_blocs_declares',
        "nuls": 'gardes_transversal'},
 '--apport-structure': {"schema": ('tlog-clean-apport-structure-v1', {'apport_structure': 'baseline declaree obligatoire, confondants declares ou aucun confondu connu explicite refus sinon, residu appris calibration seulement, gains sans/avec cote a cote porte sur gain avec, groupe obligatoire fuite refusee, jamais verdict'}), "args": {'--input': ('str', None), '--baseline': ('str', None), '--traits': ('str', None), '--label': ('str', None), '--groupe': ('str', None), '--bloc': ('str', None), '--confondants': ('str', None), '--gain-min': ('float', 0.03), '--l2': ('float', 1.0), '--output': ('str', None)}, "flags": ('--enable-apport-structure', '--aucun-confondu-connu'),
        "requis": ('--input', '--label', '--bloc'), "colonne": 'baseline_traits_declares', "ordre": 'transversal_blocs_declares',
        "nuls": 'aucun'},
 '--mixes-locaux': {"schema": ('tlog-clean-mixes-locaux-v1', {'mixes_locaux': 'domaine nomme et calibration disjointe obligatoires, claims reproduction gain non garanti / conditionnement gain exige separes, refus sans opt-in domaine calibration, fuite groupe refusee, jamais verdict'}), "args": {'--input': ('str', None), '--calibration': ('str', None), '--domaine': ('str', None), '--claim': ('str', 'reproduction'), '--proportion-min': ('float', 0.60), '--gain-min': ('float', 0.03), '--output': ('str', None)}, "flags": ('--enable-mixes-locaux',),
        "requis": ('--input',), "colonne": 'cellules_declarees', "ordre": 'transversal_groupes_declares',
        "nuls": 'aucun'},
 '--protocole': {"schema": ('tlog-clean-protocole-v1', {'protocole': 'evenement defini avant lecture'}), "args": {'--output': ('str', None)}, "flags": (),
        "requis": (), "colonne": 'sans_tableau', "ordre": 'sans_objet',
        "nuls": 'aucun'},
 '--qualification': {"schema": ('tlog-clean-qualification-v2', {'qualification': 'avant mesure, un verdict + raisons'}), "args": {'--input': ('str', None), '--column': ('str', None), '--order': ('str', 'undeclared'), '--dt': ('float', None), '--clock-provenance': ('str', None), '--cutoff': ('int', None), '--theiler-samples': ('int', None), '--n-null': ('int', 0), '--seed': ('int', 0), '--alpha': ('float', 0.05), '--exchangeability': ('str', 'undeclared'), '--output': ('str', None), '--pas-valeur': ('float', None), '--pas-unite': ('str', None), '--pas-provenance': ('str', None)}, "flags": (),
        "requis": ('--input',), "colonne": 'requise_si_ambigue', "ordre": 'declare_par_appelant',
        "nuls": 'qualification'},
 '--rang': {"schema": ('tlog-clean-rang-v1', CLASSES_C1_C8), "args": {'--input': ('str', None), '--column': ('str', None), '--reference-input': ('str', None), '--reference-column': ('str', None), '--window': ('int', 240), '--step': ('int', None), '--seed': ('int', 0), '--n-null': ('int', 0), '--n-null-rang': ('int', 10), '--output': ('str', None)}, "flags": ('--descriptive-bord',),
        "requis": ('--input',), "colonne": 'requise_si_ambigue', "ordre": 'temporel_degrade_si_undeclared',
        "nuls": 'rang'},
 '--rotation': {"schema": ('tlog-clean-rotation-v3', CLASSES_C1_C8), "args": {'--input': ('str', None), '--control': ('str', None), '--seed': ('int', 20261227), '--n-null': ('int', 39), '--n-boot': ('int', 100), '--families-json': ('str', None), '--politique-primaire': ('str', 'abstention'), '--figures': ('str', None), '--output': ('str', None), '--pas-valeur': ('float', None), '--pas-unite': ('str', None), '--pas-provenance': ('str', None)}, "flags": ('--descriptive-bord',),
        "requis": ('--input', '--control'), "colonne": 'controle_requis', "ordre": 'axe_controle',
        "nuls": 'rotation'},
 '--verify': {"schema": ('tlog-clean-verify-v1', {'verify': 'sceau propre + routes canoniques + théorie'}), "args": {'--output': ('str', None)}, "flags": (),
        "requis": (), "colonne": 'sans_tableau', "ordre": 'sans_objet',
        "nuls": 'aucun'},
 '--capabilities': {"schema": ('tlog-clean-capabilities-v1', {'capabilities': 'carte routes et contrats'}), "args": {'--output': ('str', None)}, "flags": (),
        "requis": (), "colonne": 'sans_tableau', "ordre": 'sans_objet',
        "nuls": 'aucun'},
 '--selftest': {"schema": ('tlog-clean-selftest-v1', {'selftest': 'autotests logiciels seulement'}), "args": {'--output': ('str', None)}, "flags": (),
        "requis": (), "colonne": 'sans_tableau', "ordre": 'sans_objet',
        "nuls": 'aucun'},
 '--theory': {"schema": ('tlog-clean-theory-v1', CLASSES_C1_C8), "args": {'--output': ('str', None)}, "flags": (),
        "requis": (), "colonne": 'sans_tableau', "ordre": 'sans_objet',
        "nuls": 'aucun'},
 '--doctor': {"schema": ('tlog-clean-doctor-v1', {'doctor': 'environnement et version'}), "args": {'--output': ('str', None)}, "flags": (),
        "requis": (), "colonne": 'sans_tableau', "ordre": 'sans_objet',
        "nuls": 'aucun'},
 '--figures': {"schema": ('tlog-clean-figures-v2', {'figures': 'macro multi-JSON opt-in, aucun verdict agrege, statut calibration hors echantillon copie du JSON en sidecar/etiquette ; micro/meso via --figures DIR sur rotation/cascade/ancres/axe/mono, defaut OFF'}), "args": {'--inputs': ('str', None), '--output-dir': ('str', None), '--output': ('str', None)}, "flags": (),
        "requis": ('--inputs', '--output-dir'), "colonne": 'sans_tableau', "ordre": 'sans_objet',
        "nuls": 'aucun'},
}
# Arguments de gouvernance publiés dans le contrat de chaque route
# lisant un tableau : le contrat affiché est le contrat effectif.
for _c in CONTRATS_ROUTES.values():
    if "--input" in _c["args"]:
        for _k, _v in ARGS_GOUVERNANCE.items():
            _c["args"].setdefault(_k, _v)
_ENTREES_PROTEGEES = []


def sha256_fichier():
    """SHA-256 des octets de ce fichier."""
    return hashlib.sha256(
        pathlib.Path(__file__).read_bytes()).hexdigest()


def injecter_gouvernance(out, route, contrat_effectif=None):
    """Version, schéma, SHA et provenance sur chaque sortie route."""
    if not isinstance(out, dict):
        return out
    schema, classes = CONTRATS_ROUTES[route]["schema"]
    out = dict(out)
    out["version_moteur"] = out.get("version")
    out["version"] = VERSION
    out["version_monolithe"] = VERSION
    out["monolithe_sha256"] = sha256_fichier()
    out["schema_id"] = schema
    out["schema_classes"] = classes
    out["calibrations_provenance"] = CALIBRATIONS_PROVENANCE
    if contrat_effectif is not None:
        out["contrat_route_effectif"] = contrat_effectif
    return out


def parser_contrat(route, argv):
    """Parse exact, aucune abréviation.

    Retourne (valeurs, flags, argv_transmis, erreur). Les arguments
    de gouvernance sont retirés avant les routes qui ne les
    connaissent pas ; --order undeclared est injecté aux routes
    qui le connaissent sans déclaration de l'appelant.
    """
    contrat = CONTRATS_ROUTES[route]
    specs = dict(contrat["args"])
    # Arguments de gouvernance natifs seulement pour les moteurs
    # qui les déclarent ; sinon acceptés, enregistrés, retirés
    # avant le moteur. (Le contrat publié les liste partout.)
    natifs = set(specs)
    if route not in ("--ancres", "--qualification"):
        natifs.discard("--order")
    if route not in ("--ancres", "--qualification", "--cascade",
                     "--survie"):
        natifs.discard("--exchangeability")
    # --figures DIR : opt-in figures, enregistré au contrat,
    # jamais transmis au moteur de mesure (défaut OFF).
    natifs.discard("--figures")
    if "--input" in specs:
        for k, v in ARGS_GOUVERNANCE.items():
            specs.setdefault(k, v)
    flags_connus = set(contrat["flags"])
    valeurs = {k: v[1] for k, v in specs.items()}
    flags = set()
    transmis = []
    vus = set()
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            if "help" in vus:
                return valeurs, flags, transmis, \
                    "argument duplique refuse : --help"
            vus.add("help")
            flags.add("--help")
            transmis.append(a)
            i += 1
            continue
        if not a.startswith("--"):
            return valeurs, flags, transmis, \
                "argument positionnel refuse : %r" % (a,)
        nom, eq, val = a.partition("=")
        if nom in vus:
            return valeurs, flags, transmis, \
                "argument duplique refuse : %s" % nom
        vus.add(nom)
        if nom in flags_connus:
            if eq:
                return valeurs, flags, transmis, \
                    "interrupteur sans valeur : %s" % nom
            flags.add(nom)
            transmis.append(a)
            i += 1
            continue
        if nom not in specs:
            return valeurs, flags, transmis, (
                "argument inconnu ou abreviation refusee : %s "
                "(allow_abbrev=False ; arguments exacts du contrat "
                "seulement)" % nom)
        if not eq:
            if i + 1 >= len(argv):
                return valeurs, flags, transmis, \
                    "valeur manquante pour %s" % nom
            val = argv[i + 1]
            if val.startswith("--"):
                return valeurs, flags, transmis, \
                    ("valeur manquante pour %s : %s est un argument, "
                     "pas une valeur" % (nom, val))
            i += 1
        typ = specs[nom][0]
        try:
            valeurs[nom] = int(val) if typ == "int" else \
                float(val) if typ == "float" else val
        except ValueError:
            return valeurs, flags, transmis, \
                "valeur %s illisible pour %s" % (typ, nom)
        if nom in natifs:
            transmis.extend([nom, val])
        i += 1
    if "--help" in flags:
        # Aide : aucun requis, aucune mesure ; les arguments
        # inconnus/dupliqués avant ou après ont déjà refusé.
        return valeurs, flags, transmis, None
    # Domaines bornés dans le contrat, jamais dans les moteurs.
    _bornes = {
        "--n-null": (0, None), "--n-null-rang": (0, None),
        "--n-boot": (0, None), "--window": (1, None),
        "--step": (1, None), "--workers": (1, None),
        "--folds": (2, None), "--cutoff": (0, None),
        "--theiler-samples": (0, None), "--l2": (0.0, None),
        "--target-recall": (0.0, 1.0), "--cost-fn": (0.0, None),
        "--alpha": (0.0, 1.0), "--dt": (0.0, None),
        "--pas-valeur": (0.0, None), "--seed": (0, None),
        "--block-len": (1, None), "--folds": (2, None),
        "--n-perm": (0, None), "--horizon": (0.0, None),
        "--windows": (3, 12),
        "--tau": (0.0, None),
    }
    for _nom, (_lo, _hi) in _bornes.items():
        _v = valeurs.get(_nom)
        if _v is None:
            continue
        if isinstance(_v, float) and not math.isfinite(_v):
            return valeurs, flags, transmis, \
                "valeur non finie refusee pour %s" % _nom
        _exclusif = _nom in ("--target-recall", "--alpha", "--dt",
                             "--pas-valeur", "--cost-fn",
                             "--horizon", "--tau")
        if _v < _lo or (_exclusif and _v == _lo) or \
                (_hi is not None and _v > _hi):
            return valeurs, flags, transmis, \
                "valeur hors domaine pour %s : %r" % (_nom, _v)
    if route == "--hybride" and valeurs.get("--calibration") \
            not in (None, "platt", "isotonique", "aucune"):
        return valeurs, flags, transmis, \
            "--calibration doit valoir platt, isotonique ou aucune"
    for _nom in ("--horizons", "--sous-echantillonnages"):
        _v = valeurs.get(_nom)
        if _v:
            try:
                _parts = [int(x) for x in str(_v).split(",") if x.strip()]
            except ValueError:
                _parts = []
            if not _parts or any(x <= 0 for x in _parts):
                return valeurs, flags, transmis, \
                    "%s : entiers positifs separes par virgules" % _nom
    for requis in contrat["requis"]:
        if valeurs.get(requis) is None:
            return valeurs, flags, transmis, \
                "argument requis absent : %s" % requis
    if valeurs.get("--order") not in (None, "undeclared",
                                      "ordered_time", "unordered"):
        return valeurs, flags, transmis, \
            "--order doit valoir undeclared, ordered_time ou unordered"
    if valeurs.get("--exchangeability") not in (None, "undeclared",
                                                "iid"):
        return valeurs, flags, transmis, \
            "--exchangeability doit valoir undeclared ou iid"
    if valeurs.get("--nulls") is not None:
        try:
            parse_nulls_cascade(valeurs["--nulls"])
        except ValueError as exc:
            return valeurs, flags, transmis, str(exc)
    if route in ("--ancres", "--qualification") \
            and "--order" not in argv and \
            not any(a.startswith("--order=") for a in argv):
        transmis.extend(["--order", "undeclared"])
    return valeurs, flags, transmis, None


def nuls_effectifs(route, valeurs, flags):
    """(n_max_par_type, types) réellement utilisés, défauts inclus."""
    mode = CONTRATS_ROUTES[route]["nuls"]
    if mode == "aucun":
        return 0, []
    if mode == "cassure_interne":
        # Étape 1 : blocs circulaires + permutation simple des
        # résidus (rapportée) ; étape 2 : IAAFT des résidus.
        kinds = ["iaaft", "permutation_blocs",
                 "permutation_simple_residus"]
        n = 99
        if "--no-lien" not in flags:
            kinds.append("permutation_lien")
            n = 200
        return n, kinds
    if mode == "axe_interne":
        kinds = ["permutation_residus"]
        n = 199
        if "--no-lien" not in flags:
            kinds.append("permutation_lien")
            n = 200
        if "--rotations-familles" in flags:
            kinds.append("permutation_rotations")
            n = 200
        return n, kinds
    if mode == "rotation":
        n = int(valeurs["--n-null"])
        return n, (["permutation_rotations_brutes",
                    "permutation_rotations_familles"] if n > 0 else [])
    if mode == "qualification":
        n = int(valeurs["--n-null"])
        return n, (["permutation"] if n > 0 else [])
    if mode == "portes":
        # Nuls déclarés dans le protocole préenregistré externe ;
        # illisible ici = aucun nul de gouvernance, le moteur
        # refuse ensuite nommément.
        try:
            protocole = json.loads(pathlib.Path(
                valeurs["--protocol"]).read_text(encoding="utf-8"))
            n = int(protocole.get("n_null", 39))
            kinds = list(parse_nulls_cascade(
                protocole.get("nulls", "iaaft,blocs,residus")))
            return n, (kinds if n > 0 else [])
        except Exception:
            return 0, []
    if mode == "conditions_tlog":
        # Garde m seulement si le protocole déclare une série.
        try:
            protocole = json.loads(pathlib.Path(
                valeurs["--protocol"]).read_text(encoding="utf-8"))
            cfg = protocole.get("tlog_conditions") or {}
            if (cfg.get("colonnes") or {}).get("serie"):
                return int(cfg.get("n_null_garde_m", 5)), \
                    ["blanc", "iaaft"]
            return 0, []
        except Exception:
            return 0, []
    if mode == "calibration_d":
        # Garde m seulement si le protocole déclare une série.
        try:
            protocole = json.loads(pathlib.Path(
                valeurs["--protocol"]).read_text(encoding="utf-8"))
            cfg = protocole.get("calibration_d") or {}
            if (cfg.get("colonnes") or {}).get("serie"):
                return int(cfg.get("n_null_garde_m", 5)), \
                    ["blanc", "iaaft"]
            return 0, []
        except Exception:
            return 0, []
    if mode == "multi_references":
        try:
            protocole = json.loads(pathlib.Path(
                valeurs["--protocol"]).read_text(encoding="utf-8"))
            cfg = protocole.get("multi_references") or {}
            if (cfg.get("colonnes") or {}).get("serie"):
                return int(cfg.get("n_null_garde_m", 5)), \
                    ["blanc", "iaaft"]
            return 0, []
        except Exception:
            return 0, []
    if mode == "gardes_transversal":
        # Permutation intra-groupe structuree : composition de
        # chaque groupe preservee, pas de permutation brute des
        # lignes, aucun IID exige ; abstention si groupe absent.
        n = int(valeurs["--n-null"])
        return n, (["permutation_etiquettes_intra_groupe"]
                   if n > 0 else [])
    if mode == "survie":
        # Permutation des étiquettes de groupe seulement si
        # demandée ; la route exige alors IID déclaré, refus nommé.
        n = int(valeurs["--n-perm"])
        return n, (["permutation_etiquettes_groupe"]
                   if n > 0 else [])
    if mode == "cascade":
        n = int(valeurs["--n-null"])
        kinds = list(parse_nulls_cascade(valeurs.get("--nulls")))
        return n, (kinds if n > 0 else [])
    if mode in ("ancres_c1_c8", "mono"):
        n = int(valeurs["--n-null"])
        return n, (list(C7_NULLS) + list(C8_NULLS) if n > 0 else [])
    if mode == "hybride":
        return 0, ["bootstrap", "validation_croisee_melangee"]
    if mode == "rang":
        kinds, n = [], 0
        if int(valeurs["--n-null-rang"]) > 0:
            kinds += ["permutation", "iaaft"]
            n = max(n, int(valeurs["--n-null-rang"]))
        if int(valeurs["--n-null"]) > 0:
            kinds += list(C7_NULLS) + list(C8_NULLS)
            n = max(n, int(valeurs["--n-null"]))
        return n, sorted(set(kinds))
    raise AssertionError("mode de nuls sans contrat : %s" % mode)


def colonne_effective(route, valeurs, flags, header):
    """Colonne effective ou refus d'ambiguïté.

    Jamais le contrôle mesuré en silence : sans --column et
    plusieurs colonnes, refus, sauf première colonne index nommée
    (step/index/t/time/temps) avec une seule série.
    """
    mode = CONTRATS_ROUTES[route]["colonne"]
    if mode == "score_declare":
        if valeurs.get("--score") not in header:
            return None, "score inconnu : %r" % (valeurs.get("--score"),)
        return valeurs.get("--score"), None
    if mode == "baseline_traits_declares":
        if valeurs.get("--baseline") not in header:
            return None, "baseline inconnue : %r" % (valeurs.get("--baseline"),)
        return valeurs.get("--baseline"), None
    if mode == "multivarie_declare":
        return (valeurs.get("--columns") or "").split(",")[0].strip() or header[0], None
    if mode == "survie_duree_evenement":
        return valeurs.get("--duree"), None
    if mode == "cellules_declarees":
        return None, None
    if mode in ("sans_tableau", "label_requis",
                "controle_optionnel_lignes_declarees"):
        return valeurs.get("--label") or valeurs.get("--control"), None
    if mode == "controle_requis":
        if valeurs["--control"] not in header:
            return None, "controle inconnu : %r" % (valeurs["--control"],)
        return valeurs["--control"], None
    if mode == "controle_ou_colonne_requis_si_ambigue":
        if valeurs.get("--control") and valeurs.get("--column") and \
                valeurs["--control"] == valeurs["--column"]:
            return None, "colonne et controle identiques refuses"
        if valeurs.get("--control"):
            if valeurs["--control"] not in header:
                return None, "controle inconnu : %r" % valeurs["--control"]
            return valeurs["--control"], None
        if valeurs.get("--column"):
            if valeurs["--column"] not in header:
                return None, "colonne inconnue : %r" % valeurs["--column"]
            return valeurs["--column"], None
        if len(header) == 1:
            return header[0], None
        return None, ("colonne ambigue : declarer --control ou "
                      "--column, aucun defaut devine")
    # requise_si_ambigue
    if "--all-columns" in flags and not valeurs.get("--column"):
        cands = [h for h in header if h != valeurs.get("--control")]
        if cands:
            return cands[0], None
        return None, "aucune colonne hors controle"
    if valeurs.get("--column"):
        if valeurs["--column"] not in header:
            return None, "colonne inconnue : %r" % valeurs["--column"]
        if valeurs.get("--control") == valeurs["--column"]:
            return None, "colonne et controle identiques refuses"
        return valeurs["--column"], None
    if len(header) == 1:
        return header[0], None
    if header[0] in _NOMS_INDEX and len(header) == 2:
        return header[1], None
    return None, ("colonne ambigue : --column requis, la premiere "
                  "colonne (souvent l'axe/controle) n'est jamais "
                  "mesuree en silence")


def refus_contrat(route, raison, output, effectif=None):
    """Refus nommé, code 2, aucune mesure."""
    out = {"statut": "NON_QUALIFIE", "qualifie": False,
           "raison": raison, "route": route, "verdict_regime": None,
           "prediction": "NON_DEMONTREE"}
    emettre(injecter_gouvernance(out, route, effectif), output)
    return 2


def envelopper_contrat(route, fn):
    """Qualification avant mesure, contrat effectif, gouvernance."""
    def wrapped(argv=None):
        argv = list(argv or [])
        valeurs, flags, transmis, erreur = parser_contrat(route, argv)
        output = valeurs.get("--output")
        if erreur:
            # Refus de parse : stdout seulement, jamais le fichier
            # déclaré (règle unique, aucune écriture sans contrat).
            return refus_contrat(route, erreur, None)
        entrees = [valeurs.get("--input"),
                   valeurs.get("--reference-input")]
        sorties = [output, valeurs.get("--telemetry")]
        raison_chemin = _raison_collision_chemins(entrees, sorties)
        if raison_chemin:
            return refus_contrat(route, raison_chemin, None)
        if "--help" in flags:
            return int(fn(argv) or 0)
        n_null, kinds = nuls_effectifs(route, valeurs, flags)
        effectif = {
            "route": route,
            "schema_id": CONTRATS_ROUTES[route]["schema"][0],
            "arguments_effectifs": {k: v for k, v in valeurs.items()},
            "flags": sorted(flags),
            "n_null_effectif_max_par_type": n_null,
            "types_nuls_effectifs": kinds,
            "ordre_declare": valeurs.get("--order", "undeclared"),
            "echangeabilite_declaree":
                valeurs.get("--exchangeability", "undeclared"),
            "allow_abbrev": False,
        }
        path = valeurs.get("--input")
        qualif = None
        if route == "--survie":
            # CSV durée/événement à modalités texte possibles :
            # qualification survie avant mesure dans la route,
            # jamais le chargeur tout-numérique ni compaction.
            effectif["colonne_effective"] = valeurs.get("--duree")
            effectif["qualification"] = "survie_avant_mesure_route"
        if route == "--mixes-locaux":
            # Cellules JSON signes/strates : qualification
            # domaine/calibration/disjonction avant mesure dans
            # la route, jamais le chargeur tout-numérique.
            effectif["colonne_effective"] = None
            effectif["qualification"] = (
                "mixes_locaux_avant_mesure_route")
        if path and route not in ("--survie", "--mixes-locaux"):
            try:
                header, mat = charger_tableau(path)
            except Exception as exc:
                return refus_contrat(
                    route, "%s: %s" % (type(exc).__name__, exc),
                    output, effectif)
            colonne, erreur_col = colonne_effective(
                route, valeurs, flags, list(header))
            if erreur_col:
                return refus_contrat(route, erreur_col, output, effectif)
            effectif["colonne_effective"] = colonne
            # Colonne résolue injectée si la route la connaît et
            # qu'elle n'était pas déclarée (index + une série, ou
            # contrôle lu comme colonne effective).
            if "--column" in CONTRATS_ROUTES[route]["args"] and \
                    not valeurs.get("--column") and colonne:
                transmis.extend(["--column", colonne])
                valeurs["--column"] = colonne
            permute = any(k in NULLS_PERMUTATION_BRUTE
                          for k in kinds)
            if permute and valeurs.get("--exchangeability") != "iid":
                remede = {
                    "--cascade": "--nulls sans permutation "
                                 "(defaut iaaft,blanc,fbm_h05) "
                                 "ou --n-null 0",
                    "--axe": "--no-lien (residus structures seuls)",
                    "--cassure": "--no-lien (blocs/residus/iaaft "
                                 "structures seuls)",
                    "--rang": "--n-null-rang 0 et --n-null 0",
                }.get(route, "--n-null 0")
                return refus_contrat(route, (
                    "nul permutation brute effectif (%s, n=%d) sans "
                    "echangeabilite IID declaree : declarer "
                    "--exchangeability iid si les lignes sont "
                    "echangeables, ou %s"
                    % (", ".join(kinds), n_null, remede)),
                    output, effectif)
            try:
                qualif = qualification(
                    header, mat, column=colonne,
                    order=valeurs.get("--order") or "undeclared",
                    n_null=min(int(n_null), 199),
                    seed=int(valeurs.get("--seed") or 0),
                    exchangeability=valeurs.get("--exchangeability")
                    or "undeclared",
                    null_kinds=kinds if kinds else [])
            except Exception as exc:
                return refus_contrat(
                    route, "%s: %s" % (type(exc).__name__, exc),
                    output, effectif)
            if not qualif.get("qualifie"):
                out = {"statut": "NON_QUALIFIE", "qualifie": False,
                       "qualification": qualif, "route": route,
                       "verdict_regime": None,
                       "prediction": "NON_DEMONTREE"}
                emettre(injecter_gouvernance(out, route, effectif),
                        output)
                return 2
        import contextlib, io
        buf, errbuf = io.StringIO(), io.StringIO()
        _ENTREES_PROTEGEES[:] = [v for v in entrees if v]
        try:
            with contextlib.redirect_stdout(buf), \
                    contextlib.redirect_stderr(errbuf):
                rc = fn(transmis)
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 2
            if code == 0:
                texte = buf.getvalue()
                if texte:
                    sys.stdout.write(texte)
                return 0
            return refus_contrat(
                route, "refus moteur gouverne : %s"
                % (errbuf.getvalue().strip().splitlines()[-1]
                   if errbuf.getvalue().strip() else code),
                output, effectif)
        except Exception as exc:
            return refus_contrat(
                route, "%s: %s" % (type(exc).__name__, exc),
                output, effectif)
        finally:
            _ENTREES_PROTEGEES[:] = []
        texte = buf.getvalue()
        out = None
        if output:
            try:
                out = json.loads(pathlib.Path(output).read_text(
                    encoding="utf-8"))
            except Exception:
                out = None
        elif texte.strip():
            try:
                out = json.loads(texte)
            except Exception:
                out = None
        if isinstance(out, dict):
            if qualif is not None and "qualification" not in out:
                out["qualification_gouvernance"] = qualif
            if effectif["ordre_declare"] == "unordered":
                out["ordre_non_ordonne"] = (
                    "degradation explicite : ordre unordered declare, "
                    "les lectures d'ordre (lag-1, tau, confinement, "
                    "rang causal, seuils le long de l'axe) sont "
                    "descriptives sans ordre declare")
            if effectif["ordre_declare"] == "undeclared" and \
                    CONTRATS_ROUTES[route]["ordre"].startswith(
                        "temporel"):
                out["ordre_non_declare"] = (
                    "degradation explicite : ordre undeclared, les "
                    "lectures temporelles (lag-1, tau, confinement, "
                    "rang causal) sont descriptives sans declaration "
                    "--order ordered_time")
            out = injecter_gouvernance(out, route, effectif)
            emettre(out, output)
            q = out.get("qualification") or {}
            if q.get("qualifie") is False or \
                    out.get("statut") == "NON_QUALIFIE":
                return 2
            return int(rc or 0)
        if texte:
            sys.stdout.write(texte)
        return int(rc or 0)
    return wrapped


def _parse_sortie(argv):
    """--output exact seulement, aucune abréviation."""
    output, i = None, 0
    while i < len(argv):
        a = argv[i]
        if output is not None and (a == "--output"
                                   or a.startswith("--output=")):
            return None, "argument duplique refuse : --output"
        if a == "--output" and i + 1 < len(argv):
            output = argv[i + 1]
            i += 2
        elif a.startswith("--output="):
            output = a.split("=", 1)[1]
            i += 1
        else:
            return None, "argument inconnu ou abreviation refusee : %s" % a
    return output, None


def _raison_collision_chemins(inputs, outputs):
    """Raison de collision entrée/sortie/source, ou None."""
    src = [pathlib.Path(v) for v in inputs if v is not None]
    src.append(pathlib.Path(__file__))
    dst = [pathlib.Path(v) for v in outputs if v is not None]
    def alias(a, b):
        try:
            return a.resolve() == b.resolve() or (
                a.exists() and b.exists() and os.path.samefile(a, b))
        except (OSError, RuntimeError):
            return True
    for i, v in enumerate(dst):
        if v.is_symlink() or (v.exists() and not v.is_file()):
            return "Sortie symbolique ou non-fichier refusée : " + str(v)
        if any(alias(v, q) for q in src + dst[:i]):
            return ("Entrées et sorties distinctes requises "
                    "(liens physiques inclus) : " + str(v))
    return None


def proteger_chemins(parser, inputs, outputs):
    """Refuse collisions between inputs, outputs and this source (incl. hardlinks).

    Declared output paths may overwrite an unrelated ordinary output file;
    aliases to inputs/other outputs, directories and symbolic output links
    are refused. This is a path safety guard, not concurrency isolation.
    """

    def fail(message):
        if parser is None:
            raise ValueError(message)
        parser.error(message)

    try:
        src = [pathlib.Path(v) for v in inputs if v is not None]
        src.append(pathlib.Path(__file__))
        dst = [pathlib.Path(v) for v in outputs if v is not None]

        def alias(a, b):
            return a.resolve() == b.resolve() or (
                a.exists() and b.exists() and os.path.samefile(a, b)
            )

        for i, v in enumerate(dst):
            if v.is_symlink() or (v.exists() and not v.is_file()):
                fail("Sortie symbolique ou non-fichier refusée : " + str(v))
            if any(alias(v, q) for q in src + dst[:i]):
                fail(
                    "Entrées et sorties distinctes requises (liens physiques inclus) : "
                    + str(v)
                )
    except (OSError, RuntimeError, ValueError) as e:
        fail("Impossible de qualifier les chemins : " + str(e))


def emettre(o, output=None):
    """Émet JSON propre, stdout ou fichier protégé."""
    if output is not None:
        proteger_chemins(
            argparse.ArgumentParser(add_help=False),
            list(_ENTREES_PROTEGEES), [output]
        )
    if isinstance(o, (bytes, bytearray)):
        if output:
            pathlib.Path(output).write_bytes(o)
        else:
            sys.stdout.buffer.write(o)
    else:
        t = (
            json.dumps(
                nettoyer_json(o), ensure_ascii=False, indent=2, allow_nan=False
            )
            + "\n"
        )
        if output:
            pathlib.Path(output).write_text(t, encoding="utf-8")
        else:
            print(t, end="")


def garde_dev_held_identiques(dev_path, held_path):
    """Refuse DEV/HELD identiques ; distinct ne prouve pas indépendance."""
    a, b = pathlib.Path(dev_path), pathlib.Path(held_path)
    meme = False
    try:
        meme = a.samefile(b)
    except OSError:
        meme = False
    ha = hashlib.sha256(a.read_bytes()).hexdigest()
    hb = hashlib.sha256(b.read_bytes()).hexdigest()
    if meme or ha == hb:
        raise ValueError(
            "DEV et HELD identiques : séparation des fichiers requise")
    return {"dev_sha256": ha, "held_sha256": hb,
            "independence": "NOT_ESTABLISHED_BY_DISTINCT_FILES"}

def gouvernance_autotest():
    """Anti-décalage contrat/parseur/défauts/nulls, toutes routes.

    Lit les add_argument de ce fichier même (AST) et les compare au
    contrat publié : un décalage futur fait échouer --selftest.
    Aucun verdict scientifique, logiciel seulement.
    """
    import ast as _ast
    src = pathlib.Path(__file__).read_text(encoding="utf-8")
    natifs = {}
    for node in _ast.parse(src).body:
        if not (isinstance(node, _ast.FunctionDef)
                and node.name.startswith("route_")):
            continue
        args = {}
        for sub in _ast.walk(node):
            if not (isinstance(sub, _ast.Call)
                    and isinstance(sub.func, _ast.Attribute)
                    and sub.func.attr == "add_argument"
                    and sub.args
                    and isinstance(sub.args[0], _ast.Constant)):
                continue
            info = {"default": None, "flag": False,
                    "required": False, "type": "str"}
            for kw in sub.keywords:
                if kw.arg == "default":
                    try:
                        info["default"] = _ast.literal_eval(kw.value)
                    except Exception:
                        info["default"] = "<non-litteral>"
                elif kw.arg == "action" and isinstance(
                        kw.value, _ast.Constant):
                    info["flag"] = kw.value.value == "store_true"
                elif kw.arg == "required" and isinstance(
                        kw.value, _ast.Constant):
                    info["required"] = bool(kw.value.value)
                elif kw.arg == "type" and isinstance(
                        kw.value, _ast.Name):
                    info["type"] = kw.value.id
            args[sub.args[0].value] = info
        natifs[node.name] = args
    route_fn = {
        "--qualification": "route_qualification",
        "--ancres": "route_ancres", "--rang": "route_rang",
        "--axe": "route_axe", "--rotation": "route_rotation",
        "--cascade": "route_cascade", "--mono": "route_mono",
        "--evaluate-gates": "route_evaluate_gates",
        "--tlog-conditions": "route_tlog_conditions",
        "--cassure": "route_cassure",
        "--aiguillage": "route_aiguillage",
        "--hybride": "route_hybride_moteur",
        "--protocole": "route_protocole",
        "--figures": "route_figures",
        "--survie": "route_survie",
        "--calibration-d": "route_calibration_d",
        "--multi-references": "route_multi_references",
        "--direction-rang": "route_direction_rang",
        "--evaluation-gardee": "route_evaluation_gardee",
        "--apport-structure": "route_apport_structure"}
    zone_args = {"--pas-valeur", "--pas-unite", "--pas-provenance",
                 "--sous-echantillonnages", "--figures"}
    ecarts = []
    for route, contrat in CONTRATS_ROUTES.items():
        fn = route_fn.get(route)
        if fn is None:
            continue
        nargs = natifs.get(fn, {})
        for nom, info in nargs.items():
            if nom not in contrat["args"] \
                    and nom not in contrat["flags"]:
                ecarts.append("%s natif hors contrat %s" % (route, nom))
            elif info["flag"] != (nom in contrat["flags"]):
                ecarts.append("%s flag %s" % (route, nom))
            elif not info["flag"]:
                typ, defaut = contrat["args"][nom]
                if typ != info["type"] or defaut != info["default"]:
                    ecarts.append("%s defaut/type %s" % (route, nom))
            if info["required"] and nom not in contrat["requis"]:
                ecarts.append("%s requis %s" % (route, nom))
        for nom in contrat["args"]:
            if nom not in nargs and nom not in zone_args \
                    and nom not in ARGS_GOUVERNANCE:
                ecarts.append("%s contrat sans natif %s" % (route, nom))
        for nom in contrat["flags"]:
            if nom not in nargs:
                ecarts.append("%s flag sans natif %s" % (route, nom))

    def valeurs_defaut(route, **surcharge):
        v = {k: d for k, (_t, d) in CONTRATS_ROUTES[route]["args"].items()}
        for k, d in ARGS_GOUVERNANCE.items():
            v.setdefault(k, d[1])
        v.update(surcharge)
        return v

    def brut(route, flags=(), **surcharge):
        _n, kinds = nuls_effectifs(
            route, valeurs_defaut(route, **surcharge), set(flags))
        return kinds, any(k in NULLS_PERMUTATION_BRUTE for k in kinds)

    kinds_cascade, brut_cascade = brut("--cascade")
    _k, brut_cascade_perm = brut(
        "--cascade", **{"--nulls": "permutation"})
    _k, brut_axe_nolien = brut("--axe", flags=("--no-lien",))
    _k, brut_cassure_nolien = brut("--cassure", flags=("--no-lien",))
    kinds_cassure, _b = brut("--cassure", flags=("--no-lien",))
    _v, _f, transmis_cascade, err_cascade = parser_contrat(
        "--cascade", ["--input", "x.csv", "--control", "c",
                      "--exchangeability", "iid",
                      "--nulls", "blocs,residus"])
    _v, _f, transmis_axe, err_axe = parser_contrat(
        "--axe", ["--input", "x.csv", "--control", "c",
                  "--exchangeability", "iid"])
    erreurs = [parser_contrat("--cascade", argv)[3] for argv in (
        ["--input", "x.csv", "--inp", "y"],
        ["--input", "x.csv", "--input", "y.csv"],
        ["--input", "x.csv", "--seed", "-1"],
        ["--input", "x.csv", "--block-len", "0"],
        ["--input", "x.csv", "--nulls", "inconnu"],
        ["--input", "x.csv", "--exchangeability", "parfois"])]
    tests = {
        "contrats_sans_decalage_parseur": not ecarts,
        "cascade_defaut_sans_permutation_brute": (
            kinds_cascade == ["iaaft", "blanc", "fbm_h05"]
            and not brut_cascade),
        "cascade_permutation_explicite_brute": brut_cascade_perm,
        "axe_cassure_no_lien_structures_sans_iid": (
            not brut_axe_nolien and not brut_cassure_nolien
            and "permutation_simple_residus" in kinds_cassure),
        "routes_permutation_brute_nommes": (
            brut("--axe")[1] and brut("--cassure")[1]
            and brut("--rotation")[1] and brut("--rang")[1]
            and brut("--ancres", **{"--n-null": 2})[1]
            and brut("--mono", **{"--n-null": 2})[1]
            and brut("--qualification", **{"--n-null": 2})[1]
            and not brut("--ancres")[1]
            and not brut("--aiguillage")[1]),
        "transmission_gouvernance": (
            err_cascade is None and err_axe is None
            and "--exchangeability" in transmis_cascade
            and "--nulls" in transmis_cascade
            and "--exchangeability" not in transmis_axe),
        "refus_parse_exact": all(erreurs),
        "aide_sans_requis": parser_contrat(
            "--cascade", ["--help"])[3] is None,
        "calibration_portes_chemin": parser_contrat(
            "--evaluate-gates",
            ["--input", "x.csv", "--protocol", "p.json",
             "--calibration", "cal.json"])[3] is None,
        "survie_permutation_nommee": (
            brut("--survie", **{"--n-perm": 99})[0]
            == ["permutation_etiquettes_groupe"]
            and not brut("--survie")[0]),
        "capabilities_contrats_complets": (
            sorted(capacites()["contrats_routes"])
            == sorted(CONTRATS_ROUTES)),
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests, "ecarts": ecarts,
            "scope": "gouvernance_logiciel_seulement"}
