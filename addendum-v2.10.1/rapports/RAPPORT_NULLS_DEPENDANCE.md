# Nuls préservant la dépendance — rapport
28 décembre 2026, décision Zackary 16h38. Privé, rien publié, aucune intégration.

## Verdict
**Non tenu. Aucune intégration, monolithe 2.10.0 intact (`9e542869…`).**
Les nuls par blocs joints coupent massivement les fausses alertes longues,
mais la porte gelée échoue sur quatre points: fausses longues encore
10,2 % (F) / 12,9 % (C) contre 7,5 % exigés, gain AUC négatif, localisation
courte sans amélioration, puissance longue effondrée contre le comparateur.
Le nul achète une partie des fausses alertes en absorbant le signal.

En simple: mélanger la série par blocs qui respectent sa dépendance empêche
l'outil de crier sur du GARCH ou de la mémoire longue stationnaires. Mais le
même mélange contient aussi la cassure quand elle existe, donc l'outil
devient presque muet sur certaines transitions, et un témoin à régimes
persistants crie encore.

## Protocole et provenance
- Protocole gelé avant calcul: `checkpoints/nulls_dependance/PROTOCOLE_GELE.md`,
  SHA-256 `61cd39d8b5f13508fb647d08f1e2e4b8c4f2f2344849532894cf66900c1547a1`.
- Graines neuves évaluation 2026125101, calibration N0 2026125001, nuls 2026125201.
  Systèmes réservés jamais calculés dans les lots flux dérivés / garde effectif.
- Longueurs 40,80,160,320 court; 1280,5120 long. 80 répliques/système/n court,
  40 long. 4 transitions réservées, 6 témoins stationnaires réservés.
- Classe de dépendance déclarée par système; non déclarée = abstention.
  N1 blocs circulaires joints (mêmes indices 2 colonnes, longueur selon classe),
  N2 IAAFT phases communes, N3 hybride déclaré (courte/volatilité->blocs,
  longue->IAAFT), B=49 nuls/série, alerte p<=0,05. Dérivés recalculés par nul.
  N0 comparateur seuil q95 par n seul (le verrou du lot précédent).
- Deux relances avant tout résultat lu, optimisation et parallélisation
  2 processus à graines/mathématiques identiques; aucun seuil déplacé.
- Données 100 % synthétiques générées par le runner; aucune donnée réelle,
  aucun PDAC. Code: `checkpoints/nulls_dependance/run_nulls.py`,
  résultats `resultats.json`, records `records.json`, journal `run.log`.

## Chiffres
AUC / puissance / fausses, poolés:
- Court N0: F 0,433 / 0,068 / 0,168; C 0,437 / 0,054 / 0,148.
- Court N3: A 0,553 / 0,078 / 0,076; F 0,476 / 0,041 / 0,065; C 0,475 / 0,048 / 0,066.
- Long N0: F 0,343 / 0,422 / 0,704; C 0,313 / 0,478 / 0,804.
- Long N1 blocs: F 0,382 / 0,094 / 0,100; C 0,389 / 0,131 / 0,123.
- Long N2 IAAFT: F 0,536 / 0,384 / 0,325; C 0,562 / 0,438 / 0,325.
- Long N3: A 0,475 / 0,084 / 0,127; F 0,383 / 0,094 / 0,102; C 0,384 / 0,131 / 0,129.

Fausses longues par témoin, F puis C, N0 -> N3:
AR(2) oscillant 20,0/26,3 % -> 3,7/6,2 %; Markov 2 états 86,3/100 % ->
38,8/50,0 %; volatilité stochastique 100/100 % -> 3,7/3,7 %;
GARCH2 90,0/88,7 % -> 6,2/5,0 %; mémoire longue d=0,45 90,0/93,8 % ->
2,5/5,0 %; bruit fractionnaire 36,2/73,8 % -> 6,2/7,5 %.
Hors Markov, tous les témoins longs sont <=7,5 % sous N3. Le Markov déclaré
`courte` a une persistance de régime (durée moyenne 25) que les blocs
L=n^(1/3) (17 à n=5120) ne préservent pas: classe sous-déclarée en pratique.

Puissance longue par transition, F, N0 -> N3: asymétrie 10,0 -> 7,5 %;
autocorrélation 57,5 -> 28,7 %; amplitude saisonnière 5,0 -> 1,3 %;
rupture de volatilité 96,3 -> 0,0 %. Le nul par blocs préserve les grappes
de volatilité et contient la rupture mélangée: signal absorbé.

Portes gelées:
1. Fausses N3 <=7,5 % court et long, aucun témoin long >15 %: **échouée**
   (court 6,5/6,6 % tenu; long 10,2/12,9 %, Markov 38,8/50,0 %).
2. Gain AUC F/C contre A >=+0,03 court, >=0 long: **échouée**
   (court -0,077/-0,078; long -0,093/-0,091). Le ratio score/médiane des nuls
   pénalise les dérivés: la cassure gonfle aussi leurs nuls.
3. Localisation: **échouée** en court (ratio 1,02/1,00), tenue en long
   (0,54/0,52, médiane 0,14 contre 0,26 pour A).
4. Puissance N3 pas de baisse >0,10 contre N0: **échouée** en long
   (-0,328 F, -0,347 C); court -0,027/-0,005 tenu.
5. Abstention non déclarée 100 %, couverture déclarée: **tenue**.
6. Avertissement garde: duplication avertie 100 %, F averti 0,05 %, C 0 %: **tenue**.
   La garde effectif fonctionne comme avertissement qualité, pas comme verdict.

## Lecture
- Ce qui est démontré ici: calibrer par série contre des nuls joints
  préservant la dépendance déclarée réduit les fausses alertes longues de
  70-80 % (seuil par n seul, sur ce banc réservé) à 10-13 %, et à <=7,5 %
  sur 5 témoins longs sur 6. GARCH, volatilité stochastique et mémoire
  longue ne sont plus le verrou sous blocs/IAAFT déclarés.
- Ce qui casse: (a) persistance de régime sous-déclarée `courte` non couverte;
  (b) puissance absorbée quand la transition est dans la dépendance même
  que le nul préserve (volatilité); (c) le rang par ratio aux nuls inverse
  le gain des dérivés (AUC F/C <0,5 en long) alors que la localisation
  longue des dérivés reste meilleure. Alerte et rang ne disent pas la même chose.
- IAAFT seul garde plus de puissance longue (38-44 %) mais fausses 32,5 %:
  pas une solution générale.
- Aucune intégration. Suite candidate seulement sous nouveau protocole gelé:
  classe `regime_persistant` déclarée avec blocs >= durée de régime estimée
  ou abstention si persistance non déclarée; score d'alerte séparé du rang
  (p de nul pour alerter, score brut calibré par n et classe pour classer);
  transition de volatilité testée contre nul qui ne préserve pas l'échelle
  post-rupture, ou déclarée hors périmètre. Ne pas recycler ces graines.
- Référence 4, T_log comme loi, régime physique, prédiction: toujours
  non démontrés. Monolithe 2.10.0 SHA `9e542869…` vérifié intact avant/après.
