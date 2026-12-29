# Rapport — calibration locale des mixes, second domaine neuf

**Verdict: porte d'éligibilité non tenue sur USC-HAD
(calibration 0/7, réservés 6/7); aucun mix calculé, aucune
intégration, monolithe 2.14.0 et théorie C1-C8 inchangés.
La calibration locale MotionSense 0,829 reste un résultat
d'un seul domaine nommé, non confirmé sur second domaine.**

En simple: avant même de tester les paires, le terrain devait
avoir assez de sujets utilisables des deux côtés. USC-HAD n'en
a pas côté calibration: les essais de course des sujets 1-7
sont trop courts pour les fenêtres gelées les plus longues
(pas 2, n 1024, soit 2 048 échantillons après rejet de 250).
Le protocole gelé disait arrêt dans ce cas, donc arrêt: pas de
batterie, pas de mix, pas de route intégrée. Ce n'est ni une
confirmation ni une réfutation de la calibration locale; c'est
un terrain non évaluable sous ces conditions exactes.

Protocole gelé avant téléchargement `e5b2d4b6...`; amendement
acquisition `239b7a61...` avant éligibilité et toute batterie
(motif de chemin a6t1.mat, incident nommé, portes inchangées).
Terrain neuf USC-HAD (Zhang & Sawchuk 2012, USC SIPI,
MotionNode hanche avant droite, 100 Hz, 14 sujets, assis ->
course), archive officielle SHA-256 `7b9c1ff3...`,
44 583 390 octets, 840 fichiers .mat, brut non redistribué.

## Éligibilité, avant tout mix: non tenue
Calibration sujets 1-7: 0/7 éligibles (porte >= 6/7).
Réservés sujets 8-14: 6/7 éligibles (8, 9, 10, 11, 13, 14;
sujet 12 exclu, course trop courte). Longueurs course
calibration: essais de 1 000 à 2 200 échantillons, sous les
2 298 requis (250 rejetés + 2 048) pour pas 2 / n 1024;
assis calibration aussi trop court chez les sujets 2 et 5
(2 000 échantillons). Détail par sujet dans
`uschad_meta.json` du checkpoint.

## Conséquence
Aucune batterie calculée, aucun mix sélectionné ou testé,
aucune route descriptive intégrée, monolithe 2.14.0
(`d74a705b...`, 17 184 lignes) et théorie C1-C8
(`60717262...`) inchangés et livrés dans l'addendum.
Suite honnête si Zackary veut continuer: second domaine dont
les essais longs sont garantis par la documentation avant gel
(activités ~10 min, sujets nombreux), éligibilité d'abord,
mêmes portes; ou conditions de fenêtres adaptées déclarées
avant tout calcul sur un terrain neuf, jamais après lecture
des longueurs d'un terrain déjà ouvert. Référence 4, T_log
loi, régime, prédiction, causalité, clinique: non démontrés,
inchangés.

Provenance: checkpoints/calibration_locale_second_domaine/
PROVENANCE.md; protocole, amendement, runner, meta
d'éligibilité, resultats.json, manifeste vérifié.
