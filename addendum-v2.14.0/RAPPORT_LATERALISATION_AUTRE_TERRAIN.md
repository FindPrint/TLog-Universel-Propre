# Rapport — latéralisation AUTRE TERRAIN, sujets neufs (BNCI2014-001 A01–A09)

## Verdict
**Porte primaire poolée TENUE de justesse, lecture par sujet
faible.** Sur un autre jeu d'imagerie motrice jamais touché —
BNCI2014-001 (BCI Competition IV dataset 2a), 9 sujets neufs
A01–A09, 2 592 snapshots main gauche/droite — le score primaire
gelé D_band_ratio = band_ratio_C4 − band_ratio_C3, direction +
physiologique jamais apprise, vaut AUC **0,560**, la baseline
log_rms AUC **0,521**, gain **+0,039**, alors qu'il fallait
> +0,03 (marge +0,009 seulement). Évaluation gardée monolithe
2.13.0 : GAIN_HORS_ECHANTILLON_TENU, mais nul intra-groupe
**p = 0,33** et gain moyen par groupe **+0,006** : au niveau
sujet, l'effet ne tient pas comme sur EEGMMIDB (p = 0,005,
gain par groupe +0,098). Médiane par sujet primaire 0,526,
primaire > baseline chez 4/9 sujets seulement, 3/9 sous 0,50,
un seul sujet ≥ 0,60 (A03, 0,900) qui porte une grande part du
poolé. Score secondaire descriptif : AUC 0,542, gain +0,021
(sous la porte, sans porte propre). **Aucune intégration** :
candidate descriptive fragile seulement, monolithe 2.13.0 non
modifié, privé, rien publié, aucune conclusion clinique.

En simple : le même geste déclaré — soustraire C3 de C4 pour le
ratio mu, signe physiologique, aucun réglage, échelle z reprise
d'EEGMMIDB — retrouve un signal du bon côté sur un autre jeu,
un autre centre, un autre montage : 0,560 contre 0,562 sur
EEGMMIDB S033–S052, presque le même niveau poolé. Mais la
baseline amplitude n'est plus au hasard ici (0,521 contre
0,497), donc le gain est plus petit (+0,039 contre +0,065), et
surtout l'effet est très inégal selon les personnes : un sujet
très fort, plusieurs au hasard ou en dessous. Le poolé tient la
porte gelée ; la personne moyenne, non démontrée.

Guide de lecture : AUC = probabilité qu'un essai « main droite »
tiré au hasard ait un score plus haut qu'un essai « main
gauche » tiré au hasard. 0,50 = hasard, 1,00 = parfait.
Snapshot = un essai annoté, une fenêtre de 3 s après l'indice.
D = trait_C4 − trait_C3. Baseline = amplitude log_rms déclarée
avant résultats. Gain = AUC score − AUC baseline, dehors = sur
sujets neufs. Nul intra-groupe = on mélange les étiquettes
gauche/droite dans chaque sujet (199 fois) pour voir si le gain
moyen par sujet dépasse ce que le hasard de composition donne.

## Provenance
BNCI Horizon 2020 dataset 001-2014 = BCI Competition IV
dataset 2a, Institute for Knowledge Discovery, Graz University
of Technology ; Tangermann et al. (2012), Frontiers in
Neuroscience 6:55, DOI 10.3389/fnins.2012.00055 ; licence
CC BY-ND 4.0 ; accès libre sans compte confirmé (18/18
fichiers HTTP 200 première tentative, 779 873 919 octets,
hashes dans telechargements.csv, bruts supprimés après
extraction). Le repli EEGMMIDB S053–S072 déclaré au protocole
n'a pas été utilisé : c'est bien un autre jeu, pas une nouvelle
cohorte du même. Calibration échelle z : EEGMMIDB S001–S012
existante (bloc 0, SHA d0abb51c…f544 vérifié), déjà vue, rôle
limité déclaré ; AUC invariante à la transformation z monotone
croissante, dit au protocole. Détail :
`checkpoints/lateralisation_autre_terrain/PROVENANCE.md`.
Monolithe 2.13.0, SHA-256
5bf2c5033cc38e98f9c324c3fd3c585f808ca9c554a5ab958b524691fc9d7c56
avant et après, intact vérifié.

