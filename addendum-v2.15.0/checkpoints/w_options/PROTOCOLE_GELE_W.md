# Protocole gelé — options w agnostiques (ajout Zackary 2026-12-30 05:04 EST)
Gelé avant lecture des résultats du bras 1 (électricité, autre nature,
en cours) et avant le protocole du bras 2. Séquence inchangée: bras 1
autre nature d'abord, bras 2 reproduction locale ensuite, options w
jugées après sur les cellules des deux bras + un banc synthétique
neuf. Périmètre élargi, ordre non changé.
Interdit: scalaire libre multiplicatif ou additif ajusté par domaine,
poids manuels par domaine, supervision par les réservés, moyenne des
verdicts entre schémas ou entre bras. Tout poids est dérivé sans
supervision de la calibration disjointe du bras concerné ou de
conditions mesurées déclarées, gelé ici avant réservés.

## A. w comme pondération des cellules-paires sélectionnées
Appliqué séparément au bras 1 et au bras 2, sur les paires x strates
sélectionnées en calibration par le protocole de chaque bras, cellules
réservées évaluables seulement. Baseline W0: poids 1, proportion non
pondérée de signes opposés (le résultat principal de chaque bras).
Chaque schéma donne une proportion pondérée réservée, rapportée à côté
de W0, jamais moyennée avec un autre schéma.
- W1 fenêtre/échelle: poids cellule = ln(n x pas) / ln(1024),
  n et pas déclarés de la cellule. Aucun paramètre ajusté.
- W2 poids flux par redondance géométrique: sur cellules calibration
  du bras, vecteur d'effets standardisés par estimateur; redondance
  d'un estimateur = moyenne des |corrélations de Pearson| avec les
  27 autres estimateurs numériques; poids estimateur =
  1 / (1 + redondance); poids paire = racine du produit. Dérivé sans
  supervision, calibration seulement, jamais manuel par domaine.
  Lecture classes: rapport descriptif des poids moyens par famille
  C2/C3/C5/C6, aucun verdict de famille moyenné.
- W3 largeur spectrale effective: poids cellule = entropie spectrale
  état bas, bornée [0,05 ; 1].
- W4 longueur de corrélation: tau = 1 / (1 - lag1 borné [-0,95;0,95])
  état bas; poids cellule = ln(1+tau) / ln(21), borné [0,05 ; 1].
- W5 observabilité/fiabilité: fraction réactive de chaque estimateur
  sur cellules calibration; poids paire = racine du produit.
- W6 support effectif: fraction évaluable calibration de la
  paire x strate = n_cal / nombre de cellules calibration dans la
  strate; poids paire = cette fraction.
- W7 couplage mesuré: proportion opposée calibration de la
  paire x strate; poids paire = cette proportion.
Porte d'intégration d'un schéma: proportion pondérée >= 0,60 ET
>= W0 + 0,02 sur le bras 1 ET sur le bras 2 séparément. Un schéma
tenu sur un seul bras = candidate nommée, aucune intégration. Aucun
schéma tenu = aucune entrée théorie/code pour w pondération.
Lecture bornée: une pondération qui tient dirait que repondérer les
cellules-paires par cette quantité mesurée améliore la lecture
réservée dans ces deux domaines nommés; ni loi universelle, ni
régime, prédiction, causalité, clinique, référence 4/T_log.

## B. w fenêtre dans T_log(w) = (d(w) - d_c) ln(w), banc synthétique neuf
Question falsifiable: si la forme est juste, T_log(w) doit être plus
stable à travers les échelles w que (d(w) - d_c) sans ln(w), à d_c
calibré disjoint. Banc: 4 familles synthétiques déclarées (bruit
blanc, AR(1) phi=0,9, marche aléatoire cumulée de bruit blanc,
sinus + bruit blanc rapport 1), graines calibration 2026129201..2026129220
par famille, graines réservées neuves 2026129301..2026129320 par
famille, séries n=8192, échelles w = longueurs de fenêtre
{256, 512, 1024, 2048}, segments non chevauchants, d(w) = médiane du
champ CorrelationD2 de la batterie du monolithe 2.14.0 sur les
segments de longueur w. d_c par famille = médiane calibration de
d(2048), gelé avant réservés. Pour chaque série réservée: dispersion
relative à travers w de T_log(w) et de (d(w)-d_c), définie
écart interquartile / (médiane des valeurs absolues + 1e-12).
Porte: médiane réservée de la dispersion de T_log(w) strictement
inférieure à celle de (d(w)-d_c) dans au moins 3 familles sur 4, et
en poolé. Sinon forme non tenue sur ce banc, candidate nommée
seulement, aucune entrée théorie/code. Aucun paramètre caché: w,
familles, graines, d_c et dispersion sont déclarés ici.
Lecture bornée: tenue = stabilité d'échelle compatible avec la forme
sur ce banc synthétique nommé; pas une loi T_log démontrée, pas de
référence 4, pas de régime ni prédiction.

## Publication
Résultats w publiés avec l'ensemble des deux bras, protocoles et
runners inclus, verdicts séparés par schéma et par bras. Intégration
code/théorie seulement si une porte ci-dessus tient; sinon candidates
nommées dans le rapport, monolithe inchangé pour w.
