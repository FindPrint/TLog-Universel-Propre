# Rapport — cohorte externe autre centre (Siena) vs score CHB-MIT figé

## Verdict
Non tenu. Le score calibré à Boston distingue encore événement et far_pre à
Sienne (AUC 0,831, porte ≥ 0,70 passée), mais il fait moins bien que le RMS
seul à Sienne (AUC 0,871) : gain −0,040, alors que la porte gelée exigeait
> +0,03. Aucune intégration, monolithe non modifié, privé, rien publié.

## En simple
On a pris la « recette » apprise sur les EEG d'enfants de Boston, sans y
toucher d'un poil, et on l'a appliquée telle quelle aux EEG d'adultes d'un
autre hôpital, à Sienne en Italie. Elle sépare encore les fenêtres de crise
des fenêtres calmes loin avant la crise. Mais un seul ingrédient simple,
l'amplitude du signal (RMS), sépare encore mieux à Sienne. La recette
complète n'apporte donc rien de plus que l'amplitude dans ce centre
extérieur : c'est exactement ce que la porte gelée devait vérifier, et elle
échoue. Le seuil figé de Boston est aussi mal placé à Sienne : il ne
repère que 26,3 % des fenêtres de crise, en épargnant 98,8 % des fenêtres
calmes. Le classement (AUC) voyage mieux que le seuil.

Guide de lecture : AUC = probabilité qu'une fenêtre de crise tirée au hasard
ait un score plus haut qu'une fenêtre calme tirée au hasard. 0,50 = hasard,
1,00 = séparation parfaite. Sensibilité = part des fenêtres de crise au-dessus
du seuil. Spécificité = part des fenêtres calmes sous le seuil. far_pre =
fenêtres 10 s entre 600 et 120 s avant le début de crise. event = fenêtres
10 s commençant pendant la crise annotée. RMS = amplitude quadratique moyenne
du signal. Aucun de ces nombres ne dit quoi que ce soit de clinique : c'est
une discrimination descriptive entre deux types de fenêtres déjà annotées,
pas un diagnostic et pas une prédiction de crise.

## Protocole et provenance (résumé, détail dans le checkpoint)
Protocole gelé et hashé avant tout téléchargement externe :
`checkpoints/bio_cohorte_externe/PROTOCOLE_GELE.md`, SHA-256
2fda5bf7b1522a340cca78e730d69a02a8c220e2bf1f0219fde9fc0b1b15ca09.
Calibration figée : CHB-MIT (Children's Hospital Boston/MIT, Guttag 2010,
PhysioNet DOI 10.13026/C2K01R, ODC-By-1.0), sujets chb01/02/03/05,
222 fenêtres primaires ; coefficients, standardisation et seuil Youden
(0,15761421083525284) réappris sur cette seule calibration et écrits dans le
protocole gelé. Externe : Siena Scalp EEG Database v1.0.0, Paolo Detti
(2020), Unit of Neurology and Neurophysiology, University of Siena, Italie,
PhysioNet DOI 10.13026/5d4a-j060, licence CC BY 4.0, accès libre sans compte.
EEG instrumental réel 512 Hz, 14 adultes, 47 crises annotées. Détail complet,
hash des téléchargements et anomalies source : `PROVENANCE.md` du checkpoint.

Sélection déterministe gelée : premier événement éligible de chaque sujet
(onset ≥ 600 s, durée ≥ 20 s, segment présent), un par sujet, tous réservés.
Résultat : 14/14 sujets utilisables, aucune exclusion, 771 fenêtres primaires
(99 event, 672 far_pre) plus 168 peri_pre livrées hors primaire, 0 fenêtre
non finie. Canaux EEG officiels de la liste Siena seulement (29 par sujet,
19 pour PN10), décimation 512 → 256 Hz sans filtre comme gelé, traits et
formules exactes du code CHB-MIT, aucun réglage externe d'aucune sorte.

## Chiffres
- AUC externe score figé : 0,831 (porte ≥ 0,70 : passée)
- AUC externe baseline RMS : 0,871 ; gain du score : −0,040
  (porte > RMS + 0,03 : échouée, il fallait > 0,901)
- AUC externe baseline line length : 0,783
- Seuil figé 0,1576 : sensibilité 26,3 % (26/99), spécificité 98,8 %
  (664/672). Score médian externe : far_pre 0,013, event 0,058, sous le
  seuil de Boston — le niveau absolu du score ne voyage pas, même si le
  classement reste bon.
