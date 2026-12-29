# Addendum v2.11.1 — carte linéaire, séparation réponse/dynamique, nul paramétrique persistant

En simple : trois idées ont été testées en protocole gelé (règles écrites
avant les calculs, systèmes réservés jamais vus pendant la calibration).
Les trois sont **non tenues**. Rien n'est intégré : le monolithe 2.11.0
(16 006 lignes, SHA-256
`364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`)
est intact, la théorie C1–C8 est inchangée. Référence 4, T_log comme loi,
régime et prédiction restent non démontrés. Publier un échec propre fait
partie de la méthode : chaque nombre ci-dessous est rejouable depuis les
fichiers de ce dossier.

## Verdicts chiffrés

1. **Carte linéaire / non linéaire / mixte** (`rapports/RAPPORT_CARTE_LINEAIRE.md`)
   — non tenue. Vote des familles sur la dynamique : exactitude équilibrée
   0,351 (porte ≥ 0,60 ; hasard 0,333). Faux « non linéaire/mixte » sur
   dynamique linéaire : 84,6 % (porte ≤ 25 %). La réponse observée non
   linéaire est confondue avec la dynamique : c'est exactement la
   confusion que la carte voulait séparer.
2. **Séparation réponse observée / dynamique réelle**
   (`rapports/RAPPORT_SEPARATION_REPONSE_DYNAMIQUE.md`) — non tenue.
   Réponse déclarée puis retirée par les rangs (gaussianisation) :
   les faux « non linéaire/mixte » sur dynamique linéaire à réponse
   monotone tombent à 40,0 % (autre banc, direction seulement), mais le
   vote des familles reste à 0,417 (porte ≥ 0,60, abstention comptée
   comme erreur). IAAFT après séparation : AUC 0,830 (porte ≥ 0,70 tenue)
   — un nul qui discrimine, pas un classifieur trois classes.
3. **Nul paramétrique régime persistant**
   (`rapports/RAPPORT_NUL_PARAMETRIQUE_PERSISTANT.md`) — non tenue.
   Modèle Markov-switching AR(1) estimé sur la pré-période déclarée seule :
   puissance longue F 54,8 % / C 46,2 % (porte ≥ 50 % pour F **et** C),
   fausses longues 5,7 % tenues, fausses courtes 11,1 % (F) / 13,3 % (C)
   (porte ≤ 7,5 %). Le silence des blocs n/4 est rompu en longue série ;
   la route générale n'est pas tenue.

## Contenu et reproduction

- `rapports/` (et copies à la racine, chemins `../../` des manifestes de lots) : les trois rapports complets (verdict, portes gelées,
  confusion, limites nommées, suite possible sous protocole neuf).
- `checkpoints/carte_lineaire/` : protocole gelé, erratum avant run,
  `runner.py`, `analyse.py`, `resultats.json`, 126 records individuels,
  manifeste SHA-256 du lot.
- `checkpoints/separation_reponse_dynamique/` : idem, 126 records.
- `checkpoints/nul_parametrique_persistant/` : protocole gelé,
  `run_nul_parametrique.py`, `resultats.json`, `records.json`
  (3 420 records), `diagnostics.json`, `run.log`, manifeste du lot.
- `PROVENANCE.md` : source, nature des données, production de chaque
  valeur, hachages, ce qui manque.
- `MANIFEST_SHA256.txt` : SHA-256 de chaque fichier de cet addendum
  (sauf lui-même). Vérifier : `sha256sum -c MANIFEST_SHA256.txt`
  depuis ce dossier.
- Rejouer un lot : lire son `PROTOCOLE_GELE.md`, puis lancer son runner
  (graines et paramètres y sont gelés ; les records livrés sont les
  checkpoints individuels du run publié, pas une régénération).

English summary: `README.en.md`. Licence : MIT (voir dépôt).
Dépôt : FindPrint/TLog-Universel-Propre, addendum du 29 décembre 2026,
après l'addendum v2.11.0. Aucune intégration au monolithe.
