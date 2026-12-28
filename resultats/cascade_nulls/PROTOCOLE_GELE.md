# Protocole gelé — cascade nulls IAAFT, 28 déc. 2026

Écrit avant les runs, aucun réglage après lecture des résultats.
Privé, rien publié. Instrument agnostique : aucun nom de domaine
dans le code ; les noms ci-dessous sont la provenance des données.

## Question descriptive

Le seuil central de la cascade et son score maxsep se placent-ils
hors du nul IAAFT (C8) des flux, sur deux axes ordonnés existants ?
Aucun critère de succès/échec, aucun verdict de régime : lecture
descriptive du rang, du seuil et de sa zone d'instabilité ensemble,
jamais le point seul. Toute vérité externe éventuelle n'est
comparée qu'après coup, hors pipeline, à titre descriptif.

## Données existantes, provenance

Copies du retest du 27 déc. 2026,
`~/workspace/tlog-archive-retest-2026-12-27/data/`, manifeste
`MANIFEST.json` (SHA-256 du manifeste
`c6d28e278cd9c287c011ce80707073ea2e485c6694acd4eda71c252c74995436`) :

1. `ising_classique_rampe_bin200.csv`, n = 200, contrôle
   `temperature`, flux `m,abs_m,energy,m2,m4`, SHA-256
   `a633a02951584e2f7d7921478ce5c95c69a6e9b38144d7ef0e6a23c2952b541e`.
   Lignes = bins de température d'une rampe simulée 32×32 agrégée
   (rapport mono-feature du 27 déc.), pas un temps.
2. `ising_classique_rampe.csv`, n = 20 000, mêmes colonnes,
   SHA-256
   `508ba5750a32265dfb1fb9a4228585dbb724ee3991195ee1d66a3baf30dc544f`.
   Rampe complète non agrégée, même provenance.
3. `ising_quantique_tfim4x4.csv`, n = 121, contrôle `h`, flux
   `E0_per_site,gap,mz2,m4,binder,ent_entropy,mx`, SHA-256
   `bda101ebc588021f951cee1b4b04e22b508b2cae08c0b08034c2124e6f20b78d`.
   Lignes = valeurs du champ d'un système 4×4 diagonalisé, pas un
   temps. Ce qui manque : générateur et paramètres exacts non
   rejoués ici, fichier pris tel quel.

## Paramètres gelés

Monolithe propre 2.2.0, route `--cascade`, familles par défaut
(dérivés connus regroupés), graine 20261228, `--nulls iaaft`
(C8 seul ; la garde m, sans blanc sélectionné, doit sortir
`REFUSEE_SANS_C7` si une candidate existe — conséquence nommée de
la sélection, pas un échec du run), échangeabilité non déclarée
(aucune permutation brute), anti-bord strict (pas de
`--descriptive-bord`), pas d'échantillonnage non déclaré
(dégradation `PAS_NON_DECLARE` attendue et nommée).

- bin200 et TFIM 4×4 : `--n-null 39` (résolution p = 1/40),
  `--n-boot 200`.
- rampe complète : `--n-null 19` (résolution p = 1/20),
  `--n-boot 20`, bornée par le coût du scan sur 20 000 lignes ;
  si le run dépasse 900 s, il est arrêté et nommé non terminé,
  sans changer les paramètres des deux autres.

## Lecture gelée

Pour chaque run, rapporter ensemble : statut anti-bord du seuil
central, seuil central (contrôle et %), zone d'instabilité
multi-fenêtres, score maxsep réel, rang IAAFT du score
(percentile, p empirique sup, qualification), rang IAAFT du seuil
% contre les seuils nulls évaluables, nombre de seuils nulls au
bord, familles utilisées. Un rang hors nul dit seulement que le
score dépasse les tirages IAAFT des flux à axe fixé ; il ne
démontre ni régime, ni référence 4, ni T_log, ni prédiction.
