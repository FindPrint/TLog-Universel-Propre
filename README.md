# TLog — instrument universel propre (atelier 27–28 décembre 2026)

**Verdict d'abord.** Ce dépôt préparé contient un instrument d'analyse de
séries et de flux, agnostique au domaine, qui refuse proprement quand les
conditions ne sont pas réunies. Le logiciel est prouvé comme logiciel
(autotests, équivalences, régénération). La science — référence 4
universelle, `T_log` comme loi, régime démontré, prédiction — reste
**non démontrée**, et l'instrument l'écrit dans ses sorties
(`verdict_regime = None`, `prediction = NON_DEMONTREE`).

## Lire dans l'ordre
1. `BILAN_COMPLET.md` — page simple, puis détail démontré / échoué / ouvert.
2. `PROVENANCE.md` — sources, nature des lignes, licences, ce qui manque.
3. `docs/REPRODUCTION.md` — démarrer depuis une copie propre, tests chiffrés.
4. `rapports/` — les 67 rapports de campagne (échecs inclus, même niveau).
5. `protocoles/` — protocoles gelés avant résultats.
6. `resultats/` — résultats agrégés et manifestes par campagne.
7. `figures/` — figures micro / méso / macro (lecture humaine, pas preuve).

## Démarrage rapide
```bash
python3 code/TLog_Universel_Propre.py --verify
python3 code/TLog_Universel_Propre.py --capabilities
python3 code/TLog_Universel_Propre.py --selftest   # ~90 s, 23/23 attendu
python3 code/TLog_Universel_Propre.py --theory
```
Dépendances : Python 3.12, numpy, scipy (voir `requirements.txt`).
Version : `2.10.0-universel-propre-multi-references`, 15 743 lignes,
SHA-256 `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`.

## Ce qui n'est pas dans ce dépôt, et pourquoi
- Données PDAC par échantillon et sorties par cohorte : hors dépôt public
  sans relecture licence/consentement (voir `PROVENANCE.md`).
- Gros checkpoints bruts (runs, .npz) : Release zip seulement, exclusions
  nommées dans `PROVENANCE.md`.
- Données réelles brutes sous licence restrictive (ex. SILSO CC BY-NC) :
  sources et attributions nommées, pas relicenciées MIT.

Licence du code et des textes originaux : MIT (`LICENSE`).
Auteur : Zackary Drasse-Ménard, ORCID 0009-0001-0166-6264 (`CITATION.cff`).
