# Provenance — addendum v2.11.3, protocole v2.3 + Lorenz plafond (29 décembre 2026)

## Source et nature des données

- **Protocole v2.3, quatre bras A/B/C/D**, gelé avant tout run le
  29 décembre 2026 à partir de la proposition du 22 décembre 2026
  (`076c90d1...`). Fichier gelé : `checkpoints/protocole_v23/PROTOCOLE_GELE_V23.md`,
  SHA-256 `955778d12048d5931c2f76259e67bc9f7b0e03fb8fba9fef613fbddb5225d962`.
  Erratum gelé avant la première cellule (chemins absolus du runner,
  0 checkpoint produit au premier lancement échoué) :
  `ERRATUM_GELE_V23.md`, SHA-256
  `e9b8da9156c344e1e4e1fe71c63353226872585b958cc083d19d0e785936fe47`.
  Hachages du gel : `GEL_SHA256.txt` (SHA-256
  `f744009dd11978bebf37c28aa4c63a2718c5696c20d342156fbf8c1ec46f70ff`).
- **Données 100 % synthétiques, vérité par construction** : aucune
  donnée réelle, aucun mot humain, aucune mesure instrumentale externe.
  Séries et nuages générés par `run_v23.py` (SHA-256
  `886999ff6aab05e928bde0b7216b22615576cec4f1ba3d3dcc55f1812f660214`)
  avec graines gelées ; chaque checkpoint JSON individuel (655 cellules)
  porte sa graine et le SHA-256 de la série/nuage généré. Analyse par
  `analyse_v23.py` (SHA-256
  `f1724eb6084322547ab657fc93b5bb60876c9d85c6f084f3bcb27e211a5b1710`),
  résultats agrégés `resultats.json` (SHA-256
  `b985c14f3560305319445e7615374ddde7f7242b4a4ac8f81c481e2a1b512343`).
- **Instrument inchangé** : code pilote v2.2 `8c7d229f...` et monolithe
  V1.3.0 `880cfb6d...` (voir rapport) ; bootstrap cube optimisé exact
  par noyau C `cube_hist.c` (SHA-256
  `b51c3f1719c305642b4c4a97956cb9446e8fc775f333683b4e20e00d80c60e95`),
  concordance vérifiée contre l'original avant gel (cube4 n = 2 000,
  B = 20 : fréquence 0,85 = 0,85, valeurs à 1e-12). Comptes gelés :
  bootstrap série B = 200, cube B = 100, substituts B_sub = 19
  (résolution de fréquence 0,005/0,01, limite nommée, portes
  inchangées). Exécution locale, 2 travailleurs reprenables, ~25 min
  mural mesurées ; logs texte `run_w0.log` / `run_w1.log` inclus.
- **Rapport** : `rapports/RAPPORT_PROTOCOLE_V23.md` (copies à la racine
  de l'addendum et dans `checkpoints/protocole_v23/`), SHA-256
  `f64c5d705c4156111bb614f80152b40cb6e05e43489c93213aa4087ea7e4e4d3`.

## Verdicts exacts (critères gelés, voir rapport pour le détail)

- **B tenu** : cube4 criticité 20/20 à n = 8 000, d_plateau 3,81–4,15,
  fréquences 0,96–1,00 ; cube3 saturation 20/20 ; cube5 0 criticité.
- **A échec** : Lorenz plateau 2/20 à n = 8 000, 0/20 à n = 20 000,
  succès 0/20 ; k = 0/120 faux régime sur les nuls longs.
- **C échec, 2/4** : séparation (AUC 1,000) et non-circularité tenues ;
  invariance (pente +0,036/doublement, IC95 exclut 0) et calibration
  (MAE pondérée 0,592 contre 0,171, −246 %) échouées.
- **D non concluant** : biais sinus +0,13 à +0,23 aux trois périodes
  hors pic, pic période 50 × n = 2 000 à +0,34 redescendant à n = 8 000.
- **Aucune intégration.** Monolithe 2.11.0 intact, SHA-256
  `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`.
  Référence 4, T_log comme loi, régime et prédiction non démontrés.

## Exclusions nommées

- `cube_hist.so` (binaire ELF compilé localement) **exclu** du snapshot
  UTF-8 : le source `cube_hist.c` est inclus, recompilation par
  `gcc -O3 -shared -fPIC -o cube_hist.so cube_hist.c`.
- `__pycache__/` (bytecode Python) exclu.
- Le runner gelé contient des chemins absolus de la machine d'origine
  (voir `ERRATUM_GELE_V23.md`) : publié tel quel pour fidélité au gel,
  à adapter localement avant rejeu.

## Ce qui manque, nommé

- **Lorenz plafond de plongement** : protocole gelé avant tout run
  `checkpoints/lorenz_plafond/PROTOCOLE_GELE_LORENZ_PLAFOND.md`,
  SHA-256 `082aab5fa0b304a3cc38f61f248ab9417a3c0fc618c295686030d417031301dd` ;
  runner et noyau gelés dans `GEL_SHA256.txt` du lot. Données 100 %
  synthétiques (Lorenz RK4, bruit blanc, AR(1), IAAFT), graines neuves
  3000–3019, 85 checkpoints individuels avec graine et SHA-256 de série.
  Un seul changement vs bras A : 1 968 vecteurs, stride fixe 10.
  Noyau `slope_fast.c` même formule exacte que `_correlation_slope`,
  concordance smoke graine 9999 écart maximal 5,3e-15. Verdict :
  plateau 1/20, succès 0/20, k = 0/60, IAAFT 95/95 sans plateau,
  non tenu, aucune intégration. `slope_fast.so` binaire exclu du
  snapshot UTF-8, source inclus.
- Double exécution GPT en pause depuis le 14 décembre 2026 : pas de
  seconde exécution indépendante de ce lot.
- B réduits vs pilote (résolution de fréquence cube 0,01) : limite
  nommée au rapport, la conclusion B n'en dépend pas.
