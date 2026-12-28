# Provenance — réparation 2, votes d'ancres repensés (28 déc. 2026)

Privé, rien publié. 100 % synthétique maison, aucune donnée externe,
aucune conclusion clinique/financière/climatique.

- Source des générateurs et mesures d'étiquette : repris verbatim du
  verrou 2 (`checkpoints/trois_verrous/2_calibration/scripts/`,
  generateurs.py SHA-256 `2aac1130…b6b2ca`, mesures.py `583ff587…ffc29f`,
  identiques ici). Six familles : Ising 2D damier Metropolis, TFIM 1D
  exact éparse, Kuramoto fréquences gaussiennes, branchement immigration
  2, logistique ensemble de conditions initiales, réponse générique
  (saturation exponentielle / sigmoïde / exponentielle normalisée).
  Régimes par fenêtre/observable déclarés au protocole gelé ; étiquette
  vérifiée par profil de pente indépendant du monolithe, jamais par les
  tensions. Lignes = échantillons synthétiques, pas des spécimens mesurés.
- Graines neuves : A 310000+, B 410000+, témoins B 420000+ (plans
  `plan_A.json`/`plan_B.json`), disjointes du verrou 2 et du précédent.
  Tailles disjointes quand le système le permet ; TFIM déterministe.
- Tensions et rangs : monolithe propre 2.3.0 non modifié
  (`monolith/TLog_Universel_Propre.py`, SHA-256 `3d541225…feab5b6`
  avant/après), `ancres_c1_c8(n_null=9, seed=20261229,
  nulls=["permutation","iaaft"])`. Percentiles contre nul calculés par
  le monolithe ; rang de classe = médiane des percentiles de ses champs
  (scripts/ancres.py). Aucune valeur humaine dans les tensions.
- Calibration : dérivée du jeu A seulement, écrite et hachée avant
  génération B (`results/calibration_A.json`, SHA-256
  `b8f2fe8b111ba3720cf6a595ba881476b53fefab51a5af0477828de0fc1d9428`).
- Protocole gelé et haché avant toute génération :
  `PROTOCOLE_GELE.md` SHA-256
  `b481d81ada76c452bae694e91e62b14c4f9a9fa32f5de34b409fce2e267deb11`,
  code gelé par SHA dans le protocole.
- Déviation : redémarrage machine pendant les ancres B (12/66 loggées,
  aucun JSON partiel), relance déterministe mêmes graines/données
  (`DEVIATIONS.md`). Aucune logique ni graine changée.
- Ce qui manque : n_null=9 seulement (résolution de rang 1/9), une
  seule comparaison de règles, étiquettes surge/logistique souvent non
  confirmées, aucune porte complète du monolithe évaluée ici (cascade,
  Holm, anti-bord, garde m hors périmètre), aucun domaine réel.
