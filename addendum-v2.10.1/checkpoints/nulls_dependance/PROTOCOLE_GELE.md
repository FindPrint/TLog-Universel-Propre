# Protocole gelé — nuls préservant la dépendance
Date: 2026-12-28 16h38 EST, avant tout calcul du lot. Privé, rien publié.
Décision Zackary 16h38: tester les nuls préservant la dépendance, protocole gelé.

## Question
Le verrou du lot garde-effectif (fausses alertes longues 33,1 % F / 44,4 % C
sous seuil q95 calibré par n seul, GARCH 62,5/81,7 %, mémoire longue
62,1/80,4 %) se lève-t-il si le score est calibré par série contre des nuls
qui préservent la dépendance déclarée, au lieu d'un seuil par longueur seul ?
La garde nombre effectif devient avertissement qualité des flux, pas verdict.
Abstention obligatoire si la classe de dépendance n'est pas déclarée.

## Méthode candidate (gelée)
- L'utilisateur fournit 2 flux de base et DÉCLARE la classe de dépendance:
  `courte`, `longue`, `volatilite`, ou non déclarée -> abstention, aucun score.
- Ensembles: A base 2 flux; F exemples fixes 9 flux 5 familles; C 20 dérivés
  5 familles (recettes étiquetées des lots précédents, jamais créées par le
  pipeline, familles un vote). Score: cassure au-delà du lisse, résidualisation
  base lisse fixe, scan marche splits 0,15..0,85, comme les lots précédents.
- Nuls par série, B=49, appliqués aux 2 flux de base JOINTEMENT (mêmes indices
  de blocs / mêmes phases pour les 2 colonnes, corrélation croisée préservée),
  puis dérivés recalculés sur chaque nul:
  - N1 blocs: bootstrap circulaire par blocs joints, longueur de bloc selon
    classe déclarée: courte L=max(4,round(n^(1/3))); volatilite L=max(10,round(n/20));
    longue L=max(20,round(n/8)).
  - N2 IAAFT: randomisation de phases communes aux 2 colonnes (spectre et
    co-spectre préservés) + remappage de rang sur les marginales observées,
    3 itérations.
  - N3 hybride déclaré: courte->N1, volatilite->N1 blocs longs, longue->N2.
- Alerte si p=(1+#{score nul >= score observé})/(B+1) <= 0,05.
  Rang pour AUC: score standardisé observé / médiane des scores nuls.
- Garde effectif (d_eff>=3, moyenne |r|<=0,75, familles>=3) rapportée comme
  avertissement qualité seulement; elle ne bloque ni n'autorise l'alerte.
  Duplication D rapportée en contrôle négatif d'avertissement.
- Comparateur N0: seuil q95 par n seul calibré sur témoins ar/trend/sigmoid/
  periodic graines de calibration distinctes (reproduction du verrou).

## Banc, graines neuves, systèmes réservés
Longueurs n=40,80,160,320 court; 1280,5120 long.
Répliques: 80 par système/n en court, 40 en long. Graines évaluation 2026125101.
Calibration N0: graines 2026125001, 160 séries/système/n.
Transitions réservées (jamais calculées dans les lots flux/garde), classe déclarée:
- skew_change (courte): asymétrie change à mi-parcours, moyenne/variance tenues.
- lag_change (courte): autocorrélation lag1 0,15 -> 0,75 à mi-parcours.
- seasonal_amp (courte): amplitude saisonnière 0,2 -> 1,0 à mi-parcours.
- vol_break (volatilite): échelle GARCH-like 0,7 -> 1,4 à mi-parcours.
Témoins stationnaires réservés, classe déclarée:
- ar2_osc (courte): AR(2) oscillant stationnaire.
- markov_switch (courte): chaîne de Markov 2 états stationnaire, moyennes +-0,8.
- stochvol (volatilite): volatilité stochastique log-AR stationnaire.
- garch2 (volatilite): GARCH(1,1) paramètres différents du lot garde.
- longmem2 (longue): mémoire longue d=0,45 synthèse spectrale.
- frac_noise (longue): bruit fractionnaire d=0,30, autre graine/paramètre.
Abstention: chaque série aussi évaluée classe non déclarée -> abstention 100% exigée.

## Portes d'intégration, toutes requises
1. Fausses alertes N3 <=7,5% court ET long poolés, pour F et pour C,
   et aucun témoin individuel >15% en long pour F et C.
2. Gain AUC N3 (F ou C) contre A même méthode >=+0,03 court, >=0,00 long.
3. Localisation médiane N3 (F ou C) améliore A d'au moins 10% en court,
   ne dégrade pas >10% en long.
4. Puissance N3 au seuil p<=0,05: pas de baisse >0,10 contre N0 en court ni long
   (le nul ne doit pas acheter les fausses alertes en tuant la détection).
5. Abstention classe non déclarée = 100%; couverture déclarée >=95%.
6. Avertissement garde: duplication D avertie >=95% (d_eff<3 ou |r|>0,75 ou
   familles<3), F/C avertis <=20%.
Si une porte échoue: aucune intégration, monolithe 2.10.0 intact, avertissement
qualité et exemples seulement. Référence 4, T_log loi, régime, prédiction:
non démontrés quoi qu'il arrive dans ce lot.