- Rappel même centre (CHB-MIT réservés, rapport précédent) : score 0,886,
  RMS 0,864, gain +0,022 déjà sous la porte. À Sienne le score baisse
  (0,886 → 0,831) pendant que le RMS monte (0,864 → 0,871).

Par sujet (AUC score / RMS / line length ; sensibilité/spécificité au seuil
figé ; fenêtres event/far_pre) :
- PN00 : 0,860 / 0,938 / 0,955 ; 0,0 % / 97,9 % ; 7/48
- PN01 : 1,000 / 0,986 / 0,743 ; 16,7 % / 100 % ; 6/48
- PN03 : 0,979 / 0,970 / 0,988 ; 66,7 % / 100 % ; 12/48
- PN05 : 0,984 / 0,792 / 0,536 ; 0,0 % / 100 % ; 4/48
- PN06 : 0,765 / 0,994 / 1,000 ; 0,0 % / 100 % ; 7/48
- PN07 : 0,810 / 0,923 / 0,994 ; 14,3 % / 97,9 % ; 7/48
- PN09 : 0,799 / 0,792 / 0,693 ; 0,0 % / 100 % ; 8/48
- PN10 : 0,997 / 0,991 / 0,878 ; 85,7 % / 100 % ; 7/48
- PN11 : 0,903 / 0,941 / 0,715 ; 33,3 % / 95,8 % ; 6/48
- PN12 : 0,491 / 1,000 / 1,000 ; 0,0 % / 100 % ; 7/48
- PN13 : 0,933 / 0,621 / 0,300 ; 0,0 % / 100 % ; 5/48
- PN14 : 0,083 / 0,903 / 1,000 ; 0,0 % / 95,8 % ; 3/48
- PN16 : 0,681 / 0,913 / 0,918 ; 38,5 % / 95,8 % ; 13/48
- PN17 : 0,973 / 0,982 / 0,890 ; 42,9 % / 100 % ; 7/48

Hétérogénéité réelle : 11/14 sujets à AUC score ≥ 0,70, mais PN14 inversé
(0,083, seulement 3 fenêtres event) et PN12 au hasard (0,491) alors que leur
RMS sépare presque parfaitement (0,903 et 1,000). Le score ne bat le RMS que
chez 7/14 sujets. Le RMS par sujet ne descend jamais sous 0,792.

## Lecture descriptive post-hoc (ne change pas le verdict, aucun réglage)
Médianes far_pre externes vs calibration Boston : mobilité de Hjorth 0,489
contre 0,315 et zero-cross 0,129 contre 0,094 — plus hautes à Sienne dans les
deux phases, alors que leurs poids calibrés sont négatifs ; band_ratio des
fenêtres event 0,279 à Sienne contre 0,399 en calibration, entropie spectrale
event 0,703 contre 0,772. Les traits de forme/fréquence ne se transportent
pas comme l'amplitude entre ces deux centres/populations (adultes vs
enfants, montage et matériel différents, décimation sans filtre). C'est une
description après coup, pas une réparation : choisir maintenant un score
« amplitude seule » sur ces résultats et le déclarer tenu serait du
surajustement ; cela ne pourrait se tester que sous nouveau protocole gelé
sur une cohorte encore neuve.

## Limites
Un événement par sujet, fenêtres corrélées intra-sujet : l'AUC poolée n'est
pas une preuve au niveau patient. Téléchargement partiel par plages
d'octets (segments supprimés après extraction, hash et plages conservés,
retéléchargeables à l'identique). Aucune conclusion clinique, aucun
diagnostic, aucune prédiction de crise. Référence 4, T_log loi, régime et
prédiction toujours non démontrés.

## Fichiers
Checkpoint `checkpoints/bio_cohorte_externe/` : PROTOCOLE_GELE.md (+ .sha256),
PROVENANCE.md, analyse.py, evenements_externes.csv (47 événements, éligibilité
et sélection), fenetres_externes.csv (939 fenêtres, traits + score figé),
dictionnaire_colonnes.csv, telechargements.csv (plages et hash),
resultats.json, run_log.txt, data_raw/ (métadonnées officielles conservées,
segments bruts supprimés comme déclaré), MANIFEST_SHA256.txt vérifié.
