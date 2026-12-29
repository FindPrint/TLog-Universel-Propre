# Amendement avant toute batterie — fenêtres PAMAP2
Date: 2026-12-29. Le protocole gelé 3f21a156 exigeait des offsets
rep*2*need, soit >15 000 échantillons étiquetés running par sujet:
0 sujet éligible, 0 batterie calculée, aucun résultat vu (seul le
compte d'éligibilité). Amendement d'implémentation, portes/strates/
paires/axe inchangés: offsets déterministes rep*256 échantillons
(fenêtres distinctes, chevauchement possible nommé), rejet initial
1000 conservé, décalage NaN par 256. Éligibilité: segment étiqueté
>= 1000 + need + 512 pour chaque cellule.
