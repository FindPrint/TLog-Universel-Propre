# Gouvernance monolithe — audit autre IA retesté et corrigé

2026-12-27 23 h 05, sur le mot de Zackary. Privé, rien publié.
Upload et copie avant correction identiques :
`4c7ff9c26be0ccaa1fe3da57beee3dcffa2551d716c11a8a3e2d632dd0f20b1b`,
26 119 lignes. Upload intact après correction.
Copie corrigée : 26 467 lignes,
SHA-256 `edb626ce0c2b52d4e9ada702f5adb3573249c01a0561782ed06cc3a7a9566ce8`,
version privée unique `3.12.0-private-gouvernance`.

## Retest indépendant de l'avis

Tient : `--verify` code 1, théorie et registre vérifiés,
`sections_verified` et sceau complet faux. Aiguillage avec NaN
dans une autre colonne : `LECTURE`, estimation produite,
`noise_ratio: NaN`, qualification vraie. En-têtes dupliqués
fusionnés silencieusement. C1 dépendant de l'origine : sur notre
série témoin, moins-log-ratio d'étendue −0,693, translatée de
+100 : −0,010 (l'avis annonçait −0,351 sur sa série ; écart de
série, défaut confirmé). Marqueur section 35 sans BEGIN.
Collisions de noms C1-C8 entre registres, médiane de classe
hétérogène, qualification non transmise (n_null, ordre,
échangeabilité), filtrage silencieux des non-finis, code retour
0 non qualifié C1-C7/C1-C8, constantes calibrées sans provenance
dans les sorties, rang saturé effacé : tous confirmés par lecture
ou exécution.

## Corrections, section 36 et fuites fermées

1. `--private-verify` : verdict deux étages `core_verified`
   (théorie, registre, sections 01-19) et
   `private_layer_verified` (sections 20-36, marqueurs, sceau
   canonique privé). L'ancien `--verify` global reste, son faux
   est expliqué dans la sortie : sceau parent ne couvrant pas la
   couche greffée, pas une corruption du noyau. Marqueur 35
   corrigé en BEGIN.
2. Version privée unique portée par chaque sortie privée, avec
   `monolithe_sha256` du fichier entier et version de route
   d'origine conservée.
3. `schema_id` et `schema_classes` dans chaque sortie privée :
   legacy C1-C5, C1-C7, C1-C8 et rang distingués explicitement.
4. Qualification avant toute route privée lisant un tableau
   (enveloppe section 36) : en-têtes dupliqués refusés, non-finis
   dans n'importe quelle colonne bloquants, nul permutation sans
   échangeabilité IID explicite refusé, ordre et n_null transmis
   C1-C7/C1-C8, code retour 2 si non qualifié. Filtrage
   silencieux des non-finis retiré des fonctions privées
   ancres/C5/rang : refus nommé. Aiguillage : NaN ou doublon =
   `NON_QUALIFIE`, plus d'estimation.
5. C1 : excursion invariante par translation, écart maximal à la
   médiane de chaque moitié. Aucune origine à déclarer.
6. Médiane de classe renommée
   `indice_descriptif_non_commensurable`, note de composition
   variable ; champs et rangs gardés, vecteur de tension étiqueté
   par ce renommage.
7. Rang saturé : `RANG_CENSURE_SATURE`, valeur conservée et
   interprétée comme information censurée, plus effacée.
8. `calibrations_provenance` dans chaque sortie privée : seuil
   bruit aiguillage dev20, anti-bord, cassure lag-1, traits de
   rang dev15, garde m, chacun avec domaine de validité.

## Tests

Autotests privés : aiguillage 5/5, anti-bord 15/15, C1-C7 6/6,
C1-C8 7/7, garde m 9/9, gouvernance 6/6, hybride 10/10,
v6.2 11/11, mono-feature 14/14, dev2 5/5, dev3 4/4, dev6 5/5,
cassure v4 5/5, F3 scores 10/10, trois verdicts 4/4,
qualification 5/5, rang 15/15. `--private-verify` code 0,
`CORE_ET_PRIVE_VERIFIES`. Doublon aiguillage code 2, série
courte C1-C8 code 2 avec schema_id. Équivalence ancres sinus :
champs identiques avant/après, seul C1 change, par la correction
d'invariance voulue.

Limites : le sceau privé prouve l'intégrité des octets, pas
l'authenticité ni la science. Théorie toujours non démontrée,
référence 4 et T_log non démontrés, prédiction non démontrée.
