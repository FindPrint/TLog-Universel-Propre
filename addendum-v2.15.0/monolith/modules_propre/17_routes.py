# Routes canoniques et gouvernance de sortie.
# Routes canoniques par métier. Une porte par tâche, aucun alias :
# les noms anciens sont documentés comme correspondance d'archive,
# ils ne sont pas des commandes de ce fichier.
ROUTES_PAR_METIER = {
    "lecture": {
        "--qualification": "qualification unique avant mesure, "
                           "pas d'échantillonnage déclaré",
        "--ancres": "classes C1-C8, champs et rangs, théorie embarquée",
        "--rang": "score de rang 0-100 par classe, jamais alarme",
    },
    "seuils": {
        "--axe": "trois verdicts lien/cassure/régime le long d'un axe, "
                 "zone d'instabilité multi-fenêtres, jamais point seul",
        "--rotation": "rotations brutes + familles + cascades mono, "
                      "zone d'instabilité multi-fenêtres, "
                      "jamais point seul",
        "--cascade": "cascade 5 seuils, bootstrap, walk-forward, CSD, "
                     "rangs C7/C8 du seuil central contre nulls "
                     "sélectionnés (--nulls, défaut sûr "
                     "iaaft,blanc,fbm_h05 sans permutation ; "
                     "permutation seulement --exchangeability iid ; "
                     "blocs/residus sans iid), zone d'instabilité "
                     "multi-fenêtres, jamais point seul",
        "--mono": "une colonne à la fois, cascade individuelle, "
                  "zone d'instabilité multi-fenêtres, jamais point seul",
        "--cassure": "cassure deux étages contre tendance lisse",
        "--aiguillage": "bruité scan / lisse pics familles / "
                        "abstention, zone multi-fenêtres, "
                        "lecture multi-pas",
    },
    "nulls": {
        "--ancres": "C7 nulls simples, C8 IAAFT seul si --n-null > 0",
        "--rang": "rang contre référence, C7/C8 par classe",
        "--cascade": "rangs C7 (blanc/fbm_h05/blocs/residus/"
                     "permutation iid) et C8 (iaaft seul) du seuil "
                     "central et du score maxsep contre flux nulls",
    },
    "portes_opt_in": {
        "--evaluate-gates": "portes verdict/prédiction opt-in : "
                            "protocole préenregistré JSON, "
                            "calibration externe, candidat "
                            "saturation/transition/surge ou "
                            "abstention, prédiction évaluée "
                            "hors échantillon ou NON_DEMONTREE",
    },
    "conditions_tlog_opt_in": {
        "--tlog-conditions": "T_log sous conditions déclarées : "
                             "opérateur/interaction, axe dimension "
                             "d'espace, multi-échelles b, référence "
                             "du mécanisme ou calibration externe "
                             "jeu A/jeu B, garde m si série "
                             "déclarée, refus si conditions "
                             "absentes et pas de calibration, "
                             "jamais de référence figée, statut "
                             "gradué hors échantillon si "
                             "calibration externe",
    },
    "figures_opt_in": {
        "--figures": "macro multi-JSON (--inputs a.json,b.json "
                     "--output-dir DIR), aucun verdict agrégé ; "
                     "--figures DIR opt-in défaut OFF sur "
                     "--rotation/--cascade/--ancres/--axe/--mono "
                     "écrit micro+méso PNG + sidecar SHA depuis "
                     "le JSON mesuré, sorties inchangées sans flag",
    },
    "survie_opt_in": {
        "--survie": "duree/evenement opt-in : censure a droite "
                    "explicite, qualification avant mesure, "
                    "Kaplan-Meier, log-rank, Cox propre numpy, "
                    "baselines KM global/exponentielle, "
                    "concordance et Brier IPCW hors echantillon, "
                    "non certifie, jamais diagnostic, "
                    "prediction NON_DEMONTREE",
    },
    "calibration_d_opt_in": {
        "--calibration-d": "calibration auto de D opt-in "
                           "explicite (--enable-calibration-d) : "
                           "formule sœur de T_log, découpage "
                           "temporel/blocs déclaré au protocole "
                           "préenregistré, apprend R et s sur le "
                           "bloc A, évalue sur B jamais vu et "
                           "inverse D par trajectoire, refus de "
                           "fuite, domaine de validité nommé, "
                           "jamais de référence figée, statut "
                           "gradué validée/fragile/non validée "
                           "hors échantillon (seuils gelés B)",
    },
    "multi_references_opt_in": {
        "--multi-references": "calibration séparée deux "
                              "références opt-in explicite "
                              "(--enable-multi-references) : "
                              "flot couplé deux observables, "
                              "dc1/dc2 apprises séparément sur "
                              "le bloc A déclaré, évaluées sur "
                              "B jamais vu, refus non "
                              "identifiable nommé, statut "
                              "gradué validée/fragile/non "
                              "validée hors échantillon",
    },
    "direction_rang_opt_in": {
        "--direction-rang": "direction du rang effectif "
                            "opt-in explicite "
                            "(--enable-direction-rang) : "
                            "d_erank/d_pr deux familles "
                            "séparées jamais moyennées, "
                            "descriptif seulement, jamais "
                            "verdict régime",
    },
    "gardes_transversal_opt_in": {
        "--evaluation-gardee": "evaluation gardee opt-in "
                            "explicite "
                            "(--enable-evaluation-gardee) : "
                            "baseline simple declaree "
                            "obligatoire, gain hors "
                            "echantillon score jamais seul, "
                            "qualification groupe avant "
                            "mesure, nul intra-groupe ou "
                            "abstention nommee, jamais "
                            "verdict ; rotation : axe bord "
                            "jamais primaire, politique "
                            "abstention ou suivant declare",
    },
    "apport_structure_opt_in": {
        "--apport-structure": "apport de structure opt-in "
                              "explicite "
                              "(--enable-apport-structure) : "
                              "baseline simple déclarée "
                              "obligatoire, traits déclarés, "
                              "confondants déclarés ou aucun "
                              "confondu connu explicite, "
                              "résidu appris en calibration "
                              "seulement, gains sans/avec "
                              "côte à côte, groupe "
                              "obligatoire, fuite refusée, "
                              "jamais verdict",
    },
    "mixes_locaux_opt_in": {
        "--mixes-locaux": "mixes locaux opt-in explicite "
                          "(--enable-mixes-locaux) : "
                          "domaine nommé et calibration "
                          "disjointe obligatoires, claims "
                          "reproduction gain non garanti / "
                          "conditionnement gain exigé "
                          "séparés, refus sans "
                          "calibration, jamais verdict",
    },
    "hybride_explicite": {
        "--hybride": "supervisé seulement avec --enable-hybride, "
                     "non certifié, jamais diagnostic",
    },
    "gouvernance": {
        "--protocole": "gabarit événement défini avant lecture",
        "--verify": "sceau propre, routes canoniques, théorie",
        "--capabilities": "carte des routes par métier",
        "--selftest": "autotests logiciels seulement",
        "--theory": "théorie C1-C8 embarquée verbatim",
        "--doctor": "environnement et version",
    },
}
ROUTES_CANONIQUES = sorted(
    {r for groupe in ROUTES_PAR_METIER.values() for r in groupe})
