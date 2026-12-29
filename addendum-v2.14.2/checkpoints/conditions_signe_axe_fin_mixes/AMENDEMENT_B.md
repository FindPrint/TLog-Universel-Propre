# Amendement bras B — avant tout calcul de batterie du bras B
2026-12-29. Le protocole gelé a268a0f2 supposait un premier segment
contigu d'au moins 2298 échantillons par activité. Vérification des seuls
comptes d'étiquettes (aucune batterie B calculée, aucun résultat B vu):
chaque sujet/activité compte exactement 3072 échantillons, mais le
premier segment contigu stairs du sujet 7 est interrompu (262 restants
après rejet de 250). Correction d'implémentation déclarée: prendre les
échantillons portant l'étiquette dans l'ordre du fichier, rejeter les
250 premiers, puis 4 fenêtres de 512 non chevauchantes. Portes, axe,
partage sujets et estimateurs inchangés.
