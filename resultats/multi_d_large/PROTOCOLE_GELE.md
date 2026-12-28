# Protocole gelé — multi-références réel, axe D élargi, 28 décembre 2026

Privé, rien publié. Gelé avant tout calcul de cette campagne.
Aucun seuil déplacé après lecture. Monolithe intact, aucune
intégration : route existante `--multi-references` 2.10.0
utilisée telle quelle.

## Question

Le refus non identifiable du test réel précédent (IC95 dc1
largeur 1,360 primaire, 1,226 secondaire, seuil gelé 1,0,
D=1..3 seulement) se lève-t-il avec un axe D plus riche,
même champ réel, mêmes paires, mêmes années, mêmes seuils ?

## Axe D élargi, déclaré honnêtement

- D n'est pas un nombre d'axes spatiaux inventé. D est
  l'exposant total d'agrégation déclaré : D ∈
  {0 ; 0,5 ; 1 ; 1,5 ; 2 ; 2,5 ; 3}, 7 valeurs contre 3 avant,
  même étendue 0..3 élargie en résolution et en borne basse.
- Construction constante : pour chaque année, anomalies par
  mois calendaire, climatologie calculée dans chaque décennie
  séparément (aucun emprunt A/B). Lissage boîte séparable
  fractionnaire de largeur L = b^(D/3) le long de chaque axe
  (temps, latitude, longitude), volume d'agrégation ~ b^D.
  Noyau boîte fractionnaire : poids = recouvrement de
  [k−0,5 ; k+0,5] avec [−L/2 ; L/2], normalisé. Longitude
  circulaire, latitude et temps en réflexion aux bords de
  l'année. Observable = variance population du champ lissé
  de l'année. À b=1 ou D=0, L=1, ancre non lissée.
- b ∈ {1, 2, 3, 4, 6} comme avant. Condition = année.
- Normalisation déclarée : chaque observable divisée par la
  médiane de ses ancres b=1 du bloc A seulement, facteur
  consigné, aucun emprunt au bloc B.

## Données et provenance

- Même source déjà provenancée : réanalyse ERA5
  (ECMWF/Copernicus) via Open-Meteo, CC BY 4.0, grille
  mensuelle `checkpoints/reel_tlog/donnees/grille_mensuelle.npz`
  SHA-256 e91ee64db6c9ed7307993df2dcac8cc9867063232bd9d93a3d4efd0f3eb59a66,
  provenance complète
  `checkpoints/reel_tlog/donnees/PROVENANCE.md`.
  Nature : réanalyse, pas mesure de station directe.
  Aucun téléchargement nouveau.
- Paire primaire déclarée : u = température, v = vent.
  Paire secondaire : u = température, v = précipitations.
  Aucun choix de paire après lecture.
- Découpage temporel : bloc A années 2000–2009, bloc B
  réservé années 2010–2019, jamais vues en calibration.

## Critères gelés, seuils inchangés

- Primaire TENU si statut route
  `MULTI_REFERENCES_TENUE_DOMAINE_NOMME` aux seuils route
  par défaut inchangés : MAE log B ≤ 0,15, réduction vs
  persistance de l'ancre ≥ 0,20, largeurs IC95 dc ≤ 1,0,
  pentes |s| ≥ 0,05, condition jacobienne ≤ 1e6.
  Statut gradué rapporté tel quel (seuils gelés du module :
  validée MAE ≤ 0,05, R2 ≥ 0,90, réduction ≥ 0,50, IC ≤ 0,30 ;
  fragile 0,15 / 0,50 / 0,20 / 1,0).
- Baselines : persistance de l'ancre (route, hors ancre) ;
  construction précédente D=1..3 rapportée en comparateur
  nommé, pas même grille D, aucune conclusion de supériorité
  sans tenir compte de la construction différente.
- Refus sans opt-in : code 2 attendu.
- Aucune vérité dc réelle : dc1/dc2 rapportées avec IC95 si
  identifiables, null sinon, aucune proximité à 4 exigée ni
  interprétée comme loi.
- Comparaison descriptive des largeurs IC95 à la campagne
  D=1..3 (primaire 1,360/0,438 ; secondaire 1,226/0,594).

## Limites nommées d'avance

Réanalyse et non stations ; D exposant d'agrégation déclaré,
pas dimension spatiale mesurée ; lissage fractionnaire et
réflexion aux bords = construction, artefacts possibles ;
cellules anisotropes (15° lon, 10° lat, 1 mois) ; années
d'une même décennie non indépendantes ; forme normale couplée
imposée comme hypothèse de lecture, pas mécanisme démontré ;
ancres initiales observées exclues des métriques ; 7 valeurs
de D corrélées par construction (même champ lissé), pas 7
mesures indépendantes.