## Protocole gelé (avant téléchargement et résultats)
`checkpoints/lateralisation_autre_terrain/PROTOCOLE_GELE.md`,
SHA-256 6685cda9f2840c29da0736c82e03afc05e94059a9a0a2d9742638df0bed9c5cd,
gelé avant tout téléchargement BNCI et tout résultat, avec
branche préférée BNCI et repli EEGMMIDB S053–S072 déclarés
avant résultats. Snapshot unique par essai main gauche
(label 0) / main droite (label 1), classes pieds/langue
exclues et comptées (2 592), fenêtre [début d'essai+2,5 s,
+5,5 s) = [indice+0,5 s, indice+3,5 s), 750 échantillons à
250 Hz, canaux C3/C4 (ordre déclaré MOABB, champ channels
absent des fichiers), mêmes traits et formules que le test
EEGMMIDB généralisées à 250 Hz (band_ratio mu 8–13/4–40 Hz
par canal ; baseline log_rms moyenne C3/C4). Sessions T+E
poolées, aucune exclusion d'artefact (246/2 592 essais gardés
avec flag source, comptés), 0 exclusion gelée, 52 runs sans
essai ignorés et comptés. Score primaire : z échelle EEGMMIDB
de D_band_ratio (moyenne −0,009918, écart-type 0,080453),
direction + physiologique jamais apprise. Secondaire
descriptif : moyenne z des 4 contrastes, directions du test
précédent. Porte : gain AUC réservée > 0,03. Évaluation gardée
2.13.0 : primaire vs log_rms, groupe sujet, gain-min 0,03, nul
intra-groupe 199, graine 20261229 ; directions apprises sur
calibration EEGMMIDB = +1 score et +1 baseline, identiques aux
directions déclarées, AUC du monolithe identiques aux AUC
déclarées. Correction transparente : au premier passage le
groupe BNCI 1–9 chevauchait la calibration 1–12, refus
REFUSE_FUITE_GROUPE conservé ; groupe réservé recodé 101–109,
partition identique, AUC recalculées identiques avant/après,
aucun score/direction/porte modifié (détail PROVENANCE.md).
Extraction : 540 calibration (266 droit / 274 gauche), 2 592
réservés (1 296 droit / 1 296 gauche, 288 par sujet).

## Évaluation réservés neufs (porte principale)
| Lecture | AUC calibration EEGMMIDB | AUC réservée BNCI A01–A09 | Gain réservé vs baseline |
|---|---|---|---|
| Primaire D_band_ratio, direction + | 0,543 | **0,560** | **+0,039** |
| Secondaire 4 contrastes (descriptif) | 0,575 | 0,542 | +0,021 |
| Baseline log_rms brute | 0,501 | 0,521 | — |

Valeurs exactes réservées : primaire 0,560454, secondaire
0,542357, baseline 0,521144, gain primaire +0,039310, gain
secondaire +0,021213, AUC primaire − 0,5 = +0,060454. Porte
> +0,03 tenue avec une marge de +0,009 seulement (contre
+0,035 sur EEGMMIDB). Nul intra-groupe du monolithe : gain
moyen par groupe +0,006039, p = 0,33 (199 permutations ;
conditionnel à la composition des groupes, ne prouve ni régime
ni causalité) — à comparer au gain poolé +0,039 : l'écart dit
que le poolé est porté par la composition/les sujets forts,
pas par un gain moyen régulier par personne.

