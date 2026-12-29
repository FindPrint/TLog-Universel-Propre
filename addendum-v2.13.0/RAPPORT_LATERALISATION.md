# Rapport — TEST 2 latéralisation, sujets neufs (EEGMMIDB S033–S052)

## Verdict
**Porte primaire TENUE.** Sur 20 sujets réservés neufs jamais
touchés (S033–S052, 900 snapshots), le score primaire
physiologique gelé — contraste latéral mu
D_band_ratio = band_ratio_C4 − band_ratio_C3, direction + —
vaut AUC **0,562**, la baseline amplitude déclarée log_rms vaut
AUC **0,497**, gain **+0,065**, alors qu'il fallait > +0,03.
Statut monolithe (évaluation gardée) :
GAIN_HORS_ECHANTILLON_TENU, nul intra-groupe p = 0,005
(plancher de résolution des 199 permutations), gain moyen par
groupe +0,098. Score secondaire descriptif : AUC 0,543,
gain +0,046. **Aucune intégration** : candidat seulement,
monolithe 2.12.0 non modifié, privé, rien publié, aucune
conclusion clinique.

En simple : au test précédent, additionner C3 et C4 avec le
même signe annulait la latéralisation et le score poolé valait
0,502, au hasard. Ici on a fait exactement le geste déclaré
alors, sur des sujets neufs : soustraire C3 de C4 pour le ratio
mu, avec le signe attendu par la physiologie (imaginer le poing
droit fait baisser le mu controlatéral en C3, donc C4 − C3
monte). Le signal est modeste — 0,562, pas 0,90 — mais il est
du bon côté, au-dessus du hasard de +0,062, pendant que
l'amplitude reste au hasard (0,497). C'est la réparation du
défaut de construction nommé, mesurée dehors, pas un réglage
sur les anciens réservés.

Guide de lecture : AUC = probabilité qu'un essai « poing droit »
tiré au hasard ait un score plus haut qu'un essai « poing
gauche » tiré au hasard. 0,50 = hasard, 1,00 = parfait.
Snapshot = un essai annoté, une fenêtre centrale de 3 s, pas de
série temporelle. Contraste D = trait_C4 − trait_C3.
Baseline = le lecteur simple de référence, ici l'amplitude
log_rms, déclarée avant résultats. Gain = AUC score − AUC
baseline, dehors = sur sujets réservés neufs.

## Provenance
EEG Motor Movement/Imagery Dataset (EEGMMIDB) v1.0.0, Schalk, G.
(2009), PhysioNet, DOI 10.13026/C28G6P, licence ODC-By 1.0,
accès libre ; publication source Schalk et al., BCI2000, IEEE
Trans. Biomed. Eng. 2004, Wadsworth Center. EEG instrumental
réel 64 canaux 160 Hz, volontaires, démographie/latéralité/
statut non documentés (nommé, aucune clinique possible).
Calibration S001–S012 existante et déjà vue, réutilisée depuis
`checkpoints/transversal_structure/fenetres.csv` bloc 0
(SHA-256 d0abb51c…f544, vérifié) pour l'échelle z, les
directions du secondaire et la rotation seulement. Réservés
neufs S033–S052 : 60 fichiers EDF (runs R04/R08/R12) téléchargés
après gel du protocole, hashes/tailles/URL dans
`telechargements.csv` (153 729 120 octets, vérifiés 60/60),
bruts supprimés après extraction comme déclaré. Détail :
`checkpoints/lateralisation/PROVENANCE.md`. Monolithe
`monolith/TLog_Universel_Propre.py` 2.12.0, SHA-256
fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd
avant et après, intact vérifié.

