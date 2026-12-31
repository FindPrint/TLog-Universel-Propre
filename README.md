# TLog — instrument universel propre

[English](README.en.md) · [Limites](#limites--à-lire-avant-tout) · [Démarrage](#démarrage-rapide-copie-propre) · [Carte des addenda](#carte-des-addenda) · [Reproduire](docs/REPRODUCTION.md) · [Provenance](PROVENANCE.md) · [Citer](CITATION.cff)

**Verdict d'abord.** Instrument d'analyse de séries et de flux, agnostique au domaine, organisé autour des classes C1–C8 de la théorie TLog de Zackary Drasse-Ménard. Le logiciel est vérifié comme logiciel (sceau, autotests, régénération depuis modules, équivalences). **La science n'est pas démontrée comme loi** : référence 4 universelle, `T_log` comme loi universelle, régime physique démontré et prédiction supérieure restent **non démontrés**. L'instrument l'écrit dans ses sorties (`verdict_regime = None`, `prediction = NON_DEMONTREE`) et refuse ou s'abstient quand les conditions déclarées manquent.

Version courante du monolithe : **2.16.2** (addendum v2.16.2 : théorème TLog opt-in --R déclaré, prédiction gain +0,0022 non tenue, saturation flot identifiable permutation non tenue ; monolithe dans addendum-v2.16.2/monolith/). Ancienne version : **2.15.0** (`2.15.0-universel-propre-mixes-locaux`), 17 526 lignes, SHA-256 `4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be`, dans `addendum-v2.15.1/monolith/TLog_Universel_Propre.py` (addendum v2.15.5 : règle future de sélection tenue sur terrain neuf plaintes 311 NYC, 21/344 sélections, reproduction 0,854167, gain +0,046122, candidate seulement, aucune intégration, aucune rétroactivité ; vent NDBC non évaluable ; monolithe inchangé livré dans addendum-v2.15.1). Nouveauté 2.15.0 : route opt-in `--mixes-locaux` (domaine nommé et calibration disjointe obligatoires, claims reproduction gain non garanti / conditionnement gain exigé séparés, refus sans calibration). Justifiée par deux protocoles gelés : charge électrique clients 0,868 gain +0,065 porte complète tenue, parole no→yes 0,873 reproduction tenue ; Beijing air non évaluable ; aucune option w intégrée. Le code racine `code/` est la version historique 2.10.0 du dépôt initial ; ne pas le confondre avec la version courante. La théorie C1–C8 inchangée accompagne chaque addendum.

## Limites — à lire avant tout
- **Pas un diagnostic, pas un dispositif médical, pas certifié.** Aucune conclusion clinique ne doit être tirée des exemples biologiques.
- **Pas une preuve de TLog.** Un SHA-256 prouve l'intégrité des octets, pas l'exactitude scientifique. Un autotest prouve un contrat logiciel, pas une loi physique.
- **Universel = même procédure partout**, pas même référence partout : déclarer les conditions quand elles sont connues, calibrer hors échantillon quand elles ne le sont pas, refuser sinon. Aucun domaine n'est codé en dur ; aucune référence 4 n'est figée.
- **Analyse, pas prédiction.** Les seuils sont des zones avec biais de définition possible, jamais des points précis sans zone d'instabilité.
- **Données tierces non relicenciées.** Le MIT couvre le code et les textes originaux de ce dépôt. Les jeux de données cités gardent leurs licences (voir [PROVENANCE.md](PROVENANCE.md)) ; certains fichiers bruts sont exclus et seulement hachés/nommés.
- Résultats négatifs conservés au même niveau que les positifs. Un échec falsifie la lecture précise testée, pas automatiquement toute la théorie — et un succès local ne la démontre pas.

## Démarrage rapide (copie propre)
Prérequis : Python 3.12, `numpy>=1.26`, `scipy>=1.11` (voir `requirements.txt`). Aucun réseau, aucun compte, aucune donnée personnelle requis pour ces commandes.
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --verify
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --capabilities
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --doctor
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --selftest
python3 addendum-v2.15.1/monolith/TLog_Universel_Propre.py --theory
```
Sorties attendues, dépannage et exemple CSV minimal : [docs/REPRODUCTION.md](docs/REPRODUCTION.md) et [examples/README.md](examples/README.md). Si une sortie diffère, comparer d'abord version, SHA-256, Python/numpy/scipy (`--doctor`), puis ouvrir une issue avec ces quatre éléments — jamais avec des données sensibles.

## Comment lire ce dépôt (15 minutes)
1. Cette page, limites incluses. 2. [docs/GLOSSAIRE.md](docs/GLOSSAIRE.md) pour les termes. 3. [BILAN_COMPLET.md](BILAN_COMPLET.md) (état au 28 déc., historique). 4. L'addendum le plus récent ci-dessous. 5. [PROVENANCE.md](PROVENANCE.md) avant de réutiliser une donnée ou un chiffre.

## Carte des addenda
| Version | Contenu | Verdict honnête |
|---|---|---|
| v2.10.0 | Dépôt initial, multi-références | Réel non démontré |
| v2.10.1 | Flux dérivés, garde effectif, nuls dépendance | Non tenus comme verdicts |
| v2.11.0 | Direction rang descriptive opt-in | Forte/propre seulement |
| v2.11.1 | Carte linéaire, séparation, nul paramétrique | Non tenus |
| v2.11.2 | Observabilité, Bonn 14/16, bell, confrontation | Bonn domaine nommé ; reste non tenu |
| v2.11.3 | Protocole v2.3, Lorenz plafond | Cube4 tenu ; Lorenz non |
| v2.11.4 | Bio rotation + cohorte externe | Non tenus, aucune clinique |
| v2.12.0 | Trois gardes transversal + réel + audit | Gardes tenues ; gain réel non tenu ; audit 18/18 |
| v2.12.1 | Réel difficile, transversal structure, consolidation | Réel difficile RAVDESS gain −0,135 non tenu ; transversal structure EEGMMIDB gain −0,009 non tenu ; consolidation lecteur externe |
| v2.13.0 | Trois portes + confirmation PTB-XL + route apport-structure opt-in | EmoDB gain +0,221 (4 acteurs réservés) ; latéralisation +0,065 ; amplitude faible synthétique tenue (trop facile) ; PTB-XL gain +0,0336 > 0,03 tenu de justesse, 1 031 patients réservés, aucune clinique |
| v2.14.0 | Garde confondants obligatoire + WISDM, âge PTB-XL, latéralisation BNCI, Parkinsons, multi-capteurs | WISDM gain +0,083 tenu (IC inclut 0) ; âge PTB-XL gain ajusté +0,009 ; latéralisation BNCI poolé +0,039, par sujet faible ; gains avec confondants Parkinsons +0,010 et multi-capteurs +0,0005 non tenus ; aucune clinique |
| v2.14.1 | Atlas 29 réactions + paires opposées réel neuf + ordre calibré | Atlas synthétique: paires opposées 32/48 tenues, signes 35/51, ordre Spearman 0,096 non tenu ; réel MHEALTH (5 sujets réservés): paires 73/240 = 0,304 non tenues, ordre calibré Spearman 1,0 mais dégénéré (onsets presque tous dès la marche) ; aucune intégration, monolithe 2.14.0 inchangé |
| v2.14.2 | Conditions→signe, axe fin, mixes conditionnés + mixes réel neuf, multivarié | Mixes synthétique 0,664 tenus ; conditions→signe 0,487 et axe fin 76,9 % même niveau non tenus ; mixes réel PAMAP2 0,581 non tenus (1 sujet éligible/9) ; multivarié couverture 0,293, exactitude 0,577 non tenu ; aucune intégration, monolithe 2.14.0 inchangé |
| v2.14.3 | Éligibilité, calibration locale des mixes MotionSense + second domaine USC-HAD | MotionSense: éligibilité 12/12 et 12/12, calibration locale 0,829 tenue sujets neufs, mixes figés 0,539 et gain abstention +0,024 non tenus ; USC-HAD: éligibilité calibration 0/7, réservés 6/7, aucun mix calculé ; aucune intégration, monolithe 2.14.0 inchangé |
| v2.14.4 | Calibration locale des mixes, confirmation WISDM 25/26 | Éligibilité tenue 23/25 et 26/26 ; proportion 0,837 sujets neufs, gain contre hors strate +0,019 sous porte gelée +0,03, confirmation non tenue ; aucune intégration, monolithe 2.14.0 inchangé |
| v2.15.0 | Mixes locaux autre nature + reproduction + options w, route mixes-locaux opt-in | Électricité 0,868 gain +0,065 porte complète tenue (40 clients réservés) ; Beijing air éligibilité 0/6 et 0/6 non évaluable ; parole 0,873 reproduction tenue (40 locuteurs réservés), gain descriptif +0,071 ; pondérations w et T_log(w) non tenues, invariance w_i exacte mais ambiguïté réel 0, aucune intégration w ; monolithe 2.15.0, selftest 27/27 |
| v2.15.1 | Confirmation autre domaine + observabilité d(w) | Hydrologie WA 33/40 et 30/40 non évaluable ; d(w) porte A 2–3/5 non tenue, abstention 4/4, fBm non observables ; météo Minnesota 0/40 et 0/40 non évaluable ; crypto Binance reproduction 0,902351, gain +0,004107 sous porte +0,03 non tenu ; aucune intégration, monolithe 2.15.0 inchangé |
| v2.15.2 | Bilan calibration locale + terrain plafond bas vélo Capital Bikeshare | Reproduction locale forte répétée, gain tenu seulement MotionSense et électricité ; vélo 2019→2020 reproduction 0,848120 et gain +0,034497 tenus, 19 sélections contre ≥ 20, porte complète non tenue ; aucune intégration, monolithe 2.15.0 inchangé |
| v2.15.3 | Terrain périodicité aéroports BTS 2019→2020 | Périodicité hubs L/M médiane 0,32–0,34 contre nonhubs 0,10–0,12 ; éligibilité 34/40 et 37/40, reproduction 0,867616 et gain +0,045357 tenus, 15 sélections contre ≥ 20, porte complète non tenue ; aucune intégration, monolithe 2.15.0 inchangé |
| v2.15.4 | Question sélections : pourquoi si peu de paires passent en calibration | Compte = queue des proportions opposées + N_min gelé différent (20/40/60) + strates mortes + bruit du compte, pas qualité de reproduction (0,83–0,90 partout) ; MotionSense 111 → 20 à N_min commun 60 ; q95 vélo 0,688, aéroports 0,681 contre WISDM 0,944 ; aucune porte déplacée, aucun terrain recyclé, aucune intégration, monolithe 2.15.0 inchangé |
| v2.15.5 | Règle future de sélection, terrains neufs vent NDBC et plaintes 311 NYC | Règle gelée N_min commun 60, sélections ≥ 3 % des candidates et ≥ 10, reproduction ≥ 0,60, gain ≥ +0,03 ; NDBC éligibilité 23/40 et 16/40 non évaluable ; 311 NYC 21/344 = 6,10 %, reproduction 0,854167, hors strate 0,808045, gain +0,046122, tenue, ancienne règle ≥ 20 aussi tenue en descriptif, terrain ne départage pas les portes ; candidate seulement, aucune intégration, aucune rétroactivité, monolithe 2.15.0 inchangé |
| v2.16.2 | Théorème TLog intégré opt-in + prédiction sans plafond + flot observable bornée | Route gardée selftest 28/28 ; gain prédiction +0,0022 non tenu ; a saturation IC95 [0,429;2,097], R2_B 0,890, permutation p=0,167 non tenue par conception ; R≠4 |
| v2.16.3 | Deux pistes restantes : permutation D atteignable + prédiction couplage | Permutation p=0,002 tenue, saturation u non identifiable portes 4/5, v descriptif 5/5 candidate seulement ; prédiction gain +0,3998 formel mais porté par corrélation croisée seule 0,9257, tension sans crosscorr 0,4386 ; aucune intégration, monolithe 2.16.2 inchangé |
| v2.16.4 | Trois suites : v primaire L constant + prédiction baseline forte | v primaire portes 5/5 tenues Ising simulé L=12: R2_B 0,941, p=0,002, a IC95 [0,217;0,881], R appris 2,362≠4 ; prédiction baseline voit couplage AUC 0,870208, +tension 0,869883 gain −0,000325 non tenue ; aucune intégration, monolithe 2.16.2 inchangé |

Chaque addendum contient README, PROVENANCE, rapports, protocoles gelés, runners, résultats/checkpoints et `MANIFEST_SHA256.txt` quand applicable. Les Releases GitHub portent le zip complet et son SHA-256.

## Théorie en une page
C1 confinement · C2 saturation-rugosité · C3 criticité-transition · C4 criticité-ralentissement · C5 dynamique-complexité · C6 chaos · C7 nulls simples · C8 IAAFT seul (restreint C5/C6, définition de travail non démontrée au critère gelé). Qualification métrologique avant les classes. Familles de flux : un vote, jamais moyennées en verdict. Rotation axe/contrôle/cible/flux : chaque colonne contrôle à tour de rôle, contrôle jamais analysé dans son run, aucun consensus imposé — plusieurs seuils peuvent se succéder en chaîne causale. `T_log(n,d)=(d−4)·ln(n)` est la forme historique ; sous conditions déclarées ou calibration externe, la référence est apprise, jamais imposée à 4.

## Contribuer, critiquer, signaler
Voir [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md). Critique bienvenue si elle nomme fichier, version/SHA, commande, sortie obtenue et sortie attendue. Ne joignez jamais données personnelles, médicales identifiables, secrets ou clés.

## Licence et citation
Code et textes originaux : MIT ([LICENSE](LICENSE)). Données tierces : licences propres, voir [PROVENANCE.md](PROVENANCE.md). Citer via [CITATION.cff](CITATION.cff) — Zackary Drasse-Ménard, ORCID [0009-0001-0166-6264](https://orcid.org/0009-0001-0166-6264).
