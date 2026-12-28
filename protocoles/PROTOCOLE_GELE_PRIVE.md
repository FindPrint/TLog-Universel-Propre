# Protocole gelé privé — niveau supérieur (2026-12-27, avant runs)
Ordre de Zackary : tout faire, monolithe principal sans modification,
copie modifiée pour les prochaines versions, reste un monolithe, privé.
Original : TLog_V3_2_4_Universel_Candidate.py SHA-256
f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464,
revérifié en début et en fin. Copie de travail :
monolith/TLog_Private_Next_Monolith.py (même SHA au départ).

## Chantier 1+3 — trois verdicts, cassure vs pente, familles
Ajout dans la copie seulement, section 20, route --private-next.
Sortie toujours trois lignes : LIEN (nul permutation, axe existant),
CASSURE (comparaison de modèles : pente douce spline df4 seule vs
+marche vs +changement de pente, seuil partagé balayé 8–92 %,
décision deltaBIC > 10 ET p permutation des résidus < 0,05, 199 perm),
RÉGIME = NOT_ESTABLISHED toujours. Aucun verdict global SOLIDE.
Familles de flux déclarées, défaut dérivés connus regroupés
(m/abs_m/m2/m4 ; mz2/m4/binder ; energy/e2), agrégation par famille
signes alignés, nombre effectif rapporté. Rotations honnêtes =
rotations entre familles agrégées seulement.
Calibration synthétique à vérité connue avant données réelles :
vérités none / sigmoid raideurs k=2,5,10 / marche 0,5 et 1,0 sigma /
changement de pente ; n=121,178,200,2000 ; 3 familles ; bruit iid
primaire, AR(1) rho=0,5 en sensibilité ; 200 répétitions/cellule ;
graines 20261227+.
Portes : fausses cassures ≤5 % sur none+sigmoid (par n et global),
puissance ≥80 % marche 1,0 sigma, localisation médiane rapportée.
Échec de porte = résultat rapporté, modèle corrigé seulement dans une
nouvelle version nommée avec nouveau protocole, pas de porte déplacée.

## Chantier 2 — calibration Ising
Classique : L=16,32 (L=64 vitesse moyenne), rampes chauffage et
refroidissement, durées 10000 et 40000 pas, graines multiples,
bin200, seuil par scan existant + cassure chantier 1.
Question : biais vs Tc=2,269185 selon vitesse/taille/direction,
extrapolation vitesse zéro. Porte : IC extrapolé contenant Tc et
|biais extrapolé| ≤0,02, sinon biais nommé stable ou instable.
Équilibre Binder L=16,32,64 en vérité externe si faisable dans le lot.
Quantique : TFIM 1D diagonalisation exacte L=12,14,16, h balayé,
hc=1 connu ; seuil et cassure rapportés par taille.

## Chantier 4 — PDAC confirmation à seuil gelé
Seuil TCGA gelé en percentile t0=11,24 % (valeur absolue -0,873 non
transférable entre plateformes), directions des 12 gènes gelées depuis
TCGA (signes d au seuil). Cohortes externes GSE71729, GSE62452, ICGC :
construire PROLIF (médiane MKI67,TOP2A,PCNA,CCNB1) et flux par la
méthode la plus proche documentée, provenance nommée, aucun nouveau
scan de seuil pour le critère principal. Critère : séparation au
percentile gelé dans la direction prévue, effet moyen signé et p par
permutation par cohorte ; scan libre seulement en descriptif secondaire.
Aucune conclusion clinique. Si PROLIF/flux non constructibles proprement
pour une cohorte, le dire et l'exclure nommément, pas d'imputation.

## Règles
Privé, aucune publication, aucun dépôt. Checkpoints reprenables,
temps mesurés, négatifs conservés. F3 témoin dormant, pas de nouveaux
champs. Bonn et v2.3 non lancés (décisions séparées en attente).
Rapport final simple d'abord, chiffres, détail complet, original
revérifié intact à la fin.
