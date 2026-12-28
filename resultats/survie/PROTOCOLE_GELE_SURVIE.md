# Protocole gelé — route survie réécriture propre

Date : 2026-12-28, avant tout code de la route et avant intégration.
Privé, rien publié. Archive intacte `a17b6068…`, monolithe propre
2.6.0 `20a125c3…` au départ.

## Provenance et périmètre

- Source de la candidate : audit du monolithe externe V3
  (`RAPPORT_FIGURES_AUTO.md`, section V3/survie ;
  `checkpoints/figures_auto/audit_v3/RAPPORT_AUDIT_V3.md` §5.1).
  Verdict d'audit : ne pas adopter, ne rien copier tel quel ; seule
  famille candidate `--survie` après réécriture propre.
- Réécriture depuis la spécification durée/événement seulement :
  aucun code externe copié, aucun nom de domaine, aucune constante
  calibrée sans provenance.
- Défauts V3 à ne pas reproduire, nommés : verdicts codés
  (`EFFET_GROUPE_DETECTE…`, faux `DIVERGENCE_METHODES_SIGNAL` sur
  nul), absence de gouvernance de sortie (`verdict_regime`,
  `prediction`), rupture H(t) sans nul, covariable constante ignorée
  en silence, groupe entré dans Cox sans demande, jalons KM aux
  fractions de t_max, Schoenfeld non mis à l'échelle, compactage
  silencieux du chargeur.
- Nature des données de test : synthétiques à vérité connue,
  générées par le script de test, graines gelées ci-dessous.
  Aucune donnée réelle, aucun domaine, aucune conclusion clinique
  ou diagnostique possible.

## Spécification de la route (opt-in, agnostique domaine)

Route canonique `--survie`, défaut OFF partout ailleurs : aucune
route existante ne l'appelle, sorties existantes inchangées hors
gouvernance (version/schéma/SHA/contrats/capabilities).

Entrées déclarées par l'appelant, jamais devinées :
`--input` CSV, `--duree` colonne, `--evenement` colonne,
`--groupe` colonne optionnelle (modalités texte ou numériques,
jamais encodées en scalaire), `--id` colonne optionnelle,
`--covariables` liste optionnelle de colonnes numériques,
`--groupe-dans-cox` interrupteur explicite (le groupe n'entre
jamais dans Cox sans lui), `--horizon`, `--tau`, `--alpha`
(défaut 0,05, intervalles seulement, aucun verdict au seuil),
`--folds` (défaut 5), `--n-perm` (défaut 0), `--seed` (défaut 0),
`--exchangeability` (gouvernance), `--output`.

Sémantique gelée : une ligne = un individu ; durée ≥ 0 dans l'unité
de l'appelant (non déclarée ici, nommée inconnue) ;
événement = 1 événement observé à la durée, 0 = censure à droite à
la durée. Hypothèse de censure indépendante/non informative :
déclarée, non vérifiable par la route, nommée dans chaque sortie.
Hors périmètre nommés : censure à gauche/intervalle, risques
concurrents, entrée tardive, événements récurrents.

## Qualification avant mesure (refus nommé, code 2, aucune mesure)

Refusés avant tout calcul : en-tête dupliqué/vide, nombre de
colonnes incohérent, ligne vide (jamais compactée ni supprimée),
cellule requise vide, colonne déclarée absente ou réutilisée pour
deux rôles, durée non numérique/non finie/négative, événement hors
{0,1}, covariable non numérique/non finie/constante (jamais ignorée
en silence), groupe à moins de 2 modalités ou modalité vide, id
vide ou doublons d'id, n < 30, événements totaux < 5, horizon ou
tau hors support observé (aucune extrapolation), `--n-perm > 0`
sans `--exchangeability iid` déclaré.
Sans `--id` : doublons d'individus non vérifiables, nommé ;
lignes exactement dupliquées comptées et rapportées, pas refusées
(individus distincts possibles).

Anti-bord / petits groupes, abstentions partielles nommées (pas de
refus global, pas de chiffre silencieux) : groupe avec
n < max(10, ceil(0,05·n)) ou événements < 5 → log-rank et Cox-groupe
en abstention nommée, KM du groupe descriptif étiqueté petit
groupe ; Cox exige événements ≥ 10 par paramètre estimé (garde
descriptive classique événements-par-paramètre, provenance nommée,
pas une constante de domaine) sinon abstention nommée ; jalons KM
avec moins de 10 à risque étiquetés queue fragile ; S(t) jamais
extrapolé au-delà du suivi maximal observé.

## Mesures (descriptives, non certifiées)

- Kaplan-Meier global et par groupe : table par temps d'événement
  (à risque, événements, censurés, S, IC de Greenwood transformé
  log-log au niveau 1−alpha), médiane (premier t avec S ≤ 0,5,
  sinon `null` nommé), jalons S aux quantiles 25/50/75 des durées
  d'événement (pas aux fractions de t_max), RMST jusqu'à tau
  (défaut : plus grand temps d'événement, nommé ; `--tau` déclaré
  sinon, refus si hors support).