# Correspondance documentée vers l'archive, pas des commandes ici.
CORRESPONDANCE_ARCHIVE = {
    "--private-qualification": "--qualification",
    "--private-ancres-c1c8": "--ancres",
    "--private-rang": "--rang",
    "--private-next": "--axe",
    "--private-v62": "--cascade",
    "--private-mono-feature": "--mono",
    "--private-cassure-v4": "--cassure",
    "--private-aiguillage": "--aiguillage",
    "--private-hybride": "--hybride",
    "--private-protocole-evenement": "--protocole",
    "--private-verify": "--verify",
}
COMMANDES_EXCLUES_ARCHIVE = [
    "--private-ancres (legacy C1-C5)", "--private-ancres-c1c7",
    "--private-ancres-calibrees", "--private-c5 (dans --ancres)",
    "--private-cassure-v3", "--private-f3-scores",
    "--private-garde-m (dans --mono/--ancres)", "--verify-legacy",
    "--f3", "--blackbox", "--loupe", "--multiaxis",
    "--periodic-exploratory", "--s55-axis", "--s55-spectrum",
    "--s57-multiflux", "--qualified-battery", "--qualified-growth",
    "--prospective", "--mode voie1/voie2/nuage/axe natif",
]

FONCTIONS_ROUTES = {
    "--qualification": route_qualification,
    "--ancres": route_ancres,
    "--rang": route_rang,
    "--axe": route_axe,
    "--rotation": route_rotation,
    "--cascade": route_cascade,
    "--mono": route_mono,
    "--cassure": route_cassure,
    "--aiguillage": route_aiguillage,
    "--hybride": route_hybride,
    "--protocole": route_protocole,
    "--evaluate-gates": route_evaluate_gates,
    "--tlog-conditions": route_tlog_conditions,
    "--figures": route_figures,
    "--survie": route_survie,
    "--calibration-d": route_calibration_d,
    "--multi-references": route_multi_references,
    "--direction-rang": route_direction_rang,
    "--evaluation-gardee": route_evaluation_gardee,
    "--apport-structure": route_apport_structure,
    "--mixes-locaux": route_mixes_locaux,
}
# Contrat d'abord, zone/pas ensuite : qualification avant mesure,
# puis zone d'instabilité et pas déclaré sur les routes concernées.
ROUTES = {}
for _route, _fn in FONCTIONS_ROUTES.items():
    _enveloppee = envelopper_contrat(_route, _fn)
    if _route in ZONE_PAS_ROUTES_PAS:
        _enveloppee = _zone_pas_envelopper_route(_route, _enveloppee)
    if _route in FIGURES_ROUTES:
        _enveloppee = figures_envelopper_route(_route, _enveloppee)
    ROUTES[_route] = _enveloppee

