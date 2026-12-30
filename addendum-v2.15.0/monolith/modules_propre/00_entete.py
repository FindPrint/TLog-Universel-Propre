#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# TLog Universel Propre 2.0.0 — réécriture des moteurs, 2026-12-28,
# sur le mot de Zackary Drasse-Ménard : privé, rien publié.
# Archive intacte nommée : TLog_Private_Next_Monolith.py
# 3.13.0-private-gouvernance-section37, SHA-256 a17b6068c1626335
# 87f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f ; original
# V3.2.4 intact f89401dc... Théorie C1-C8 embarquée verbatim.
#
# Architecture, autour des classes, qualification avant mesure :
#   donnée -> qualification unique -> C1 confinement,
#   C2 saturation-rugosité, C3 criticité-transition,
#   C4 criticité-ralentissement, C5 dynamique-complexité,
#   C6 chaos, C7 nulls simples, C8 IAAFT seul -> lecture
#   ancres/rang, seuils axe/rotation/cascade/mono, cassure,
#   aiguillage, hybride explicite seulement, gouvernance.
# Cascade : rangs C7/C8 du seuil central contre nulls sélectionnés
# (--nulls, défaut sûr iaaft,blanc,fbm_h05 sans permutation ;
# permutation seulement explicite avec --exchangeability iid ;
# blocs circulaires et résidus de tendance lisse sans iid).
# Chaque seuil sort avec sa zone d'instabilité multi-fenêtres,
# jamais point seul ; le pas d'échantillonnage se déclare.
#
# Routes canoniques seulement, une porte par tâche :
#   lecture    : --qualification | --ancres | --rang
#   seuils     : --axe | --rotation | --cascade | --mono |
#                --cassure | --aiguillage
#   hybride    : --hybride --enable-hybride (explicite,
#                non certifié, jamais diagnostic)
#   portes     : --evaluate-gates (opt-in, protocole
#                préenregistré, candidat ou abstention)
#   conditions : --tlog-conditions (opt-in, opérateur/axe D/
#                multi-échelles déclarés ou calibration jeu A/B,
#                refus sinon, jamais de référence figée ;
#                statut gradué hors échantillon si calibration)
#   survie     : --survie (opt-in, durée/événement, censure à
#                droite explicite, KM/log-rank/Cox propre,
#                baselines, hors échantillon, non certifié)
#   calibration: --calibration-d --enable-calibration-d
#                (opt-in explicite, formule sœur de T_log,
#                découpage temporel/blocs déclaré, apprend
#                R et s sur A, évalue et inverse D sur B,
#                refus de fuite, domaine de validité nommé,
#                statut gradué CALIBREE_VALIDEE_HORS_ECHANTILLON /
#                CALIBREE_FRAGILE / NON_VALIDEE, seuils gelés B)
#   multi-ref  : --multi-references --enable-multi-references
#                (opt-in explicite, flot couplé deux observables,
#                dc1/dc2 apprises séparément sur A, évaluées
#                sur B, refus non identifiable, statut gradué)
#   direction  : --direction-rang --enable-direction-rang
#                (opt-in explicite, d_erank/d_pr deux
#                familles séparées jamais moyennées,
#                descriptif seulement, jamais verdict)
#   gardes     : rotation, axe bord jamais primaire
#                (politique abstention défaut ou suivant
#                déclaré) ; --evaluation-gardee
#                --enable-evaluation-gardee (opt-in,
#                baseline simple déclarée obligatoire,
#                gain hors échantillon score jamais seul,
#                qualification groupe avant mesure, nul
#                intra-groupe ou abstention nommée)
#   figures    : --figures DIR opt-in défaut OFF sur
#                --rotation/--cascade/--ancres/--axe/--mono
#                (micro+méso PNG depuis le JSON mesuré) ;
#                route --figures macro multi-JSON
#   apport     : --apport-structure
#                --enable-apport-structure (opt-in,
#                baseline déclarée obligatoire,
#                confondants déclarés ou aucun confondu
#                connu explicite, refus sinon, résidu
#                appris en calibration, gains sans/avec
#                confondants côte à côte, porte sur le
#                gain avec, groupe obligatoire, jamais
#                verdict)
#   mixes      : --mixes-locaux --enable-mixes-locaux
#                (opt-in, domaine nommé et calibration
#                disjointe obligatoires, claims
#                reproduction/conditionnement séparés,
#                gain non garanti en reproduction,
#                refus sans calibration, jamais verdict)
#   gouvernance: --protocole | --verify | --capabilities |
#                --selftest | --theory | --doctor
# Aucune ancienne route n'est une commande ici ; correspondance
# documentée dans --capabilities, exclues nommées, archive intacte.
# Référence 4, T_log, régime et prédiction non démontrés,
# écrit dans les sorties. Tests et calibrations hors fichier.
# Source modulaire : modules_propre/ ; ce fichier est assemblé
# par modules_propre/build_propre.py, ne pas éditer à la main.
"""TLog Universel Propre — instrument agnostique C1-C8.

Qualification avant mesure, familles à un vote, anti-bord strict,
garde anti-artefact m, rang plutôt qu'alarme, abstention,
zone d'instabilité et pas d'échantillonnage déclaré.
Aucun résultat de campagne embarqué ; autotests logiciels seulement.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import pathlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
from scipy import signal as sp_signal
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist

VERSION = "2.15.0-universel-propre-mixes-locaux"
SCHEMA_ID = "tlog-universel-propre-v15"
SCEAU_SHA256 = '0000000000000000000000000000000000000000000000000000000000000000'
MODULES_PRESENTS = [
    "entete", "theorie", "numerique", "estimateurs", "nulls", "axe",
    "familles_cassure", "qualification", "classes_ancres",
    "cascade_mono", "rang", "anti_bord_grille", "aiguillage",
    "hybride", "rotation", "zone_pas", "gouvernance", "portes",
    "figures", "conditions_tlog", "survie", "calibration_d",
    "multi_references", "direction_rang",
    "gardes_transversal", "apport_structure",
    "mixes_locaux", "routes",
]