## Protocole gelé (avant téléchargement et résultats)
`checkpoints/lateralisation/PROTOCOLE_GELE.md`, SHA-256
7140684e6de9a104aaa7d9e9d9098e0e460d9c9f710fd4d57462b26ab37562a5,
gelé avant tout téléchargement S033–S052 et tout calcul de
contraste. Snapshot unique par essai T1 (gauche, label 0) / T2
(droit, label 1), fenêtre [onset+0,5, onset+3,5) s, canaux
C3/C4, mêmes traits et même parseur EDF que le test précédent
(spectral_entropy, band_ratio mu 8–13/4–40 Hz,
hjorth_mobility, zero_cross_rate, par canal ; baseline log_rms
moyenne C3/C4). Contrastes déclarés a priori : D = C4 − C3 pour
chaque trait. Score primaire gelé : z calibration de
D_band_ratio (moyenne calibration −0,009918, écart-type
population 0,080453), direction + physiologique jamais apprise.
Score secondaire déclaré : moyenne z des 4 contrastes,
directions signe AUC calibration seulement. Porte primaire :
gain AUC réservée primaire − baseline > 0,03. Évaluation gardée
2.12.0 : score primaire vs log_rms, groupe sujet, gain-min
0,03, nul permutation intra-groupe 199, graine 20261229 ; la
route apprend ses directions sur calibration — ici les deux
directions apprises valent +1 (score et baseline), donc aucun
écart avec les directions déclarées, et les AUC du monolithe
sont identiques aux AUC déclarées ci-dessous. Rotation complète
sur snapshots calibration des 4 contrastes seulement (540 × 4,
aucun label/groupe/score/baseline), familles spectral/forme un
vote, abstention anti-bord, n-null 0. Extraction : 540 snapshots
calibration (266 droit / 274 gauche), 900 réservés (444 droit /
456 gauche), 0 exclusion.

## Évaluation réservés neufs (porte principale)
| Lecture | AUC calibration | AUC réservée S033–S052 | Gain réservé vs baseline |
|---|---|---|---|
| Primaire D_band_ratio, direction + | 0,543 | **0,562** | **+0,065** |
| Secondaire 4 contrastes (descriptif) | 0,575 | 0,543 | +0,046 |
| Baseline log_rms brute | 0,501 | 0,497 | — |

Valeurs exactes réservées : primaire 0,562332, secondaire
0,543114, baseline 0,497254, gain primaire +0,065078, gain
secondaire +0,045860, AUC primaire − 0,5 = +0,062332. Porte
> +0,03 tenue avec une marge de +0,035. Nul intra-groupe du
monolithe : gain moyen par groupe +0,097805, p = 0,005
(1/200, plancher des 199 permutations ; conditionnel à la
composition des groupes, ne prouve ni régime ni causalité).
Directions secondaire apprises sur calibration :
D_band_ratio +1 (AUC cal. 0,543), D_spectral_entropy −1
(0,477), D_hjorth_mobility −1 (0,424), D_zero_cross_rate −1
(0,470). Le secondaire, plus fort dedans (0,575), transfère
moins bien dehors (0,543) que le primaire physiologique seul :
rapporté tel quel, sans promotion après coup.

Par sujet réservé (45 snapshots chacun, directions déclarées) :
médianes primaire 0,558 / secondaire 0,527 / baseline 0,457 ;
primaire > baseline chez 13/20 sujets ; AUC primaire ≥ 0,60
chez 7/20 ; AUC primaire < 0,50 chez 6/20 ; maximum S033
0,846, minimum S049 0,409. Hétérogénéité réelle entre sujets :
le poolé tenu n'est pas un effet uniforme au niveau personne.

| Sujet | n droit/gauche | AUC primaire | AUC secondaire | AUC baseline | Gain primaire |
|---|---|---|---|---|---|
| S033 | 22/23 | 0,846 | 0,881 | 0,458 | +0,387 |
| S034 | 24/21 | 0,687 | 0,728 | 0,752 | −0,065 |
| S035 | 23/22 | 0,648 | 0,551 | 0,534 | +0,115 |
| S036 | 22/23 | 0,462 | 0,399 | 0,492 | −0,030 |
| S037 | 22/23 | 0,601 | 0,646 | 0,419 | +0,182 |
| S038 | 22/23 | 0,510 | 0,478 | 0,542 | −0,032 |
| S039 | 22/23 | 0,605 | 0,423 | 0,389 | +0,215 |
| S040 | 24/21 | 0,591 | 0,361 | 0,367 | +0,224 |
| S041 | 21/24 | 0,450 | 0,437 | 0,522 | −0,071 |
| S042 | 23/22 | 0,551 | 0,632 | 0,492 | +0,059 |
| S043 | 22/23 | 0,575 | 0,466 | 0,455 | +0,121 |
| S044 | 23/22 | 0,694 | 0,646 | 0,407 | +0,287 |
| S045 | 22/23 | 0,445 | 0,457 | 0,502 | −0,057 |
| S046 | 22/23 | 0,504 | 0,391 | 0,458 | +0,045 |
| S047 | 21/24 | 0,470 | 0,528 | 0,387 | +0,083 |
| S048 | 23/22 | 0,540 | 0,525 | 0,411 | +0,128 |
| S049 | 22/23 | 0,409 | 0,557 | 0,429 | −0,020 |
| S050 | 22/23 | 0,565 | 0,429 | 0,401 | +0,164 |
| S051 | 21/24 | 0,464 | 0,601 | 0,466 | −0,002 |
| S052 | 21/24 | 0,651 | 0,655 | 0,429 | +0,222 |

