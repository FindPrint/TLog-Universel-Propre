# Protocole gelé — V8.40 données réelles, panneau Bonn seul

Gel : 22 décembre 2026, avant tout estimateur sur ces données. Mot de Zackary
le 22 décembre 2026 : « Fait les 4 options proposées », dont l'option 1,
lancer les estimateurs sur les données réelles Bonn. Ce protocole fusionne le
brouillon du 12 décembre 2026 (`PROTOCOLE_BROUILLON_DONNEES_REELLES.md`,
SHA-256 `661e9aca80f4e3742d89f6f6e1d6905730c558ab5dabedfb7d898766119a9427`)
et l'addendum de gel du 13 décembre 2026 (`ADDENDUM_GEL_BONN_2026-12-13.md`),
dont les trois propositions sont adoptées telles quelles. Aucun critère ne
change après ce gel ; toute correction passe par erratum daté.

## En phrases simples

Tout ce que la confrontation a montré jusqu'ici vient de familles simulées.
Question : la confrontation apporte-t-elle encore quelque chose sur des séries
réelles mesurées par un instrument, dont le régime (crise ou pas crise) est
connu indépendamment de nos estimateurs ? Ce que chaque résultat veut dire :
un « apport » dit que, sur ces segments EEG et ce protocole, combiner les
estimateurs en confrontation classe mieux hors échantillon que le meilleur
estimateur seul, au-delà du seuil gelé. Ce que ça ne veut pas dire : ni une
preuve clinique, ni une prédiction de crise chez un patient, ni la validité
de d_ref = 4 ou de T_log. Verdicts en analyse, jamais en prédiction.

## Décisions gelées (addendum du 13 décembre, adoptées)

1. **Panneau : Bonn seul.** CWRU reste secondaire non téléchargé, hors de ce
   protocole ; UCR écartée en primaire.
2. **Filtre : option A, séries brutes sans filtre en primaire.** La sensibilité
   passe-bas 40 Hz (Butterworth ordre 4, zéro-phase) n'est pas dans ce lot ;
   si elle est voulue, ce sera un protocole de suivi séparé, jamais un ajout
   en cours de lot.
