# Rapport — options w : aucune pondération intégrée, invariance tenue
Date : 2026-12-30 (America/Toronto). Ajouts Zackary 05:04 et
05:13 EST intégrés sans casser la séquence autre nature d'abord :
ordre inchangé, périmètre élargi. Protocole w gelé avant résultats
du bras 1, SHA-256
f80c68d1213a495f41cc45cee5e13db940fd7be599f8d3766b30a49f133f76e0 ;
amendement intervalle gelé avant jugement w, SHA-256
bda64ed3e7709375213f39f420dac00bdc2e2cfbe17a00458535aac7e6e69905.
Aucun scalaire libre ajusté par domaine, aucun poids manuel,
aucune supervision par les réservés, aucun verdict moyenné.

## En simple
Pondérer les cellules par la fenêtre, la redondance, le spectre,
la corrélation, l'observabilité, le support ou le couplage ne
change presque rien : aucun schéma n'ajoute les +0,02 exigés sur
les deux bras. La forme T_log(w) n'est pas tenue sur le banc
synthétique, surtout parce que d(w) est souvent non évaluable.
En revanche, le poids d'intervalle w_i = ln(b_{i+1}/b_i) conserve
exactement l'intégrale quand on subdivise, et la décomposition
signée distingue 3→5 de 5→3 là où le net seul donne 0 partout ;
mais sur le réel réservé, l'ambiguïté du net seul est 0 dans les
deux bras, donc pas d'intégration code/théorie pour w_i non plus :
candidate nommée, exacte mathématiquement, utilité réelle non
démontrée sur ces bras.

## Pondérations W0–W7, proportions réservées
Bras 1 électricité, W0 = 0,867523 : W1 fenêtre 0,866938
(-0,000585), W2 redondance géométrique 0,867078 (-0,000445),
W3 largeur spectrale 0,866842 (-0,000681), W4 longueur de
corrélation 0,868852 (+0,001329), W5 observabilité 0,865759
(-0,001764), W6 support effectif 0,867091 (-0,000432),
W7 couplage mesuré 0,874162 (+0,006639).
Bras 2 parole, W0 = 0,873050 : W1 0,872937 (-0,000113),
W2 0,872718 (-0,000332), W3 0,876122 (+0,003071),
W4 0,867008 (-0,006043), W5 0,874882 (+0,001832),
W6 0,879617 (+0,006566), W7 0,881851 (+0,008801).
Porte gelée : ≥0,60 et ≥W0+0,02 sur chaque bras séparément.
Aucun schéma tenu sur aucun bras au gain exigé ; aucune entrée
théorie/code pour la pondération w. Poids moyens W2 par famille,
descriptifs seulement, jamais verdict moyenné : bras 1 C2 0,916,
C3 0,924, C5 0,938, C6 0,895 ; bras 2 C2 0,883, C3 0,918,
C5 0,906, C6 0,916.

## T_log(w) = (d(w)-d_c) ln(w), banc synthétique neuf
Familles blanc, AR(1) 0,9, marche aléatoire, sinus+bruit ;
calibration et réservés disjoints, échelles 256–2048,
d(w) = médiane CorrelationD2. Résultat : blanc et AR(1)
d_c non évaluable (0/20 calibration à 2048), sinus+bruit
d_c sur 1/20 et 0 série réservée évaluable, marche aléatoire
d_c = 2,767 sur 9/20, 12 séries réservées évaluables,
dispersion médiane T_log(w) 1,258 contre 1,105 pour
(d(w)-d_c) brut : plus dispersée, pas plus stable. Porte
≥3 familles sur 4 et poolé non tenue. Forme non tenue sur ce
banc ; candidate nommée seulement. Limite centrale : le lecteur
d(w) CorrelationD2 s'abstient souvent à ces échelles, donc le
banc juge autant l'observabilité de d que la forme ln(w).
Implémentation : seul le champ CorrelationD2 requis a été
calculé par la même fonction correlation_d2 A2 que la batterie,
égalité vérifiée avant relance ; cache déterministe reprenable
après redémarrages, définitions et graines inchangées.

## w_i = ln(b_{i+1}/b_i), invariance et décomposition signée
512 grilles irrégulières, subdivision constant par morceaux :
écart relatif maximal 7,15e-16, invariance tenue à l'arrondi
près. Moyenne naïve changée sur 510/512 grilles, pas 512/512 :
affirmation apportée réfutée sur ce point précis, rapportée
telle quelle. Pour f lisse échantillonnée au milieu, écart
médian descriptif 0,00415, max 0,01474 : pas d'exactitude hors
constant par morceaux, limite nommée. Trajectoires d_c = 4,
poids ln(2) : 3→5 séquence [-0,693; +0,693], 5→3
[+0,693; -0,693], constant 4 [0; 0] ; net 0 dans les trois cas,
T+ = +0,693 et T- = -0,693 dans les deux trajectoires, ordre
conservé et distingué du net seul : tenue.
Réel réservé : ambiguïté du net seul 0/20 unités évaluables
bras 1 (d_c calibration 3,207) et 0/3 bras 2 (d_c 1,879),
sous la porte 10 % dans chaque bras. Intégration non justifiée ;
w_i reste candidate nommée, aucune entrée théorie/code.

## Verdict w
Aucune option w intégrée. Le monolithe 2.15.0 intègre seulement
la route mixes-locaux justifiée par les bras 1 et 2b. Référence
4, T_log loi, régime, prédiction, causalité, clinique non
démontrés. Détail : checkpoints/w_options/ (protocoles, runner,
resultats.json, cache_d.json, run.log).