Détail exact : `evaluation_par_sujet.csv`.

## Rotation complète calibration (lecture transversale)
4 runs --rotation, un par contraste en contrôle d'entrée,
familles spectral [D_spectral_entropy, D_band_ratio] et forme
[D_hjorth_mobility, D_zero_cross_rate], un vote par famille,
politique primaire abstention (garde anti-bord). Aucune
abstention : les 4 runs sont PRIMAIRE_EVALUABLE.

| Run contrôle d'entrée | Sélection primaire (familles, anti-bord) | Primaire | maxsep primaire |
|---|---|---|---|
| D_spectral_entropy | PRIMAIRE_EVALUABLE | famille forme (D_hjorth_mobility+D_zero_cross_rate) | 1,265 |
| D_band_ratio | PRIMAIRE_EVALUABLE | famille forme (D_hjorth_mobility+D_zero_cross_rate) | 1,265 |
| D_hjorth_mobility | PRIMAIRE_EVALUABLE | D_zero_cross_rate | 1,141 |
| D_zero_cross_rate | PRIMAIRE_EVALUABLE | D_zero_cross_rate | 1,141 |

Axes BORD_NON_EVALUABLE nommés dans les runs à entrée forme :
D_hjorth_mobility (maxsep 1,066) et la famille spectral
(0,423) ; la garde les exclut de la sélection primaire sans
abstenir, le premier axe du classement restant évaluable.
Tous les contrôles/loupes/seuils : `rotation_par_controle.csv`
(28 lignes, familles + brutes), JSON bruts ×4. Lecture honnête :
maxsep sépare des flux le long d'un axe, il ne discrimine pas
gauche/droite — la famille forme domine la rotation calibration
alors que c'est le contraste spectral D_band_ratio qui porte
l'AUC réservée. La rotation n'a choisi ni score ni direction,
comme gelé.

## Ce que ça veut dire, ce que ça ne veut pas dire
Le contraste latéral mu déclaré a priori, avec le signe
physiologique, sépare l'imagerie poing gauche/droit chez des
sujets neufs mieux que l'amplitude (elle-même au hasard), sous
cette porte gelée : la latéralisation annulée du test précédent
était bien un défaut de construction, pas l'absence du signal.
L'effet poolé reste modeste (AUC 0,562) et hétérogène (6/20
sujets sous 0,50 en primaire, médiane 0,558) : ce n'est ni un
décodeur au niveau personne, ni une prédiction d'intention
motrice, ni quoi que ce soit de clinique. Le secondaire à
4 contrastes ne fait pas mieux dehors malgré un meilleur
calibration : ajouter des contrastes de forme/entropie avec
directions apprises sur 12 sujets n'aide pas ici. Cela ne
démontre ni la référence 4, ni T_log loi, ni un régime, ni une
prédiction — inchangés. Aucune intégration au monolithe :
candidat seulement, toute suite (autre cohorte, normalisation
intra-sujet, autres canaux) serait un nouveau protocole gelé
sur sujets neufs, jamais un réglage sur S033–S052.

## Livrables
`checkpoints/lateralisation/` : PROTOCOLE_GELE.md +
PROTOCOLE_SHA256.txt, PROVENANCE.md, analyse.py rejouable
(télécharge les réservés si absents ; --skip-rotation réutilise
les JSON ; rejeu vérifié bit-à-bit sur fenetres/evaluation/
resultats/par-sujet/téléchargements), fenetres.csv
(1 440 snapshots, traits par canal + 4 contrastes + scores +
baseline), evaluation.csv, snapshots_calibration_contrastes.csv
(540 × 4), dictionnaire_colonnes.csv (définition, nature,
source/licence par colonne), telechargements.csv (60 fichiers,
SHA-256), rotation_<contraste>.json ×4 + stdout/stderr,
rotation_par_controle.csv, evaluation_gardee.json,
evaluation_par_sujet.csv, resultats.json, analyse_stdout.log,
MANIFEST_SHA256.txt vérifié par sha256sum -c. Durée mesurée du
lot complet (téléchargement + extraction + 4 rotations +
évaluation) : 4 min 22 s ; rejeu --skip-rotation : 6 s.