- Log-rank si groupe qualifié : statistique chi2, degrés de
  liberté, p asymptotique nommé comme tel ; p par permutation des
  étiquettes de groupe seulement si `--n-perm > 0` et
  échangeabilité IID déclarée, p = (1+k)/(1+n_perm), graine nommée.
  Aucun verdict d'effet codé : statistique, p et lecture
  « association, pas causalité » seulement.
- Cox risques proportionnels, implémentation propre numpy
  justifiée : Newton-Raphson sur vraisemblance partielle, égalités
  par Efron, covariables standardisées en interne et coefficients
  retransformés par unité d'origine, hazard de base de Breslow,
  HR et IC par paramètre, référence des indicatrices de groupe
  nommée (première modalité triée). Non-convergence ou séparation
  (|beta standardisé| divergent) → abstention nommée, aucun HR.
  Résidus de Schoenfeld mis à l'échelle, test par paramètre et
  global (corrélation au rang du temps, approximation chi2 nommée
  comme approximation) ; si p global < alpha déclaré, étiquette
  nommée « risques proportionnels non tenus au seuil déclaré » et
  HR lu comme moyenne temporelle descriptive, jamais diagnostic.
- Baselines simples toujours rapportées : KM global, et
  exponentielle à hazard constant (événements / personne-temps).
- Hors échantillon : plis stratifiés sur l'événement, graine
  déclarée ; Cox réentraîné par pli d'apprentissage seulement.
  Concordance de Harrell hors échantillon (paires comparables
  comptées et nommées) si un modèle à risque existe, sinon
  non-applicable nommée. Brier survie IPCW à l'horizon (déclaré,
  ou médiane des durées d'événement du pli d'apprentissage, nommé,
  aucune fuite du pli test) avec G de censure estimé sur
  l'apprentissage : modèle, baseline KM global et baseline
  exponentielle au même horizon, mêmes plis.
- Gouvernance de sortie sur chaque sortie, refus compris :
  `verdict_regime: null`, `prediction: NON_DEMONTREE` toujours
  dans cette route (aucune porte hors échantillon à domaine nommé
  ici ; une telle porte relèverait d'un protocole externe nommé),
  statut non certifié, `diagnostic: null`, provenance (SHA entrée,
  colonnes déclarées, graine, hypothèse de censure), qualification
  incluse.

## Portes gelées avant résultats (script de test, graines fixes)

1. KM exact calculé à la main (8 sujets) : S et médiane exacts.
2. Exponentiel censuré à effet connu (n=600, taux 0,03 vs 0,01,
   censure uniforme, graine 20261228) : HR groupe dans
   [0,22 ; 0,50] (vrai 1/3), log-rank p < 0,001, concordance hors
   échantillon > 0,60, Brier modèle < Brier baseline KM.
3. Weibull risques proportionnels (forme commune 1,5, échelles
   distinctes, graine 20261229) : HR dans l'intervalle gelé du
   script autour du vrai ratio, médiane KM du groupe de référence
   à ±25 % de la médiane théorique.
4. Témoin négatif groupe (même taux des deux côtés, graine
   20261230) : log-rank p > 0,01 et IC du HR contenant 1 ; aucun
   verdict de divergence ni d'effet dans la sortie.
5. Témoin négatif covariable bruit (graine 20261231) :
   concordance hors échantillon dans [0,42 ; 0,58], Brier modèle
   pas meilleur que baseline KM de plus de 5 % relatif.
6. Courbes croisées construites (graine 20261232) : étiquette
   risques proportionnels non tenus levée.
7. Refus, chacun code 2 sans mesure : doublon d'id, durée
   négative, événement = 2, durée texte/non finie, cellule vide,
   ligne vide (n non compacté), covariable constante, groupe à
   1 modalité, horizon hors support, n < 30, événements < 5,
   permutation sans IID.
8. Groupe trop petit : abstention log-rank nommée, KM global
   présent, aucun chiffre de groupe silencieux.
9. Équivalence routes existantes hors gouvernance : sorties
   avant/après sur entrées synthétiques fixes identiques feuille
   à feuille hors version/schéma/SHA/contrat/capabilities.
10. Anciennes routes toujours refusées code 2 : `--private-ancres`,
    `--f3`, `--blackbox`, abréviation `--surv`.
11. Intégration seulement si 1–10 tiennent : nouvelle partie
    `modules_propre/21_survie.py`, régénération byte-identique,
    version bump, sceau vérifié, autotests incluant survie,
    archive intacte `a17b6068…`. Sinon aucun remplacement du
    livrable et rapport d'échec chiffré.

Ce qui manque, nommé d'avance : pas de bibliothèque de référence
survie installée (lifelines/sksurv absents à l'audit), donc
validation contre vérité synthétique connue et calcul à la main,
pas contre oracle externe ; censure informative, risques
concurrents et validation sur domaine nommé hors périmètre.
