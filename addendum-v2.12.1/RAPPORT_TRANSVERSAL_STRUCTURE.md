# Rapport — transversal structure hors amplitude (jeu neuf EEGMMIDB)

## Verdict
**Porte gain > 0,03 NON TENUE.** Sur sujets réservés jamais vus,
le score structure (forme + spectral, sans amplitude) vaut AUC
0,502, la baseline amplitude déclarée AUC 0,511, gain −0,009
alors qu'il fallait > +0,03. Statut monolithe :
PAS_DE_GAIN_HORS_ECHANTILLON, nul intra-groupe p = 0,80.
Aucune intégration, monolithe 2.12.0 non modifié, privé, rien
publié, aucune conclusion clinique.

En simple : on a pris un jeu neuf où l'amplitude n'avait aucune
raison de dominer — imaginer bouger le poing gauche ou droit,
où c'est la structure spectrale latéralisée du cortex moteur
(C3/C4) qui porte l'information connue — et on a interdit
l'amplitude au score. Résultat honnête : l'amplitude est bien
au hasard (0,511), mais le score structure poolé entre sujets
l'est aussi (0,502). La structure telle que construite ici
(moyenne z des 8 traits, directions apprises sur 12 sujets de
calibration) ne transfère pas à 20 sujets neufs. Ce n'est pas
« l'amplitude gagne encore » comme à Boston/Sienne : ici
personne ne gagne.

Guide de lecture : AUC = probabilité qu'un essai « poing droit »
tiré au hasard ait un score plus haut qu'un essai « poing
gauche » tiré au hasard. 0,50 = hasard, 1,00 = parfait.
Snapshot = un essai annoté, une fenêtre centrale de 3 s, pas de
série temporelle. Transversal = on lit les snapshots comme un
tableau (chaque trait tour à tour axe/contrôle, cible et flux),
pas comme une trajectoire. Baseline = le lecteur simple de
référence, ici l'amplitude log_rms, déclarée avant résultats.
Gain = AUC score − AUC baseline, dehors = sur sujets réservés.

