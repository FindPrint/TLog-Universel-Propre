# Rapport — terrain périodicité, aéroports BTS 2019→2020

**Verdict d'abord.** La périodicité sépare bien les types d'unités
déclarés a priori, la reproduction et le gain passent leurs portes,
mais la porte complète n'est pas tenue: **15 sélections contre
≥ 20 exigées**, toutes en périodicité haute. Aucune intégration,
monolithe 2.15.0 et théorie C1–C8 inchangés. Référence 4, T_log
loi, régime et prédiction non démontrés.

En simple: les hubs ont bien une périodicité beaucoup plus forte
que les nonhubs, les paires calibrées localement se reproduisent
fort sur des aéroports neufs et le conditionnement ajoute un gain
mesuré — mais il ne se sélectionne pas assez de paires en
calibration pour la porte complète gelée, qui ne se déplace pas
après lecture.

## Chiffres

- Sélection aveugle sur métadonnée FAA CY2019 seulement: 403 hubs
  parsés (62 L/M, 267 N), 40 L/M + 40 N retenus, calibration
  20 L/M + 20 N, réservés neufs 20 L/M + 20 N, hub S exclu d'avance.
- Éligibilité tenue de justesse: **34/40 calibration, 37/40
  réservés** (porte ≥ 34/40). Inéligibles: 9 nonhubs sans départs
  de compagnies rapportantes suffisants (séries constantes ou
  fenêtres absentes: AKN, AKW, ALS, ALW, ANI, ART, BFI, BHB, BID).
- **3 408 batteries** (71 aéroports éligibles × 48).
- Sélections calibration seulement: **15** (porte ≥ 20 non tenue),
  5 en bruit0_périodicité haute, 10 en bruit positif_périodicité
  haute, **aucune en périodicité basse**.
- Réservés neufs: **1 219/1 405 = 0,867616** signes opposés
  (porte 0,60 tenue), hors strate **0,822258** (3 702
  cellules-paires), gain **+0,045357** (porte +0,03 tenue),
  34 aéroports réservés évaluables (porte ≥ 28 tenue),
  1 405 cellules-paires (porte ≥ 200 tenue).
- Par strate réservée: bruit0_perhaut 414/487 = 0,850103;
  bruitpos_perhaut 805/918 = 0,876906.
- **Périodicité par type (test de la raison a priori):** médiane
  niveau 0 L/M 0,337 en calibration et 0,321 en réservés, fraction
  de cellules périodicité haute 0,963 et 0,971; nonhubs médiane
  0,118 et 0,102, fraction haute 0,601 et 0,505. La séparation des
  types est réelle mais les nonhubs éligibles restent souvent
  au-dessus du seuil 0,10: la strate basse ne sélectionne aucune
  paire au critère gelé (≥ 60 cellules, ≥ 75 % opposées).

## Lecture bornée

Troisième terrain de suite où reproduction et gain passent mais
la porte complète échoue sur le nombre de sélections (vélo 19,
aéroports 15) ou le gain (WISDM, crypto). La calibration locale
se reproduit; le conditionnement apporte parfois; la porte
complète gelée reste exigeante et n'est pas déplacée. Unités
corrélées (même pandémie, mêmes compagnies), domaines nommés,
aucun transfert sans recalibration, aucun motif universel.

## Provenance et incidents

BTS Reporting Carrier On-Time Performance, fichiers mensuels
PREZIP officiels 2019–2020 (24 fichiers) et PDF FAA CY2019
enplanements/hub, total 608 730 712 octets, SHA-256 et tailles
par fichier dans aeroports_meta.json, données publiques fédérales
US, attribution BTS/FAA, brut non redistribué et supprimé
localement après agrégation. Observable: départs programmés
horaires ln(1+compte), vols annulés comptés comme programmés.
Protocole gelé 656d4785 avant valeurs (HEAD seulement).
Amendement transport curl avant batteries (IncompleteRead
urllib). Redémarrage machine pendant les batteries, aucun signe
lu, relance identique, éligibilité reproduite 34/40 et 37/40.
