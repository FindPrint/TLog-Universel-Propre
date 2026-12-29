# Addendum v2.11.2 — observabilité, Bonn, bell burst, confrontation

En simple : quatre lots testés en protocole gelé (règles écrites avant les
calculs). Un signal positif de domaine nommé (Bonn), trois non tenus.
Aucune intégration : le monolithe 2.11.0 (16 006 lignes, SHA-256
`364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`)
est intact, la théorie C1–C8 est inchangée. Référence 4, T_log comme loi,
régime et prédiction restent non démontrés.

## Verdicts chiffrés

1. **Observabilité et abstention prédictive**
   (`rapports/RAPPORT_OBSERVABILITE_ABSTENTION.md`) — **non tenue**.
   Prédire l'échec du lecteur depuis la qualification seule : AUC risque
   0,496 sur réservés (porte ≥ 0,70), erreur abstenus 43,9 % contre gardés
   48,4 %. L'erreur est portée par l'identité du système, pas par les
   conditions d'observation, pour ce lecteur.
2. **Analyse Bonn, protocole gelé** (`rapports/RAPPORT_BONN_ANALYSE_GELEE.md`)
   — **14 apports sur 16** comparaisons primaires, 2 non concluantes.
   Combiner les estimateurs en confrontation classe mieux hors échantillon
   que le meilleur estimateur seul, au-delà du seuil gelé de 0,02 nat, sur
   ces segments EEG (Andrzejak et al. 2001). Aucune conclusion clinique, ni
   prédiction de crise, ni diagnostic. Fuite par patient non mesurable,
   nommée. Données brutes Bonn non republiées (voir PROVENANCE.md).
3. **Bell-peak burst de moyenne seulement**
   (`rapports/RAPPORT_BELL_BURST_MOYENNE.md`) — **non tenu**.
   Localisation réparée (zone contient le centre 98,8 %), mais fausses
   alertes réservées 8,75 % (porte ≤ 7,5 %) et puissance 67,2 %
   (porte ≥ 80 %).
4. **Confrontation, généralisation réservée**
   (`rapports/RAPPORT_CONFRONTATION_GENERALISATION.md`) — **non tenue**.
   L'apport Bonn ne se transporte pas tel quel à 4 paires synthétiques
   nouvelles : 2 apports / 12 par paire, poolé `natives` apport
   (−0,085 nat) mais `deltas` insuffisants (+0,033 / +0,024) —
   renversement par rapport à Bonn. Aucune intégration, aucune proposition
   d'intégration.

## Contenu et reproduction

- `rapports/` (et copies à la racine) : les quatre rapports complets.
- `checkpoints/observabilite_abstention/` : protocole gelé, runner,
  480 records individuels, résultats, manifeste du lot.
- `checkpoints/bonn_analyse_gelee/` : protocole gelé Bonn, provenance,
  runner d'analyse, comparaisons, résultats, manifeste du lot. Les
  checkpoints estimateurs du 22 déc. (42 000 lignes) et les données brutes
  ne sont pas republiés ici ; leurs hachages sont dans le rapport et
  `resultats.json`.
- `checkpoints/bell_burst_moyenne/` : protocole gelé, runner,
  576 records, résultats, manifeste du lot.
- `checkpoints/confrontation_generalisation/` : protocole gelé + 2 errata
  gelés avant résultats, runner, 8 cellules estimateurs + meta,
  comparaisons, résultats, manifeste du lot.
- `PROVENANCE.md` : source, nature des données, production de chaque
  valeur, hachages, ce qui manque.
- `MANIFEST_SHA256.txt` : SHA-256 de chaque fichier de cet addendum
  (sauf lui-même). Vérifier : `sha256sum -c MANIFEST_SHA256.txt`.
- Rejouer un lot : lire son `PROTOCOLE_GELE.md`, puis lancer son runner
  (graines et paramètres gelés ; les records livrés sont les checkpoints
  du run publié, pas une régénération).

English summary: `README.en.md`. Licence : MIT (voir dépôt).
Dépôt : FindPrint/TLog-Universel-Propre, addendum du 29 décembre 2026,
après l'addendum v2.11.1. Aucune intégration au monolithe.
