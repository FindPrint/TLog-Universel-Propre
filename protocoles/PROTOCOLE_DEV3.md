# Dev3 — calibrer chaque ancre sur son échelle (2026-12-27, avant runs)
Sur le mot de Zackary. Privé, original intact, copie monolithe seulement.

## Bras A — échelles d'ancres
Données : atlas S70 + réserves phase C (138 séries, 29 champs déjà
calculés, lecture seule). Calibration sur les systèmes de l'atlas,
validation sur les réserves, jamais l'inverse, aucun choix après réserves.
Par champ et par classe C1 saturation / C2 criticité / C3 divergence /
C4 null : distribution par régime connu, échelle empirique (médiane,
IQR, percentiles), transformation en score calibré par ancre
(percentile dans la distribution de référence de l'ancre).
Questions gelées :
1. Après calibration par ancre, chaque classe sépare-t-elle mieux SON
   régime (C1 confinement, C2 critique, C3 divergence Lyapunov) sur les
   réserves qu'en d brut ? AUC avant/après par classe.
2. Référence commune : le seuil de d qui sépare les régimes, par champ,
   se concentre-t-il autour d'une valeur commune après calibration, ou
   reste-t-il dispersé ? Distribution des seuils optimaux par champ,
   test si 4 est dans l'intervalle central, sans forcer 4.
3. Vecteur de tension calibré : les trois ancres calibrées lisent-elles
   saturation/divergence/criticité séparément sur les réserves ?
Constantes de calibration livrées en JSON pour intégration section 22.

## Bras B — cassure v3 nuls IAAFT
Dans la copie, section 22 : pn_cassure_v3 = v2 + nul IAAFT des résidus
(spectre et distribution préservés) en plus des blocs, décision
deltaBIC>10 et p_iaaft<0,05 et p_bloc<0,05. Anciennes versions témoins
dormants intacts. Recalibration cellules AR et sigmoid raide et marche
n=121/178, mêmes portes : fausses ≤5 %, puissance marche 1 sigma ≥80 %
à n>=178, n=121 rapporté. Intégration des constantes du bras A si
livrées avant la fin du bras B, sinon section 22 sans constantes et
intégration reportée nommément.
