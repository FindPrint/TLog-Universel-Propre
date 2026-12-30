# Amendement acquisition 2 — bras 1 électricité
Date: 2026-12-30 (America/Toronto), avant toute batterie et tout mix.
Deuxième lancement: longueurs été/hiver 0 pour tous les clients,
éligibilité 0/40 et 0/40. Cause: le champ date du fichier est entre
guillemets ("2011-01-01 00:15:00"), le parseur comparait les
10 premiers caractères incluant le guillemet, aucune période gelée
n'était reconnue, aucune valeur de consommation n'a été lue dans les
périodes. Cette éligibilité sur vide est invalide et annulée, pas un
verdict sur le terrain. Correction: retirer le guillemet initial
avant extraction de la date. resultats.json et meta de ce lancement
invalide supprimés avant relance; run.log conservé avec l'incident.
Portes, partage, axe, conditions et seuils inchangés.
