# Amendement w intervalle géométrique — ajout Zackary 2026-12-30 05:13 EST
Daté avant tout jugement w et avant lecture des résultats du bras 1
(encore en calcul) et du bras 2 (protocole non encore gelé).
Affirmations apportées à retester indépendamment, non acceptées
telles quelles. Aucune intégration théorie/code sans porte ci-dessous
tenue. Séquence inchangée: bras 1 autre nature, bras 2, puis w.

## Définitions gelées
Grille d'échelles croissante b_0 < b_1 < ... < b_k, poids géométrique
d'intervalle w_i = ln(b_{i+1} / b_i). Pour une observation f_i
constante par intervalle (ici f_i = d_i - d_c), intégrale
logarithmique I = somme_i f_i w_i. Décomposition signée:
T+ = somme des f_i w_i positifs, T- = somme des f_i w_i négatifs
(signée, <= 0), net = T+ + T-, séquence = liste ordonnée des f_i w_i.
Comparateurs: moyenne naïve des f_i, et net seul.

## Test synthétique à vérité connue, graines neuves
512 grilles irrégulières: graines 2026129401..2026129412 par blocs de
grille générées par rng numpy PCG64 graine 2026129400, bornes =
exp(cumsum de pas log-uniformes dans [0,05 ; 0,8]), 5 à 12 intervalles,
f_i tirés normaux centrés échelle 1. Subdivision: chaque intervalle
coupé en 2 à 4 sous-intervalles de même f_i, bornes intérieures
log-uniformes. Portes:
- invariance: |I_subdivisée - I| <= 1e-12 x (1 + |I|) sur 512/512.
- moyenne naïve: proportion de grilles où la moyenne naïve change de
  plus de 1e-9 après subdivision, rapportée telle quelle; affirmation
  512/512 vérifiée ou réfutée, pas exigée pour la porte d'invariance.
- limite nommée: pour f lisse échantillonnée au milieu d'intervalle,
  l'invariance exacte n'est pas attendue; écart rapporté en descriptif,
  aucune prétention d'exactitude hors constant par morceaux.
Trajectoires construites, d_c = 4, deux intervalles de même poids
ln(2): d = 3 puis 5; d = 5 puis 3; d = 4 constant. Portes:
net = 0 à 1e-12 près dans les trois cas; T+ et T- non nuls et opposés
dans les deux premiers, nuls dans le constant; séquences opposées
l'une de l'autre, ordre conservé et distingué du net seul.

## Réel réservé, si applicable
Sur cellules des bras 1 et 2: d(w) = médiane CorrelationD2 état bas
par unité réservée aux échelles w = n x pas dans {512, 1024, 2048}
(bruit ajouté 0 seulement), d_c = médiane calibration de d(2048)
état bas du bras, intervalles [512,1024] et [1024,2048] de poids ln(2),
f_i = d(borne gauche) - d_c. Rapport par unité: T+, T-, net, séquence.
Ambiguïté du net seul: unité où T+ > 0,01 et T- < -0,01 et
|net| <= 0,25 x (T+ - T-). Descriptif par bras, jamais moyenné.

## Porte d'intégration
Route descriptive seulement si: invariance synthétique tenue,
décomposition trajectoires tenue, ET ambiguïté du net seul >= 10 %
des unités réservées évaluables dans chaque bras. Alors la route
mixes-locaux, si elle est intégrée par ailleurs, rapporte aussi
T+, T-, net et séquence comme champs descriptifs séparés, jamais un
verdict. Sinon candidate nommée, aucune entrée théorie/code pour
w_i. L'exactitude mathématique constant-par-morceaux seule ne suffit
pas à intégrer: il faut l'utilité mesurée sur réel réservé.