AUTOTESTS = {
    "rotation": rotation_autotest,
    "qualification": qualification_autotest,
    "ancres_c1_c8": ancres_c1_c8_autotest,
    "rang": rang_autotest,
    "axe": axe_autotest,
    "cascade": cascade_autotest,
    "mono": mono_autotest,
    "cassure": cassure_autotest,
    "aiguillage": aiguillage_autotest,
    "hybride": hybride_autotest,
    "anti_bord": anti_bord_autotest,
    "garde_m": garde_m_autotest,
    "zone_pas": zone_pas_autotest,
    "exact4_temoin_dormant": exact4_temoin_autotest,
    "gouvernance_anti_decalage": gouvernance_autotest,
    "portes": portes_autotest,
    "figures": figures_autotest,
    "conditions_tlog": conditions_tlog_autotest,
    "survie": survie_autotest,
    "calibration_d": calibration_d_autotest,
    "multi_references": multi_references_autotest,
    "direction_rang": direction_rang_autotest,
    "gardes_transversal": gardes_transversal_autotest,
    "apport_structure": apport_structure_autotest,
    "mixes_locaux": mixes_locaux_autotest,
}


def verifier():
    """Sceau, routes canoniques, contrats, théorie embarquée."""
    import re
    here = pathlib.Path(__file__).read_bytes()
    m = re.search(rb"(?m)^SCEAU_SHA256 = '([0-9a-f]{64})'$", here)
    seal_ok = False
    if m:
        a, b = m.span(1)
        got = hashlib.sha256(here[:a] + b"0" * 64 + here[b:]).hexdigest()
        seal_ok = got == m.group(1).decode() == SCEAU_SHA256
    routes_ok = sorted(ROUTES_CANONIQUES) == sorted(
        list(FONCTIONS_ROUTES) + ["--verify", "--capabilities",
                                  "--selftest", "--theory",
                                  "--doctor"])
    contrats_ok = sorted(CONTRATS_ROUTES) == sorted(ROUTES_CANONIQUES)
    theorie_ok = hashlib.sha256(
        THEORIE_C1_C8.encode("utf-8")).hexdigest() == THEORIE_C1_C8_SHA256
    zone_ok = all(r in ROUTES for r in ZONE_PAS_ROUTES_PAS)
    survie_ok = ("--survie" in ROUTES
                 and "--survie" in CONTRATS_ROUTES)
    calibration_d_ok = ("--calibration-d" in ROUTES
                        and "--calibration-d" in CONTRATS_ROUTES)
    multi_references_ok = ("--multi-references" in ROUTES
                           and "--multi-references"
                           in CONTRATS_ROUTES)
    gardes_ok = ("--evaluation-gardee" in ROUTES
                 and "--evaluation-gardee" in CONTRATS_ROUTES
                 and "--politique-primaire" in
                 CONTRATS_ROUTES["--rotation"]["args"])
    apport_ok = ("--apport-structure" in ROUTES
                 and "--apport-structure"
                 in CONTRATS_ROUTES)
    mixes_ok = ("--mixes-locaux" in ROUTES
                and "--mixes-locaux" in CONTRATS_ROUTES)
    direction_rang_ok = ("--direction-rang" in ROUTES
                         and "--direction-rang"
                         in CONTRATS_ROUTES)
    figures_ok = ("--figures" in ROUTES and all(
        "--figures" in CONTRATS_ROUTES[r]["args"]
        for r in FIGURES_ROUTES))
    ok = bool(seal_ok and routes_ok and contrats_ok and theorie_ok
              and zone_ok and figures_ok and survie_ok
              and calibration_d_ok and multi_references_ok
              and direction_rang_ok and gardes_ok
              and apport_ok and mixes_ok)
    return {
        "version": VERSION, "schema_id": SCHEMA_ID,
        "monolithe_sha256": hashlib.sha256(here).hexdigest(),
        "seal_verified": seal_ok,
        "routes_canoniques": ROUTES_CANONIQUES,
        "aucune_commande_dormante": routes_ok,
        "contrats_exhaustifs": contrats_ok,
        "theorie_c1_c8_verifiee": theorie_ok,
        "theorie_sha256": THEORIE_C1_C8_SHA256,
        "modules_presents": list(MODULES_PRESENTS),
        "archive_intacte_nommee": (
            "TLog_Private_Next_Monolith.py, version "
            "3.13.0-private-gouvernance-section37, SHA-256 "
            "a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5"
            "b02b2f"),
        "verdict": "PROPRE_VERIFIE" if ok else "NON_VERIFIE",
        "scope": "intégrité des octets et registre des routes, "
                 "pas authenticité ni science",
        "verdict_regime": None, "prediction": "NON_DEMONTREE",
        "zone_pas_present": zone_ok,
        "figures_opt_in_present": figures_ok,
        "survie_opt_in_present": survie_ok,
        "calibration_d_opt_in_present": calibration_d_ok,
        "multi_references_opt_in_present": multi_references_ok,
        "direction_rang_opt_in_present": direction_rang_ok,
    }