Par sujet réservé (288 snapshots chacun, directions déclarées) :
médianes primaire 0,526 / secondaire 0,524 / baseline 0,544 ;
primaire > baseline chez 4/9 sujets ; AUC primaire ≥ 0,60
chez 1/9 ; AUC primaire < 0,50 chez 3/9 ; maximum A03 0,900,
minimum A09 0,459 (baseline A09 0,751, gain −0,292).

| Sujet | n droit/gauche | AUC primaire | AUC secondaire | AUC baseline | Gain primaire |
|---|---|---|---|---|---|
| A01 | 144/144 | 0,580 | 0,558 | 0,488 | +0,092 |
| A02 | 144/144 | 0,558 | 0,568 | 0,471 | +0,087 |
| A03 | 144/144 | 0,900 | 0,885 | 0,544 | +0,356 |
| A04 | 144/144 | 0,559 | 0,527 | 0,588 | −0,029 |
| A05 | 144/144 | 0,480 | 0,414 | 0,499 | −0,019 |
| A06 | 144/144 | 0,512 | 0,524 | 0,552 | −0,041 |
| A07 | 144/144 | 0,526 | 0,480 | 0,523 | +0,003 |
| A08 | 144/144 | 0,459 | 0,479 | 0,562 | −0,103 |
| A09 | 144/144 | 0,459 | 0,460 | 0,751 | −0,292 |

Détail exact : `evaluation_par_sujet.csv`.

## Ce que ça veut dire, ce que ça ne veut pas dire
Le contraste latéral mu déclaré, signe physiologique, sans
aucun réglage ni calibration sur le nouveau jeu, transfère en
poolé sur un autre jeu/centre/montage au même niveau d'AUC que
sur EEGMMIDB (0,560 contre 0,562) et tient la porte gelée
contre l'amplitude. C'est un appui réel à la construction
D = C4 − C3 comme lecture descriptive. Mais trois limites
chiffrées empêchent d'en faire plus : marge de porte faible
(+0,009), baseline non neutre ici (0,521), et surtout
hétérogénéité par sujet plus forte que sur EEGMMIDB (4/9
au-dessus de la baseline contre 13/20 ; nul intra-groupe
p = 0,33 contre 0,005 ; gain moyen par groupe +0,006 contre
+0,098). Le secondaire à 4 contrastes transfère encore moins
bien (+0,021) : ajouter forme/entropie n'aide pas, comme sur
EEGMMIDB. Ce n'est ni un décodeur au niveau personne, ni une
prédiction d'intention motrice, ni quoi que ce soit de
clinique. Cela ne démontre ni la référence 4, ni T_log loi, ni
un régime, ni une prédiction — inchangés. Aucune intégration
au monolithe dans ce lot : candidate descriptive fragile
seulement ; toute suite (plus de sujets d'un autre jeu,
normalisation intra-sujet déclarée, sessions séparées) serait
un nouveau protocole gelé sur sujets neufs, jamais un réglage
sur A01–A09.

## Livrables
`checkpoints/lateralisation_autre_terrain/` : PROTOCOLE_GELE.md
+ PROTOCOLE_SHA256.txt, PROVENANCE.md, analyse.py rejouable
(retélécharge si absent, repli déclaré seulement si critère
d'inaccessibilité rempli ; premier passage complet mesuré
8 min 05 s, téléchargement inclus), fenetres.csv (3 132
snapshots, traits par canal + 4 contrastes + scores +
baseline), evaluation.csv, evaluation_par_sujet.csv,
dictionnaire_colonnes.csv, telechargements.csv (18 fichiers,
SHA-256), tentatives_acces.csv (18/18 HTTP 200 première
tentative), evaluation_gardee.json + stdout/stderr,
evaluation_gardee_refus_fuite_groupe.json (premier passage,
correction d'encodage documentée), resultats.json,
analyse_stdout.log, MANIFEST_SHA256.txt vérifié par
sha256sum -c. Recalcul indépendant des AUC depuis fenetres.csv
identique à resultats.json. Privé, rien publié.