3. **Famille primaire de 16 comparaisons** (2 architectures de confrontation
   × 4 représentations × 2 cibles, contre `meilleur_individuel`, Holm) :
   - Cible primaire 1, intra-famille poolée : paires C vs E et D vs E,
     répliques 0–49 entraînement, 50–99 test par paire, évaluation par paire
     et poolée. Réserve écrite : fuite par patient non mesurable (identité du
     patient indisponible).
   - Cible primaire 2, transfert proche poolé : entraînement C vs E → test
     D vs E, et inverse ; évaluation par direction et poolée.
   - Secondaire, hors famille de Holm, rapporté séparément : transfert
     lointain confondu (A/B vs E, le type d'électrode change avec le régime)
     et bras de calibration locale k=10 (10 trajectoires étiquetées par
     régime tirées de l'entraînement seulement). Aucun verdict « apport »
     primaire ne peut venir de ces bras.
4. **Graine bootstrap : 20261222** (date du gel, convention V8.40-B), un seul
   flux `numpy.random.default_rng(20261222)` pour le bootstrap apparié de
   2 000 tirages. Découpage entraînement/test déterministe, sans tirage.
   Perturbations stochastiques : graines déterministes par
   (ensemble, réplique, perturbation) via SHA-256, convention `seed_for`
   héritée de la V8.40-A, préfixe `bonn-pert`.

## Données et provenance

EEG de Bonn, Andrzejak et al. (2001), Phys. Rev. E 64, 061907, Université de
Bonn ; miroir UPF Nonlinear Time Series Analysis lu et téléchargé le
12 décembre 2026. Mesures instrumentales EEG monocanal, 173,61 Hz, segments
de 23,6 s, 4 097 échantillons par fichier mesurés à l'audit (la page annonce
4 096). Ensembles : A (Z.zip, scalp sain yeux ouverts), B (O.zip, scalp yeux
fermés), C (N.zip, intracrânien opposé au foyer, entre crises), D (F.zip,
intracrânien zone épileptogène, entre crises), E (S.zip, intracrânien pendant
crises). Hachages des zip et détail complet : `PROVENANCE.md` du dossier de
préparation, repris dans ce dossier. Amplitude nommée : écart-type moyen
E = 306,57 contre 40,73–65,62 pour A–D ; la représentation `natives` est lue
avec cette réserve, les représentations relatives/calibrées testent la
structure au-delà de l'échelle.

- Unité d'analyse : le segment. Fenêtre primaire : échantillons 1–2 048
  (N = 2 048, comparabilité V8.40-A/B). Fenêtre 2 049–4 096 : sensibilité
  descriptive seulement, jamais trajectoire indépendante, hors de ce lot.
- Ordre des répliques : noms de fichiers triés dans chaque zip, répliques
  0–99 par ensemble ; hachage SHA-256 de chaque fenêtre extraite consigné
  dans les checkpoints.
- Audit bloquant : ré-exécuté au lancement sur les fenêtres extraites
  finales ; 500/500 distinctes exigées, 0 doublon, sinon le lot ne part pas.

## Chaîne héritée, inchangée (V8.40-A/B)

- 7 estimateurs du panneau V8.37 importé sans copie (`campagne_v837.py`,
  classe `Estimators`) : beta, delta_alpha, higuchi, d1_m3, d1_m5, lb_m3,
  lb_m5 ; 11 perturbations de la V8.40-A (`v840a.py` : scale_x10, affine,
  asinh, noise10, noise25, drop10, drop25, permutation, reversal, trend,
  rupture) + série propre = 12 conditions par segment.
  Total : 500 segments × 12 conditions × 7 estimateurs = 42 000 lignes,
  6 000 extractions, checkpoints CSV par ensemble, reprenables, jamais
  d'écrasement.
- Représentations (entraînement seulement) : natives, deltas_bruts,
  deltas_relatifs, reponses_calibrees, définitions du protocole gelé
  V8.40-B du 9 décembre 2026.
- Architectures : meilleur_individuel (CV5 train), meilleure_ancre (CV5),
  confrontation_non_collapsante, superviseur_adaptatif. Modèle : logistique
  L2 λ=1, standardisation train, imputation médiane train + indicateurs.
- Seuil gelé : delta_min = 0,02 nat de logloss. Apport si borne supérieure
  IC95 du bootstrap apparié (2 000 tirages, par trajectoire) < −0,02 ;
  insuffisant si borne inférieure > −0,02 ; sinon non concluant. Holm sur les
  16 comparaisons primaires ; contre meilleure_ancre en secondaire rapporté.
- Refus maintenus : aucun d_null, d_ref, résultante ni T_log. Le code gelé du
  pilote TLog v2.2 et le monolithe V1.3.0 ne sont ni modifiés ni utilisés ici.
- Double exécution GPT : en pause depuis le 14 décembre 2026 (« Continue sans
  gpt ») ; elle ne reprend que sur le mot de Zackary. Ce lot est donc une
  exécution unique ici, nommée comme telle ; la comparaison chiffre par
  chiffre reste due si GPT reprend.

## Publication

Rien n'est publié par ce gel ni par le lancement. Après verdict complet et
sur le mot de Zackary seulement : dépôt structuré FR/EN, protocole, provenance,
checkpoints individuels, résultats agrégés, rapport clair et complet,
MANIFEST_SHA256.txt, zip complet en Release, selon le décret du 8 décembre
2026. Usage des données Bonn : recherche/éducation seulement (mention de la
page source) — les données brutes ne sont pas republiées sans vérifier cette
condition ; pointeurs de téléchargement + hachages au minimum.
