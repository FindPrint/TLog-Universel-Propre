# Dev17 — score de rang comme produit, pas alarme (2026-12-27)
# Protocole gelé AVANT validation (go Zackary 21h51)

Privé, rien publié. Original V3.2.4 intact f89401dc...
Contexte : dev15-3, le rang transfère entre domaines (AUC médiane
0,776, 6/6 >= 0,735), l'alarme au seuil 0,5 casse 0/6. Dev16 :
cascades mono-colonne transfèrent moins (0,597). Produit retenu :
un score de rang 0-100, jamais une alarme, jamais un régime.

## Produit (section 33, route --private-rang)
Qualification d'abord (pn_qualification) sur la série lue et, si
fournie, sur la référence ; non qualifié = aucun score, aucune ancre.
Période courante = dernière fenêtre de la série (fenêtre demandée
240 par défaut, adaptée et nommée si la série est plus courte).
Référence, au choix de l'appelant :
  (a) domaine de référence fourni (--reference-input) : fenêtres
      glissantes de même longueur dans la série de référence ;
  (b) sinon fenêtre passée causale : fenêtres glissantes entièrement
      avant le début de la période courante, aucun point courant ou
      futur dans la référence.
Traits représentants gelés (ceux qui transféraient en dev15) :
  C2 saturation-rugosité = Higuchi (sens +),
  C4 criticité-ralentissement = lag-1 (sens -, lag-1 bas = plus haut),
  C6 chaos = SampleEn (sens +).
Ancres C1-C8 de la période courante à côté du score (n_null optionnel).
Score : traits orientés standardisés par moyenne/écart-type de la
référence seulement, composite = moyenne des z orientés disponibles
(trait d'écart-type nul ou non fini exclu, nommé) ; rang = percentile
midrank du composite courant parmi les composites de référence,
0-100. Interprétation unique autorisée : « période plus haute que
X % des périodes de référence sur ce composite » (plus risquée au
sens de l'événement de volatilité dev15, par construction).
Sortie : alarme = None, verdict_regime = None, prediction =
NON_DEMONTREE, conclusion_clinique = None, toujours.

## Validation (domaines dev15, aucun réglage après lecture)
Données : checkpoints/dev15/3_transfert/traits_positions.csv
(887 positions, traits et événement de volatilité gelés dev15 ;
climat 94/6 événements, solaire 512/33, finance 281/31).
Note d'estimateur : la validation réutilise les valeurs de traits
dev15 (résidus détendancés/désaisonnalisés, Higuchi kmax=10,
SampleEn lissée) ; la route du monolithe calcule les mêmes
représentants natifs (higuchi_fd, sample_entropy, lag-1) sur la
période fournie, sans détendance imposée. La formule de score
validée est celle de la route ; l'écart de variante est nommé.
Calibration quantile A -> test B, 6 paires ordonnées, inverses
inclus : référence = toutes les positions de A (moyenne/écart-type
et distribution des composites de A seulement), rang de chaque
position de B contre A, aucun réglage sur B.
Mesures par paire : AUC du rang contre l'événement B ;
couverture quantile : fraction de B avec rang <= 50/80/90/95
(cible nominale 50/80/90/95 % si B ressemblait à A ; l'écart est
une mesure de décalage de distribution, pas une alarme) ;
taux d'événement B par bande de rang [0,50) [50,80) [80,90)
[90,100] (descriptif).
Critères écrits AVANT résultats : produit de rang tenu si
médiane AUC_B >= 0,70 ET au moins 4/6 paires AUC_B >= 0,70.
Couverture rapportée sans critère d'alarme : un rang contre un
domaine de référence différent n'a pas à couvrir nominalement.
Aucun recyclage : ni trait, ni sens, ni formule, ni critère ne
change après lecture. Sens/spec d'alarme non calculés : ce n'est
pas le produit.
Limites nommées avant : fenêtres chevauchantes, positions
dépendantes, AUC descriptifs sans IC ni p-value ; événement par
construction, pas vérité terrain ; climat 6 événements ; un
représentant par classe ; ne démontre ni régime, ni référence 4,
ni T_log, ni prédiction clinique/financière/climatique.
