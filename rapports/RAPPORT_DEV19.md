# Dev19 — cohérence entre colonnes et stabilité d'échelle
Protocole gelé avant résultats : checkpoints/dev19/PROTOCOLE_DEV19.md
SHA-256 98bb414365c8d48eac641df9fedc9efe862273919b2394ee56060baaa78a34fb
Tests hors monolithe, privé, rien publié, aucune intégration.

## Verdict
**Non tenu comme généralisation. Cohérence + stabilité d'échelle
améliorent dev18 en stochastique et tiennent en lisse, mais les
critères stochastiques gelés échouent. Pas d'intégration.**

Score sans nom de domaine : cohérence des pics de base entre colonnes
(noyau gaussien, échelle 0,10 de l'étendue x) et stabilité des pics
aux fenêtres de lissage 3,5,9,15 (IQR des positions), moyenne
géométrique, médiane pondérée, anti-bord strict 15-85%.
Calibration A TFIM L11 + sigmoïde exacte 6, aucun réglage après.
Test B graines/paramètres neufs : Ising L18, sigmoïde AR avec
bruit/tendance témoins, Kuramoto ; TFIM L12, Landau 1,6,
deux-niveaux 2,1, sigmoïde 8,5. Critères par famille, biais
normalisé : médiane |biais| <= 0,03, RMSE <= 0,06,
RMSE dev19 <= médiane brute.

## Chiffres
Stochastique n=20, médiane |biais| / RMSE :
scan défaut 0,007 / 0,041 ; médiane brute 0,057 / 0,067 ;
qualité dev18 0,099 / 0,173 ; dev19 0,049 / 0,110.
Critères NON TENUS : 0,049 > 0,03, 0,110 > 0,06 et > brute.
Progrès réel contre dev18, insuffisant contre le scan.
Par système dev19 : Ising L18 0,032 / 0,045 (estimations
2,264-2,415 contre Tc 2,269) ; Kuramoto 0,045 / 0,058,
identique à la brute ; sigmoïde AR 0,083 / 0,147, deux graines
collées à 2,181 pour vérités 5,0 et 5,2 : bruit et tendance
témoins peuvent être cohérents entre eux et stables d'échelle,
la cohérence récompense alors le mauvais groupe.
Lisse n=4 : scan 0,119 / 0,238 ; brute 0,020 / 0,081 ;
dev18 0,004 / 0,006 ; dev19 0,004 / 0,006, identique à dev18
sur ces quatre systèmes. Critères TENUS en lisse.
Calibration A dev19 : TFIM L11 0,983, sigmoïde 6,015.

## Lecture honnête
La cohérence entre colonnes ne suffit pas quand les colonnes
témoins partagent un artefact ou quand les flux dérivés votent
en bloc ; la stabilité d'échelle d'un pic de bruit lissé peut
aussi être bonne. Le scan défaut reste le plus robuste en
stochastique, comme dev17 et dev18. Piste nommée, non lancée :
cohérence entre familles indépendantes seulement, ou abstention
quand deux groupes cohérents s'opposent, nouveau protocole gelé,
graines neuves. Limites : 4 systèmes lisses, Kuramoto Kc
approximatif, flux dérivés non indépendants, pooling normalisé.
