# Rapport section 37 — gouvernance d'exécution (2026-12-27 23h18)

Audit autre IA retesté indépendamment, puis corrigé. Privé, rien
publié. Original V3.2.4 intact
`f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464`.
Copie avant : 26 467 lignes `edb626ce…`. Copie après :
**27 445 lignes, SHA-256
`a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`,
version `3.13.0-private-gouvernance-section37`**, sceau privé
section 37 `6bbe3a3d…` recalculé.

## Retest des affirmations

Toutes confirmées sur la copie 3.12.0 avant correction :
`--inp` calculait sur en-têtes dupliqués (rc 0) là où `--input`
refusait (rc 2) ; `--out` produisait un fichier sans schema_id ni
version à jour ; `--private-c5` défaut = 20 tirages dont
permutation sans IID (rc 0) ; `--private-v62` défaut C7 5 tirages
dont permutation (rc 0) ; `--private-rang` défaut
`--n-null-rang 10` permutations (rc 0) ; `--private-garde-m
--n-null 2` faux refus permutation alors que blanc/IAAFT (rc 2) ;
`--verify` rc 1 sceau parent ; `--capabilities` en 3.2.4-s62 ;
ancres sans `--column` mesuraient la première colonne ;
anti-bord rang saturé absorbait la référence courte.

## Corrections

1. **Contrat exhaustif 18 routes privées** (`PN37_CONTRATS`) :
   arguments exacts, défauts effectifs, alias de nuls
   (`--n-null-rang`, `--c5-n-null`, `--n-null-tdcnw`), types de
   nuls internes (lien/cassure/next/F3 TDCNW), ordre,
   échangeabilité, schema_id et classes par route. Autotest
   `private_section37` 25/25 : il échoue si une route privée n'a
   pas de contrat ou de schema.
2. **allow_abbrev=False effectif** : parse exact avant la route ;
   `--inp`, `--out` et tout argument inconnu refusés rc 2 sur
   stdout, aucun fichier produit sans gouvernance. `--output`
   exact seul reçoit la sortie gouvernée.
3. **Permutation effective sans IID = refus avant calcul**, avec
   remèdes écrits (déclarer `--exchangeability iid`, désactiver
   les tirages, choisir des nuls sans permutation). Les arguments
   de gouvernance `--order`/`--exchangeability` sont acceptés par
   toutes les routes lisant un tableau.
4. **Ordre `undeclared` par défaut** partout, injecté aux routes
   natives C1-C7/C1-C8 qui supposaient `ordered_time` ;
   dégradation explicite écrite dans la sortie
   (`ordre_non_declare`) pour les lectures temporelles.
5. **Colonne ambiguë refusée** : sans `--column` et plusieurs
   colonnes, refus nommé ; première colonne index nommée
   (step/index/t/time/temps) + une série = résolu et injecté.
   Le contrôle n'est plus mesuré en silence.
6. **Ancres legacy corrigées et étiquetées dormantes** :
   `d_median` supprimé, remplacé par
   `indice_descriptif_non_commensurable` avec note ; `T_log_ancre`
   retiré (None, statut écrit) dans ancres et C5 ; vecteur de
   tension renommé en indices avec `note_vecteur_tension` aussi
   en C1-C7/C1-C8. (d−4)·log(n) ne compare pas des longueurs
   différentes : plus aucun calcul de ce type en route privée
   legacy.
7. **Anti-bord rang en quatre cas** sans absorption : central/
   saturé × référence ≥20/<20. Saturé + référence suffisante =
   `RANG_CENSURE_SATURE` conservé ; référence courte =
   `BORD_NON_EVALUABLE` même saturé. Aucun masquage.
8. **Verify/capabilities deux étages** : `--verify` rc 0
   `CORE_ET_PRIVE_VERIFIES` avec ancien sceau étiqueté legacy ;
   `--verify-legacy` reproduit l'ancien rc 1 tel quel ;
   `--capabilities` porte version privée, SHA, contrats des
   18 routes, `distribution_legacy` étiquetée ;
   `--selftest-unified` rc 0 en gouvernance, échecs legacy
   nommés (`fast.integrity`, S55 `full_source_seal`, S57
   `full_seal`), tout autre échec reste bloquant.
9. **Autotest C1 amplitude doublée** : ratio d'excursion ≈ 2
   asserté, invariance par translation +100 assertée.
10. **Filtrages silencieux fonctionnels refusés** : `pn_f3_scores`,
    garde-m (déclaration, d-par-m, alerte), helpers v6.2 CSD/
    embed/témoins/horizons lèvent sur non-finis.

## Matrice d'acceptation (défauts, sans argument de nul)

`checkpoints/section37/matrice_acceptation.json`. Refus
permutation sans IID rc 2 : cassure-v3, cassure-v4, next, c5,
f3-scores, v62, rang. Preuve sans permutation, rc 0 : ancres,
ancres-calibrees, qualification, ancres-c1c7, garde-m
(blanc/IAAFT), ancres-c1c8, mono-feature, protocole-evenement,
aiguillage, private-verify. Hybride : `DORMANT` rc 2 nommé
(bootstrap/validation croisée, pas de permutation), activation
explicite requise comme avant.
Remèdes vérifiés : c5 `--nulls blanc,iaaft` rc 0, v62
`--n-null 0` rc 0, rang `--n-null-rang 0` ne refuse plus pour
permutation (statut anti-bord nommé).

## Tests

Autotests d'extension : 26/28, seuls échecs S55/S57 sceaux
legacy. `private_section37` 25/25, gouvernance 6/6, anti-bord
15/15, rang 15/15. `--selftest-unified` rc 0 gouvernance,
`all_passed` legacy false étiqueté. `--private-verify` rc 0,
noyau 01-19 et couche privée 20-37 vérifiés, contrats
exhaustifs. Compilation OK.

## Limites restantes, nommées

- Changement de comportement voulu : les routes à permutation
  par défaut refusent maintenant sans `--exchangeability iid`.
  C'est le prix de la gouvernance ; les remèdes sont écrits dans
  chaque refus.
- Ordre temporel : dégradation explicite, pas refus, pour les
  lectures descriptives sans déclaration. Une route qui voudrait
  un verdict temporel devrait exiger `ordered_time`.
- Développement en modules + monolithe généré : non fait, le
  monolithe unique reste la demande de Zackary ; le contrat
  exhaustif et le sceau rendent l'audit du fichier unique
  mécanique.
- Théorie, référence 4, T_log, prédiction : toujours non
  démontrés, écrits dans les sorties.
