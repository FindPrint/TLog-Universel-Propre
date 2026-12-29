# Incident d'implémentation, avant toute batterie
Premier lancement: le zip UCI PAMAP2 contient un zip imbriqué
(PAMAP2_Dataset.zip); le runner cherchait les .dat au premier niveau,
0 tâche, crash avant toute batterie et avant tout résultat.
Correction: ouvrir le zip imbriqué. Protocole gelé inchangé
(3f21a156...), portes inchangées, aucun résultat vu.
