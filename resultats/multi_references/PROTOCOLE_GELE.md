# Protocole gelé — multi-références réel, 28 décembre 2026

Privé, rien publié. Gelé avant tout ajustement réel de la route
`--multi-references` (intégration 2.10.0). Aucun seuil déplacé
après lecture.

## Question

La calibration séparée à deux références, PASS en simulé
(lot C : dc1=3,9998, dc2=3,0000, MAE réservée 0,0161), tient-elle
sur un champ réel multi-échelles, systèmes réservés jamais vus
en calibration ?

## Données et provenance

- Source déjà provenancée : réanalyse ERA5 (ECMWF/Copernicus)
  via Open-Meteo, CC BY 4.0, grille mensuelle
  `checkpoints/reel_tlog/donnees/grille_mensuelle.npz`
  SHA-256 e91ee64db6c9ed7307993df2dcac8cc9867063232bd9d93a3d4efd0f3eb59a66,
  provenance complète `checkpoints/reel_tlog/donnees/PROVENANCE.md`.
  Nature : réanalyse, pas mesure de station directe.
- Construction (script `campagne_reel_multi.py`, écrit avant run) :
  anomalies par mois calendaire, climatologie calculée dans
  chaque décennie séparément (aucun emprunt A/B) ; pour chaque
  année (condition), D=1 longitude, D=2 latitude×longitude,
  D=3 +temps, b ∈ {1,2,3,4,6} cellules, observable = variance
  population des moyennes de blocs non chevauchants de l'année.
- Paire primaire déclarée : u = température, v = vent.
  Paire secondaire réservée : u = température, v = précipitations.
- Normalisation déclarée : chaque observable divisée par la
  médiane de ses valeurs d'ancre (b=1) du bloc A seulement,
  facteur consigné dans les résultats ; construction constante
  A/B, aucun emprunt au bloc B.
- Découpage temporel : bloc A années 2000–2009 (conditions
  2000..2009), bloc B réservé années 2010–2019 (conditions
  2010..2019), jamais vues en calibration.

## Critères gelés

- Primaire TENU si statut route
  `MULTI_REFERENCES_TENUE_DOMAINE_NOMME` (MAE log B ≤ 0,15 et
  réduction vs persistance ≥ 0,20, seuils route déclarés) ;
  statut gradué rapporté tel quel (validée/fragile/non validée,
  seuils gelés du module).
- Refus sans opt-in : code 2 attendu.
- Aucune vérité dc réelle : dc1/dc2 rapportées avec IC95,
  aucune proximité à 4 exigée ni interprétée comme loi.
- Secondaire rapporté tel quel, aucun choix de paire après lecture.

## Limites nommées d'avance

Réanalyse et non stations ; b en cellules anisotropes ; D=1..3
seulement (3 valeurs, identification faible possible) ; années
d'une même décennie non indépendantes ; forme normale couplée
imposée comme hypothèse de lecture, pas mécanisme démontré ;
ancres initiales observées exclues des métriques.
