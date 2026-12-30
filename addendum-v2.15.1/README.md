# Addendum v2.15.1 — confirmation autre domaine, observabilité d(w)

[English](README_EN.md)

**Verdict d'abord.** Aucune porte complète nouvelle tenue, aucune
intégration, monolithe **2.15.0 inchangé** (17 526 lignes, SHA-256
`4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be`,
selftest 27/27), théorie C1–C8 inchangée livrée ensemble.
Référence 4, T_log loi, régime, prédiction, causalité, clinique
non démontrés.

## En simple
Quatre verdicts honnêtes. L'hydrologie de Washington n'était pas
évaluable (33/40 et 30/40 stations, porte 34/40, aucun mix).
d(w) lit les attracteurs déterministes et s'abstient correctement
sans attracteur (4/4), mais échoue sur les fBm : porte A 2–3/5
contre 4/5 exigées, aucun nouveau T_log(w) justifié. La météo du
Minnesota n'était pas évaluable (0/40 et 0/40 : grille horaire
semestrielle trop courte pour la règle de fenêtres, défaut de
dimensionnement constaté avant toute batterie). La crypto Binance
se reproduit très fort sur symboles neufs (0,902351) mais le gain
de conditionnement +0,004107 est sous la porte +0,03 : porte
complète non tenue, plafond hors strate 0,898244.

## Chiffres
- Hydrologie USGS WA : éligibilité 33/40, 30/40, porte ≥ 34/40
  non tenue, 0 batterie, aucun mix. Ni confirmation ni réfutation.
- Observabilité d(w) : porte A w256 2/5, w512 3/5, w1024 3/5,
  w2048 3/5 (exigé ≥ 4/5); porte B abstention 4/4 chaque échelle;
  porte C échelle 3/5 = statique 3/5. fBm non observables.
- Météo Minnesota ASOS : éligibilité 0/40, 0/40, 0 batterie,
  aucun mix, aucun signe lu.
- Crypto Binance spot USDT, rendement log horaire 2021→2023 :
  éligibilité 40/40, 40/40; 3 840 batteries; 26 sélections en
  calibration seulement; réservés neufs 3 262/3 615 = 0,902351;
  hors strate 0,898244; gain +0,004107 < +0,03 non tenu.

## Contenu
- Rapports : hydrologie, observabilité d(w), météo Minnesota,
  crypto Binance.
- `checkpoints/` : protocoles gelés, amendements et incidents
  datés, runners, meta, records/cellules dérivés quand calculés,
  résultats, logs, cache d(w). Brut tiers non redistribué, hashé
  et nommé dans PROVENANCE.md.
- `monolith/` : monolithe 2.15.0 inchangé et modules source.
- `theorie/TLog_theorie_C1_C8.txt` inchangée.
- `MANIFEST_SHA256.txt` : hachages de tous les fichiers de
  l'addendum sauf lui-même.

## Limites
Domaines nommés seulement, aucun transfert sans recalibration,
aucun motif universel démontré, unités corrélées dans chaque
domaine. Données tierces avec attribution, dérivés agrégés
seulement ; MIT pour le code et les textes originaux.
