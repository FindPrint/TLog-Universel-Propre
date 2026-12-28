# Dev16 — cascades mono-colonne comme traits de rang (2026-12-27)
Verdict : NON TENU 0/6 paires, médiane AUC_B 0,597 (<0,70 exigé).
Les traits de cascade mono-colonne transfèrent moins bien que les
traits C1-C8 dev15 (médiane AUC 0,776), et les combiner dégrade
(0,756). Prédiction toujours non démontrée, privé, rien publié.

Protocole gelé avant résultats SHA d4029d7f… Domaines/fenêtres/
événement identiques dev15-3 (climat 94 pos/6 évén., solaire
512/33, finance 281/31). Colonnes dérivées nommées non
indépendantes z/diff/|z|/sd roulante, cascade mono 5 seuils par
colonne, 10 traits gelés position/largeur/Cohen/ordre/étalement.
Logistique L2 calibration A, point de fonctionnement Youden sur
A SEUL appliqué à B jamais vu, 6 paires ordonnées.

Cascade : AUC_B 0,582 / 0,612 / 0,669 / 0,460 / 0,631 / 0,471 ;
sens 0,33-0,83, spec 0,41-0,73, aucune paire sens>=0,5 et
spec>=0,8 ensemble. C1-C8 dev15 même Youden A : 0/6 aussi,
médiane AUC 0,776, alarme casse toujours (sens 0 ou spec 0-0,20
sur 5/6 paires). Combiné : 0/6, médiane 0,756.
Univarié cascade orienté A : meilleur cohen_max médiane AUC
0,622 [0,606;0,625] stable mais faible, iqr_positions 0,573,
position/largeur ~0,40-0,49 signe instable.
Lecture : l'ordre et l'étalement des cascades portent un peu de
rang, pas assez ; le signal transférable reste C4/C6/C2 dev15.
Limites : colonnes dérivées, fenêtres chevauchantes, événement
par construction, climat 6 événements, aucune conclusion
clinique/financière/climatique. Détail checkpoints/dev16/.
