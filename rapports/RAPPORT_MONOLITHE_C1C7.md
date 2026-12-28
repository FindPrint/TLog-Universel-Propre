# Nouveau monolithe C1-C7 — 27 décembre 2026
Demande de Zackary 14 h 01. Privé, rien publié, tests hors monolithe.
Original V3.2.4 intact f89401dc... début/fin.
Copie 49e600b6... 22 471 lignes -> f7d86e2f... 22 692 lignes.
Théorie TLog_theorie_C1_C7.txt SHA 342d4c5f... embarquée verbatim
constante THEORY_C1_C7, vérifiée par autotest.

## Section 27, route --private-ancres-c1c7
Qualification d'abord ; si non qualifié, classes non calculées.
C1 confinement mesures directes dev8, C2 rugosité champs ancienne
C1, C3 transition ancienne C2, C4 ralentissement lag1/tau/variance,
C5 complexité ancienne C3, C6 chaos ancienne C4, C7 nulls rang
optionnel --n-null (défaut 0), vecteur tension C1-C7, scores nommés
C1/C4 sans médiane hétérogène, aucun verdict régime, carte en tête
mise à jour C1-C7. Autotest 6/6.

## Exemple Ising bin200 colonne m
Qualifié. Tension C1 0,745 / C2 1,104 / C3 1,818 / C4 log tau
3,475 (tau 32,31, lag1 0,983) / C5 1,500 / C6 0,845 / C7 null.
Avec --n-null 3 blanc graine 20261227 : rang C7 calculé, coût
4 batteries. Fichiers checkpoints/monolithe_c1c7/exemple_*.json.

## Équivalence routes existantes, graines fixes
--private-ancres identique avant/après. --capabilities ne diffère
que par la nouvelle route et le nouvel autotest. --private-
qualification ne diffère que par l'empreinte canonique source.
Limites : C3/C4 validation dev8 non tenue/non concluante, référence
4 et T_log non démontrés, anciennes routes C1-C5 conservées.