def capacites():
    """Carte des routes, contrats, calibrations, zone et pas."""
    return {
        "version": VERSION, "schema_id": SCHEMA_ID,
        "monolithe_sha256": sha256_fichier(),
        "routes_par_metier": ROUTES_PAR_METIER,
        "routes_canoniques": ROUTES_CANONIQUES,
        "contrats_routes": {
            r: {"schema_id": c["schema"][0],
                "schema_classes": c["schema"][1],
                "ordre": c["ordre"], "nuls": c["nuls"],
                "arguments": sorted(c["args"]),
                "flags": list(c["flags"])}
            for r, c in sorted(CONTRATS_ROUTES.items())},
        "allow_abbrev": False, "ordre_defaut": "undeclared",
        "correspondance_archive_documentee_pas_commandes":
            CORRESPONDANCE_ARCHIVE,
        "commandes_exclues_nommes_dans_archive":
            COMMANDES_EXCLUES_ARCHIVE,
        "hybride": "option explicite --enable-hybride seulement, "
                   "non certifié, jamais diagnostic",
        "classes": CLASSES_C1_C8,
        "theorie_sha256": THEORIE_C1_C8_SHA256,
        "calibrations_provenance": CALIBRATIONS_PROVENANCE,
        "portes_evaluate_gates": {
            "opt_in": True,
            "protocole": "JSON préenregistré requis, domaine "
                         "nommé par l'appelant, haché",
            "calibration": "externe optionnelle, provenance et "
                           "domaine de validité requis",
            "verdict_candidat": ["saturation", "transition",
                                 "surge", "abstention"],
            "rejet": "nuls sans IID, correction Holm/BH, accord "
                     "multi-ancres sans moyenne, stabilité "
                     "m/bloc/échelles",
            "prediction": ["NON_DEMONTREE", "ECHEC_BASELINE",
                           "EVALUEE_SUPERIEURE_HORS_ECHANTILLON"],
            "defaut_routes_prudentes": "inchangé, verdict None"},
        "conditions_tlog_opt_in": {
            "opt_in": True,
            "conditions": "opérateur/interaction déclaré avec "
                          "provenance, axe dimension d'espace, "
                          "multi-échelles b, observable, "
                          "protocole préenregistré, domaine nommé",
            "reference": "mécanisme déclaré (puissance p : "
                         "R=2p/(p-2), s=(p-2)/2) ou calibration "
                         "externe apprise jeu A, testée jeu B, "
                         "SHA distincts requis",
            "refus": "REFUSE_CONDITIONS_ABSENTES si conditions "
                     "incomplètes et calibration absente/invalide",
            "garde_m": "série déclarée : garde m obligatoire ; "
                       "sinon non applicable nommée",
            "garde_fous": "s libre plancher, R libre contre "
                          "référence, RMSE contre pentes libres "
                          "par D (leurres sans référence rejetés)",
            "statut_gradue_hors_echantillon": (
                "calibration externe seulement : "
                "CALIBREE_VALIDEE_HORS_ECHANTILLON / "
                "CALIBREE_FRAGILE / NON_VALIDEE, seuils gelés B "
                "(R2 test, réduction MAE vs nul/référence, "
                "largeurs IC95 bootstrap, zéro fuite) ; "
                "mécanisme déclaré = NON_VALIDEE nommé"),
            "defaut_routes_prudentes": "inchangé, verdict None"},
        "figures_opt_in": {
            "defaut": "OFF, sorties existantes inchangées sans flag",
            "micro_meso": "--figures DIR sur --rotation/--cascade/"
                          "--ancres/--axe/--mono : micro+méso PNG "
                          "+ sidecar figures_<route>_<entree>.json avec "
                          "SHA du JSON source",
            "macro": "route --figures --inputs a.json,b.json "
                     "--output-dir DIR : macro.png + sidecar, "
                     "aucun verdict agrégé",
            "source": "seuils/zones/scores/ancres/étiquette du "
                      "JSON mesuré seulement, aucune valeur "
                      "recalculée ; courbes micro = CSV d'entrée",
            "regles": "zone ombrée, point pointillés si non "
                      "rapportable, score sur chaque barre méso, "
                      "ancres source nommée, C7/C8 absents "
                      "affichés absents, masqué anti-bord jamais "
                      "tracé ni chiffré, candidat seulement si "
                      "verdict_regime issu des portes",
            "matplotlib_absent": "échec nommé REFUS_FIGURES, "
                                 "JSON quand même produit, "
                                 "aucun traceback"},
        "survie_opt_in": {
            "opt_in": True,
            "entrees": "--input --duree --evenement declares, "
                       "--groupe/--id/--covariables optionnels, "
                       "groupe dans Cox seulement "
                       "--groupe-dans-cox explicite",
            "censure": "a droite explicite (evenement 0), "
                       "hypothese independance declaree non "
                       "verifiable, hors perimetre nommes",
            "qualification": "avant mesure dans la route : "
                             "doublons id, non-finis, durees "
                             "negatives, evenement hors {0,1}, "
                             "covariable constante, ligne vide "
                             "jamais compactee refuses",
            "mesures": "Kaplan-Meier, log-rank asymptotique et "
                       "permutation si IID declare, Cox propre "
                       "numpy Efron/Breslow/Schoenfeld, "
                       "baselines KM global et exponentielle",
            "hors_echantillon": "plis stratifies evenement, "
                                "concordance Harrell, Brier "
                                "IPCW modele vs baselines",
            "anti_bord": "petits groupes et evenements par "
                         "parametre en abstention nommee, aucune "
                         "extrapolation hors support",
            "verdict": "descriptif non certifie, jamais "
                       "diagnostic, verdict_regime null, "
                       "prediction NON_DEMONTREE toujours ici"},
        "calibration_d_opt_in": {
            "opt_in": True,
            "explicite": "--enable-calibration-d requis, jamais "
                         "automatique sans déclaration",
            "formule": "T_log(D,b)=s(D-R)ln b ; calibration "
                       "inverse sur A ln u=c+alpha ln b+beta D "
                       "ln b, s=-beta, R=alpha/s ; inversion "
                       "B D_estime=R_A-pente/s_A",
            "decoupage": "temporel ou blocs déclaré au "
                         "protocole préenregistré, blocs A/B "
                         "explicites, embargo optionnel ; le "
                         "code fait le découpage, il ne choisit "
                         "ni blocs, ni domaine, ni seuils",
            "refus_fuite": "blocs recouvrants, lignes non "
                           "assignées ou identiques A/B, "
                           "contenu A=B, temporel inversé, "
                           "embargo violé, conditions partagées "
                           "non autorisées, réponse fournie",
            "identifiabilite": "plancher |s| contrôlé sur A "
                               "et sur B libre",
            "domaine_validite": "domaine nommé, découpage, "
                                "plages D/b de A, SHA "
                                "canoniques A/B distincts ; "
                                "transfert non démontré",
            "statut_gradue_hors_echantillon": (
                "CALIBREE_VALIDEE_HORS_ECHANTILLON / "
                "CALIBREE_FRAGILE / NON_VALIDEE, seuils gelés B "
                "non surchargeables : R2 test ln u et D, mae_D, "
                "réduction MAE vs nul et vs référence, "
                "largeurs IC95 bootstrap R (grappes A) et "
                "mae_D, zéro fuite ; fuite/refus = NON_VALIDEE ; "
                "ni loi, ni référence 4, ni régime, ni "
                "prédiction"),
            "defaut_routes_prudentes": "inchangé, verdict None"},
        "multi_references_opt_in": {
            "opt_in": True,
            "explicite": "--enable-multi-references requis, "
                         "jamais automatique sans déclaration",
            "formule": "d ln u/dl=s1(dc1-D)-a*u-b*v ; "
                       "d ln v/dl=s2(dc2-D)-c*v-d*u ; l=ln b",
            "decoupage": "temporel ou blocs déclaré au "
                         "protocole préenregistré, blocs A/B "
                         "explicites ; dc1/dc2 apprises sur A, "
                         "évaluées sur B jamais vu, ancres "
                         "initiales exclues des métriques",
            "refus_non_identifiable": "observable "
                                      "identiquement nulle, "
                                      "axe D/échelles "
                                      "insuffisants, pente "
                                      "sous plancher, IC95 dc "
                                      "trop larges, jacobienne "
                                      "quasi singulière : dc "
                                      "null, jamais inventées",
            "statut_gradue_hors_echantillon": (
                "CALIBREE_VALIDEE_HORS_ECHANTILLON / "
                "CALIBREE_FRAGILE / NON_VALIDEE, seuils gelés "
                "2026-12-28 non surchargeables (MAE log test, "
                "R2 log, réduction vs persistance, largeurs "
                "IC95 dc, zéro fuite) ; ni loi, ni référence "
                "4, ni régime, ni prédiction"),
            "defaut_routes_prudentes": "inchangé, verdict None"},
        "direction_rang_opt_in": {
            "opt_in": True,
            "explicite": "--enable-direction-rang requis, "
                         "jamais automatique sans déclaration",
            "familles": "d_erank et d_pr séparées, un vote "
                        "chacune, jamais moyennées",
            "lecture": "delta dernier tiers moins premier "
                       "tiers de fenêtres, bande neutre 0.15, "
                       "descriptif seulement",
            "provenance": "candidate V4.8.0 testée 2026-12-29 "
                          "protocole gelé, signe tenu "
                          "systèmes réservés forts ; réel et "
                          "transfert non démontrés",
            "defaut_routes_prudentes": "inchangé, verdict None"},
        "cascade_nulls": {
            "nulls_autorises": list(NULLS_CASCADE_AUTORISES),
            "alias": dict(NULLS_CASCADE_ALIAS),
            "defaut_sur_sans_permutation":
                list(NULLS_CASCADE_DEFAUT),
            "permutation": "explicite seulement avec "
                           "--exchangeability iid déclaré",
            "blocs": "permutation circulaire par blocs, longueur "
                     "--block-len ou max(5, round(n^(1/3)))",
            "residus": "tendance lisse spline df4 + résidus "
                       "permutés conjointement",
            "classes": "iaaft=C8, autres=C7, jamais moyennés",
            "anti_bord": "seuil central au bord : rangs masqués "
                         "sauf --descriptive-bord étiqueté"},
        "verdict_regime": None, "prediction": "NON_DEMONTREE",
        "note": ("aucune commande dormante ; référence 4, T_log et "
                 "prédiction non démontrés"),
        "zone_instabilite_et_pas": {
            "routes_zone": list(ZONE_PAS_ROUTES_SEUILS),
            "routes_pas": list(ZONE_PAS_ROUTES_PAS),
            "fenetres_declarees": {
                "tailles_frac": list(ZONE_PAS_TAILLES_FENETRES),
                "departs_pas_frac": 0.10, "n_fenetres": 22},
            "plancher_largeur_pts": ZONE_PAS_PLANCHER_LARGEUR_PTS,
            "plancher_provenance": (
                "calibration synthétique dev23, graines distinctes de "
                "la validation, couverture S2 locale 19/20, S1 20/20 ; "
                "checkpoints/dev23_zone_pas/calibration_plancher.json"),
            "etiquette_zone_large_pts":
                ZONE_PAS_LARGEUR_MAX_ETROITE_PTS,
            "point_rapportable_seul": False,
            "facteurs_multi_pas_defaut": list(ZONE_PAS_FACTEURS_DEFAUT),
            "pas_non_declare": "dégradation nommée PAS_NON_DECLARE, "
                               "non bloquant",
            "protocole_sha256": (
                "934169d9f1632794c59b8b8a3056ec48a39b43172f7c741c897a"
                "2466f0cca5da"),
            "note": ("analyse seulement ; référence 4, T_log, régime, "
                     "prédiction non démontrés")},
    }


