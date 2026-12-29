# Provenance — addendum v2.10.1

- Source : trois lots privés du 28 décembre 2026, lancés sur les décisions de Zackary (flux dérivés 16 h 15, garde nombre effectif 16 h 30, nuls dépendance 16 h 38, heure de Montréal), après la publication v2.10.0 de 15 h 44 (dépôt FindPrint/TLog-Universel-Propre, commit 8349bd97).
- Nature des lignes : données 100 % synthétiques générées par les runners de chaque lot ; aucune donnée réelle, aucun PDAC, aucune mesure instrumentale externe.
- Production des valeurs : protocoles gelés avant calcul (SHA dans chaque rapport), graines neuves par lot, portes écrites avant les résultats, aucun seuil déplacé après lecture.
- Monolithe : 2.10.0 intact avant/après chaque lot, SHA-256 `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`. Aucune intégration.
- Ce qui manque : aucun test sur données réelles pour ces trois lots ; la classe régime persistant n'est pas encore testée ; référence 4, T_log loi, régime et prédiction non démontrés.
- État de publication : paquet préparé en privé le 28 décembre au soir, rien publié. Publication seulement sur le mot de Zackary.
