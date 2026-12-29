# Provenance — addendum v2.11.1 (29 décembre 2026)

## Source
- Dépôt public : FindPrint/TLog-Universel-Propre (GitHub), dossier
  `addendum-v2.11.1/`, publié après l'addendum v2.11.0 sur décision de
  Zackary Drasse-Ménard (« publier après science », 29 décembre 2026).
- Idée carte linéaire/non linéaire/mixte : apportée par Zackary (autre
  IA), retestée ici en protocole gelé, aucun code copié.
- Séparation réponse/dynamique et nul paramétrique : suites conçues
  après les verdicts précédents, chacune sous protocole gelé neuf.

## Nature des données
- Les trois lots sont **simulés** : vérité par construction (systèmes
  générés par les runners, graines gelées dans les protocoles).
  Aucune donnée réelle, aucune mesure instrumentale, aucun mot humain
  comme étiquette dans ces trois lots.
- Carte : 18 systèmes connus × 4 graines (72) + 18 réservés × 3 (54),
  n=3200. Séparation : même forme, systèmes et graines distincts,
  36 réservés scorables + 18 abstentions de conception.
  Nul paramétrique : 1 140 séries, 3 420 records A/F/C,
  n=80/320/1280/5120, systèmes réservés à paramètres neufs.
- Chaque valeur publiée vient du runner du lot (code livré) lu par
  l'analyse du lot ; les records individuels sont les checkpoints du
  run, pas une régénération après coup.

## Hachages et gel
- Protocoles gelés avant calcul, SHA-256 dans chaque lot
  (`PROTOCOLE_GELE.md`, fichiers `.sha256`, errata avant run nommés).
- Manifeste SHA-256 par lot et manifeste global de l'addendum
  (`MANIFEST_SHA256.txt`, vérifiable par `sha256sum -c`).
- Monolithe 2.11.0 inchangé :
  `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`
  (16 006 lignes). Théorie C1–C8 inchangée. Aucune intégration.

## Ce qui manque / limites
- `__pycache__/*.pyc` exclus (binaires régénérables, hors manifestes
  des lots d'origine).
- Réponse dynamique (filtre, hystérésis, saturation avec mémoire) non
  testée ; réponse déclarée, pas détectée ; pré-période propre par
  construction dans le lot paramétrique ; aucune donnée réelle.
- Les rapports d'origine portent la mention « Privé, rien publié »
  datée du run ; ils sont republiés ici tels quels, sans réécriture,
  la présente provenance datant la publication.
