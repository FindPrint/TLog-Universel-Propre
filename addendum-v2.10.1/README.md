# Addendum v2.10.1 — trois lots après la publication v2.10.0 / Addendum v2.10.1 — three lots after the v2.10.0 publication

Préparé le 28 décembre 2026 au soir. **Rien n'est publié par ce paquet** : il est prêt à publier sur le mot de Zackary, comme addendum au dépôt public FindPrint/TLog-Universel-Propre (v2.10.0, commit 8349bd97, Release v2.10.0). Monolithe 2.10.0 intact, SHA-256 `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`. Aucune intégration dans le monolithe : les trois portes gelées ont échoué, et c'est écrit comme tel.

## En simple / In plain words
Trois idées testées après la publication, trois verdicts honnêtes : les flux dérivés aident à lire mais ne créent pas d'information et n'aident pas assez en série courte ; la garde nombre effectif empêche le gonflement par copies mais ne rend pas le verdict sûr en long ; les nuls préservant la dépendance coupent les fausses alertes longues de 70–80 % à 10–13 %, mais un témoin à régimes persistants crie encore (39–50 %). Référence 4, T_log comme loi, régime et prédiction : toujours non démontrés.

Three ideas tested after publication, three honest verdicts: derived fluxes help reading but create no information and help too little on short series; the effective-number guard prevents copy inflation but does not make long-series verdicts safe; dependence-preserving nulls cut long false alarms from 70–80% to 10–13%, but a persistent-regime witness still cries (39–50%). Reference 4, T_log as a law, regime and prediction: still not demonstrated.

## Les trois lots / The three lots
1. **Flux dérivés court/long** (`rapports/RAPPORT_FLUX_DERIVES_COURT.md`) — Court n≤320 confirmatoire : gain +0,023 AUC, porte +0,03 non tenue. Long n≥1280 : gain +0,135, inverse long terme réfutée sur ce banc. 20 colonnes dérivées = 6,66 flux effectifs en court, 9,11 en long.
2. **Garde nombre effectif** (`rapports/RAPPORT_GARDE_EFFECTIF.md`) — Admission tenue, rejet duplication 100 %, mais fausses longues 33 % (exemples) / 44 % (dérivés) contre 7,5 % exigés. Garde = avertissement qualité, pas verdict.
3. **Nuls préservant la dépendance** (`rapports/RAPPORT_NULLS_DEPENDANCE.md`) — Fausses longues 70–80 % → 10,2 %/12,9 %, porte 7,5 % échouée ; hors Markov persistant, 5 témoins longs sur 6 à ≤7,5 %. Puissance rupture de volatilité 96,3 % → 0 % : le nul absorbe le signal quand la transition est dans la dépendance même. Abstention sans classe déclarée tenue 100 %.

## Comment reproduire / How to reproduce
Chaque lot a son protocole gelé avant calcul, son runner et ses résultats dans `checkpoints/<lot>/` : lire `PROTOCOLE_GELE*.md`, lancer `run_*.py` avec les graines écrites dans le protocole, comparer à `resultats*.json`. Données 100 % synthétiques générées par les runners, aucun réel, aucun PDAC. `MANIFEST_SHA256.txt` couvre chaque fichier du paquet.

## Suite candidate (non lancée) / Candidate next step (not launched)
Classe `regime_persistant` déclarée avec blocs ≥ durée de régime estimée, ou abstention si persistance non déclarée ; alerte par p de nul séparée du rang ; transition de volatilité contre nul adapté ou déclarée hors périmètre. Nouveau protocole gelé, graines neuves, seulement sur décision de Zackary.
