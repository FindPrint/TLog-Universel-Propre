# Rapport — paires opposées réel neuf + ordre calibré

**Verdict: paires opposées NON tenues sur réel neuf (73/240 = 0,304,
porte 0,60); ordre calibré tenu au critère mais dégénéré (Spearman 1,0
sur onsets presque tous égaux). Aucune intégration, monolithe 2.14.0
inchangé.**

En simple: sur l'activité réelle, beaucoup d'estimateurs que l'atlas
synthétique voyait monter tombent en fait. Le motif opposé synthétique
ne transfère pas tel quel. L'ordre, lui, se reproduit parce qu'il est
presque plat: presque tout réagit dès la marche.

## Protocole gelé avant téléchargement
SHA-256 `baba111c...`. MHEALTH (Banos et al. 2014, UCI 319,
DOI 10.24432/C5TW22, CC BY 4.0), jamais utilisé dans cette lignée.
Axe déclaré standing(1) -> walking(4) -> jogging(10) -> running(11),
magnitude accéléromètre cheville gauche, 4 fenêtres de 512 par
sujet/activité, batterie 29 champs, 160 batteries.
Calibration ordre sujets 1-5, réservés sujets 6-10 disjoints.
Motifs: 48 paires opposées de l'atlas synthétique gelé.

## Porte 1 — paires: non tenue
73/240 cellules concordantes = 0,304 < 0,60. Par sujet réservé:
0,25 / 0,19 / 0,42 / 0,25 / 0,42.
Cause lisible dans les signes: LZ76_Witness, SampleEn,
PermutationEntropy, MaxLyapunov (consensus atlas +) tombent chez les
5 sujets réservés; InformationD1, Hurst, MultifractalDeltaAlpha
montent chez les 5. Certaines paires sont concordantes 5/5
(BoxCounting/DFA_Dim contre Hurst/InformationD1/MultifractalDeltaAlpha,
LevinaBickel contre Hurst/MultifractalDeltaAlpha) mais les choisir
après coup serait du surajustement: nommées descriptives seulement,
aucune porte recyclée.

## Porte 2 — ordre calibré: tenue mais dégénérée
Spearman onset calibration->réservé = 1,0 sur 26 estimateurs,
porte 0,50. Mais 23/26 onsets médians valent 1 (dès walking) des deux
côtés, 3 valent 2 (GraphDimension, SpectralR2, HurstRS_Raw): l'ordre
a presque aucune résolution sur 4 niveaux. Tenu au critère gelé,
sans valeur de cascade fine démontrée. Calibration par conditions
reste la voie honnête; il faudra un axe plus fin pour la juger.

## Limites
5 sujets réservés, activités scriptées, session unique, fenêtres
corrélées (indépendance = sujets), CorrelationD2/SpectralDimension
absents partout (absence = qualification, pas zéro).
Référence 4, T_log loi, régime, prédiction, causalité, clinique:
non démontrés, inchangés.

Provenance: checkpoints/paires_reel_ordre_calibre/PROVENANCE.md;
records.csv 160 batteries; cellules_paires.csv 240 cellules;
resultats.json.