## Provenance
EEG Motor Movement/Imagery Dataset (EEGMMIDB) v1.0.0, Schalk, G.
(2009), PhysioNet, DOI 10.13026/C28G6P, licence ODC-By 1.0,
accès libre ; publication source Schalk et al., BCI2000, IEEE
Trans. Biomed. Eng. 2004, Wadsworth Center. Jeu neuf : Boston
CHB-MIT, Sienne et UCI HAR non recyclés. EEG instrumental réel
64 canaux 160 Hz, volontaires, démographie/statut non
documentés (nommé, aucune clinique possible). 96 fichiers EDF
(S001–S032 × runs R04/R08/R12 imagerie poing gauche/droit),
hashes/tailles/URL dans `telechargements.csv`, bruts supprimés
après extraction comme déclaré (235 Mo, retéléchargeables à
l'identique). Détail : `checkpoints/transversal_structure/PROVENANCE.md`.
Monolithe `monolith/TLog_Universel_Propre.py` 2.12.0, SHA-256
fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd
avant et après, intact vérifié.

## Protocole gelé (avant téléchargement et résultats)
`checkpoints/transversal_structure/PROTOCOLE_GELE.md`, SHA-256
d49c50e1c2c9e6653c3b100861a1a395860bb427d4502a03deda1410c9076378
(seul un en-tête HTTP d'accès vérifié avant gel).
Calibration S001–S012, réservés sujet-disjoints S013–S032,
groupe déclaré = sujet. Snapshot unique par essai T1 (gauche,
label 0) / T2 (droit, label 1), fenêtre [onset+0,5, onset+3,5) s,
canaux C3/C4. Traits structure (8) : spectral_entropy et
band_ratio mu 8–13/4–40 Hz (famille spectral), hjorth_mobility
et zero_cross_rate passe-bande 4–40 Hz (famille forme), par
canal. Baseline déclarée log_rms (moyenne log RMS passe-bande
C3/C4, même passe-bande : amplitude non handicapée), exclue du
score et de la rotation. Score gelé : moyenne z calibration des
8 traits, directions signe AUC calibration seulement.
Évaluation gardée 2.12.0 : gain-min 0,03, nul permutation
intra-groupe 199, graine 20261229. Rotation complète : snapshots
calibration seulement (540 × 8, aucun label/groupe/score/
baseline), familles forme/spectral un vote, 8 runs --rotation
symétriques un par trait en contrôle d'entrée, politique
primaire abstention (garde anti-bord), n-null 0 (corrélations
intra-sujet, IID faux, p absent nommé). La rotation ne choisit
ni score ni baseline : aucune fuite de sélection.
Résultat extraction : 540 snapshots calibration (266 droit /
274 gauche), 900 réservés (448 / 452), 0 exclusion.

## Rotation complète calibration (lecture transversale)
| Run contrôle d'entrée | Sélection primaire (familles, anti-bord) | Primaire | maxsep primaire |
|---|---|---|---|
| spectral_entropy_C3 | PRIMAIRE_EVALUABLE | spectral_entropy_C3 | 1,661 |
| spectral_entropy_C4 | ABSTENTION_PREMIER_BORD | — | — |
| band_ratio_C3 | ABSTENTION_PREMIER_BORD | — | — |
| band_ratio_C4 | PRIMAIRE_EVALUABLE | famille forme (4 traits) | 1,569 |
| hjorth_mobility_C3 | PRIMAIRE_EVALUABLE | hjorth_mobility_C3 | 1,609 |
| hjorth_mobility_C4 | PRIMAIRE_EVALUABLE | hjorth_mobility_C4 | 1,677 |
| zero_cross_rate_C3 | PRIMAIRE_EVALUABLE | zero_cross_rate_C3 | 1,753 |
| zero_cross_rate_C4 | PRIMAIRE_EVALUABLE | zero_cross_rate_C4 | 1,938 |

La garde anti-bord fonctionne comme conçue : 2 runs sur 8
s'abstiennent parce que le premier axe du classement maxsep
familles est BORD_NON_EVALUABLE (famille forme, maxsep 1,860 et
1,509), au lieu de le couronner en silence comme avant 2.12.0.
Tous les contrôles/loupes/seuils : `rotation_par_controle.csv`
(88 lignes, familles + brutes), JSON bruts ×8. Lecture honnête :
maxsep sépare des flux le long d'un axe, il ne discrimine pas
gauche/droite — les AUC calibration des 8 traits valent
0,467–0,541, quasi hasard, alors que les maxsep familles
valent 0,57–1,94. Confondre les deux serait l'erreur déjà
nommée à Boston.

## Évaluation réservés (porte principale)
Directions calibration : band_ratio_C3/C4 +1 (AUC cal. 0,531 /
0,541), les 6 autres traits −1 (AUC cal. 0,467–0,498). AUC
calibration score 0,525, baseline 0,501 : déjà faible dedans.
Dehors (900 snapshots, 20 sujets) : AUC score 0,502, AUC
baseline 0,511, gain −0,009, porte > +0,03 non tenue (écart
−0,039). Gain moyen par groupe −0,019, p intra-groupe 0,80
(conditionnel à la composition des groupes, ne prouve ni régime
ni causalité). Seuil Youden calibration 0,534 : sensibilité
réservée 28,8 %, spécificité 68,1 % (descriptif).
Par sujet réservé (AUC score / baseline) : médianes 0,493 /
0,522 ; score > baseline chez 9/20 sujets ; AUC score ≥ 0,60
chez 2/20 (S017 0,648, S027 0,658) ; minimum 0,366 (S024).
Détail : `evaluation_par_sujet.csv`. Hétérogénéité sans axe
stable entre sujets, cohérent avec le poolé au hasard.

## Ce que ça veut dire, ce que ça ne veut pas dire
Sur ce terrain neuf, hors amplitude dominante, la structure
forme/spectral poolée entre sujets ne sépare pas l'imagerie
gauche/droite chez des sujets neufs, et ne bat pas l'amplitude
(elle-même au hasard). Défaut de construction nommé en lecture
post-hoc, sans réparation sur ces réservés : les directions
calibration de band_ratio sont de même signe sur C3 et C4
(+1/+1) alors que la physiologie attendue est une différence
latérale (controlatéral vs ipsilatéral) ; une moyenne z qui
additionne C3 et C4 peut annuler exactement la latéralisation
cherchée, et le poolé inter-sujets sans normalisation par sujet
mélange des niveaux de base très différents. Tester un score
de différence latérale (C3−C4) ou une normalisation intra-sujet
serait une autre construction : nouveau protocole gelé, sujets
neufs (S033+ du même jeu, jamais touchés ici), jamais un
réglage sur S013–S032. Cela ne falsifie ni la physiologie mu
(lecture intra-sujet classique, non testée ici), ni tout
transversal possible ; cela falsifie cette construction poolée
sous cette porte. Référence 4, T_log loi, régime, prédiction :
non démontrés, inchangés. Aucune conclusion clinique, aucun
diagnostic, aucune prédiction d'intention motrice au niveau
personne.

## Livrables
`checkpoints/transversal_structure/` : PROTOCOLE_GELE.md +
PROTOCOLE_SHA256.txt, PROVENANCE.md, analyse.py rejouable
(télécharge si absent ; --skip-rotation réutilise les JSON),
fenetres.csv (1 440 snapshots), evaluation.csv,
snapshots_calibration.csv (540 × 8), dictionnaire_colonnes.csv
(définition, nature, source/licence par colonne),
telechargements.csv (96 fichiers, SHA-256), rotation_<trait>.json
×8 + stdout/stderr, rotation_par_controle.csv,
evaluation_gardee.json, evaluation_par_sujet.csv, resultats.json,
analyse_stdout.log, MANIFEST_SHA256.txt vérifié par sha256sum -c.
Durée mesurée du lot complet (téléchargement + extraction + 8
rotations + évaluation, sous contention d'autres lots) : ~10,5 min.