def autotests():
    """Autotests logiciels seulement, aucun verdict scientifique."""
    tests = {}
    for nom, fn in AUTOTESTS.items():
        try:
            res = fn()
            tests[nom] = bool(res.get("all_passed")) \
                if isinstance(res, dict) else bool(res)
        except Exception as exc:
            tests[nom] = False
            tests[nom + "_erreur"] = "%s: %s" % (type(exc).__name__, exc)
    ver = verifier()
    tests["verify_propre"] = ver["verdict"] == "PROPRE_VERIFIE"
    tests["aucune_commande_dormante"] = \
        sorted(ROUTES) == sorted(FONCTIONS_ROUTES)
    ok = all(v for v in tests.values() if isinstance(v, bool))
    return {"version": VERSION, "schema_id": SCHEMA_ID,
            "monolithe_sha256": sha256_fichier(),
            "all_passed": ok,
            "passed": sum(1 for v in tests.values() if v is True),
            "total": sum(1 for v in tests.values()
                         if isinstance(v, bool)),
            "checks": tests,
            "scope": "software contracts only; no scientific "
                     "model acceptance"}


def main(argv=None):
    """Dispatch : routes canoniques seulement, rien d'autre."""
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args in (["-h"], ["--help"]):
        print("TLog Universel Propre %s\nRoutes canoniques :\n%s"
              % (VERSION, "\n".join(
                  "  %s : %s" % (r, d)
                  for groupe in ROUTES_PAR_METIER.values()
                  for r, d in groupe.items())))
        return 0
    route = args[0]
    if route in ROUTES:
        return int(ROUTES[route](args[1:]) or 0)
    if route in ("--verify", "--capabilities", "--selftest",
                 "--theory", "--doctor"):
        output, erreur = _parse_sortie(args[1:])
        if erreur:
            emettre(injecter_gouvernance(
                {"statut": "REFUS", "raison": erreur,
                 "route": route, "verdict_regime": None,
                 "prediction": "NON_DEMONTREE"}, route), None)
            return 2
        raison_chemin = _raison_collision_chemins([], [output])
        if raison_chemin:
            emettre(injecter_gouvernance(
                {"statut": "REFUS", "raison": raison_chemin,
                 "route": route, "verdict_regime": None,
                 "prediction": "NON_DEMONTREE"}, route), None)
            return 2
        if route == "--verify":
            out = verifier()
            emettre(out, output)
            return 0 if out["verdict"] == "PROPRE_VERIFIE" else 2
        if route == "--capabilities":
            emettre(capacites(), output)
            return 0
        if route == "--selftest":
            out = autotests()
            emettre(out, output)
            return 0 if out["all_passed"] else 1
        if route == "--theory":
            emettre({"version": VERSION, "schema_id": SCHEMA_ID,
                     "monolithe_sha256": sha256_fichier(),
                     "theorie_sha256": THEORIE_C1_C8_SHA256,
                     "theorie_c1_c8": THEORIE_C1_C8}, output)
            return 0
        import platform
        emettre({"version": VERSION, "schema_id": SCHEMA_ID,
                 "python": platform.python_version(),
                 "numpy": np.__version__,
                 "routes_canoniques": ROUTES_CANONIQUES,
                 "monolithe_sha256": sha256_fichier()}, output)
        return 0
    emettre({
        "statut": "REFUS", "raison": "commande inconnue ou dormante "
        "exclue : %s" % route,
        "routes_canoniques": ROUTES_CANONIQUES,
        "archive": "anciennes routes dans "
                   "TLog_Private_Next_Monolith.py intact",
        "version": VERSION, "schema_id": SCHEMA_ID,
        "monolithe_sha256": sha256_fichier(),
        "verdict_regime": None, "prediction": "NON_DEMONTREE"}, None)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
