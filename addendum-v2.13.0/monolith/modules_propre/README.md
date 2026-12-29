# Modules propres — source du monolithe livrable

Privé, rien publié. Le livrable reste **un seul fichier** :
`../monolith/TLog_Universel_Propre.py`, assemblé depuis ces parties
par `build_propre.py` (concaténation dans l'ordre, sceau recalculé,
archive vérifiée jamais écrite).

Réécriture dev24 (28 déc. 2026) : seuls les moteurs atteignables
depuis les routes canoniques vivent ici, noms de métier C1-C8
actuels, aucun code mort ni commande dormante. Formules,
paramètres, graines et ordre RNG inchangés ; équivalence des
sorties prouvée contre la baseline 1.1.0 (voir
`../RAPPORT_REECRITURE.md` et `../checkpoints/dev24_reecriture/`).

| Partie | Métier |
|---|---|
| `00_entete.py` | version, schéma, sceau, imports |
| `01_theorie.py` | théorie C1-C8 verbatim + classes |
| `02_numerique.py` | numérique et prétraitement |
| `03_estimateurs.py` | champs C2-C6, batterie |
| `04_nulls.py` | C7 nulls simples, C8 IAAFT, blocs/résidus, rang contre nul, sélection `--nulls` cascade (défaut sûr sans permutation) |
| `05_axe.py` | axe multi-flux, scan maxsep/local |
| `06_familles_cassure.py` | familles un vote, trois verdicts, cassure |
| `07_qualification.py` | qualification unique avant mesure |
| `08_classes_ancres.py` | ancres C1-C8, garde m |
| `09_cascade_mono.py` | cascade cinq seuils + rangs nulls C7/C8 du seuil central, mono-colonne |
| `10_rang.py` | score de rang, anti-bord rang |
| `11_anti_bord_grille.py` | anti-bord strict, grille, protocole |
| `12_aiguillage.py` | aiguillage bruit, abstention |
| `13_hybride.py` | hybride explicite non certifié |
| `14_rotation.py` | rotation unifiée |
| `15_zone_pas.py` | zone d'instabilité, pas d'échantillonnage |
| `16_gouvernance.py` | contrats exhaustifs, wrapper contrat, autotest anti-décalage contrat/parseur/nulls |
| `18_portes.py` | portes opt-in `--evaluate-gates`, protocole préenregistré, candidat/abstention, prédiction hors échantillon |
| `19_figures.py` | figures opt-in `--figures DIR` défaut OFF (micro/méso depuis JSON mesuré, sidecar SHA, statut calibration copié du JSON) + route `--figures` macro multi-JSON |
| `20_conditions_tlog.py` | conditions T_log opt-in `--tlog-conditions` : opérateur/axe D/multi-échelles déclarés ou calibration externe jeu A/jeu B, garde m si série déclarée, refus si conditions absentes et pas de calibration, jamais de référence figée, statut gradué hors échantillon si calibration externe |
| `21_survie.py` | survie opt-in `--survie` : durée/événement, censure à droite explicite, KM/log-rank/Cox propre, baselines, hors échantillon, non certifié |
| `22_calibration_d.py` | calibration auto de D opt-in `--calibration-d --enable-calibration-d` : formule sœur de T_log, découpage temporel/blocs déclaré, apprend R et s sur A, évalue et inverse D sur B, refus de fuite, domaine de validité nommé, statut gradué validée/fragile/non validée hors échantillon (seuils gelés B) |
| `23_multi_references.py` | calibration séparée deux références opt-in `--multi-references --enable-multi-references` : flot couplé deux observables, dc1/dc2 apprises sur A, évaluées sur B, refus non identifiable, statut gradué |
| `24_direction_rang.py` | direction rang effectif opt-in `--direction-rang --enable-direction-rang` : d_erank/d_pr deux familles séparées jamais moyennées, descriptif seulement |
| `25_gardes_transversal.py` | gardes transversales : rotation axe bord jamais primaire (abstention défaut/suivant déclaré), évaluation gardée opt-in `--evaluation-gardee --enable-evaluation-gardee` baseline déclarée obligatoire gain hors échantillon, qualification groupe avant mesure, nul intra-groupe ou abstention |
| `17_routes.py` | routes canoniques, verify/capabilities/selftest |

Éditer une partie, puis régénérer et retester :

```bash
python3 modules_propre/build_propre.py --output /tmp/candidat.py
python3 /tmp/candidat.py --verify
python3 modules_propre/build_propre.py          # remplace le livrable
python3 modules_propre/build_propre.py --check  # régénération identique
```
