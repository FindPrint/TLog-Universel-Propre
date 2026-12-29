# Addendum v2.14.1 — atlas 29 réactions, paires réel, ordre calibré

[English](README_EN.md) · [Provenance](PROVENANCE.md)

**Verdict d'abord.** Les paires opposées concordantes de l'atlas
synthétique (32/48 tenues) **ne transfèrent pas** sur le réel neuf
MHEALTH : 73/240 = 0,304 chez 5 sujets réservés, porte 0,60 non tenue.
L'ordre calibré par conditions tient au critère (Spearman 1,0) mais
est dégénéré : presque tous les estimateurs réagissent dès la marche.
**Aucune intégration, monolithe 2.14.0 inchangé** (17 184 lignes,
SHA-256 `d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
selftest 26/26), théorie C1–C8 inchangée livrée ensemble.

| Lot | Porte | Résultat | Verdict |
|---|---|---|---|
| Atlas 29 synthétique (288 batteries) | paires > 0,50 ; signes >= 0,70 ; ordre >= 0,50 | paires 32/48 = 0,667 ; signes 35/51 = 0,686 ; ordre Spearman 0,096 | Paires tenues, signes et ordre non tenus |
| Paires réel MHEALTH (5 sujets réservés) | concordance >= 0,60 | 73/240 = 0,304 | Non tenue, aucune intégration |
| Ordre calibré MHEALTH (cal. 1-5 -> rés. 6-10) | Spearman >= 0,50 | 1,0 sur 26, onsets 23/26 dès walking | Tenu au critère, dégénéré, pas de cascade fine |

En simple : un estimateur peut tomber pendant qu'un autre monte et
dire la même transition (atlas), mais quels estimateurs montent
dépend des conditions : sur l'activité réelle, LZ76, SampleEn,
PermutationEntropy et MaxLyapunov tombent chez les 5 sujets réservés
alors que le consensus synthétique les voyait monter. Les moyenner
effacerait cette information ; les paires concordantes 5/5 nommées
dans le rapport sont descriptives, pas une porte recyclée.

**Non démontrés, inchangés : référence 4 universelle, T_log comme
loi, régime physique, prédiction supérieure, causalité, clinique.**

## Contenu
- 2 rapports `RAPPORT_*.md`, monolithe + modules, théorie.
- `checkpoints/` protocoles gelés + SHA, runners rejouables,
  résultats, CSV (synthétique généré ici ; MHEALTH dérivés CC BY 4.0
  avec attribution, brut non redistribué).
- `MANIFEST_SHA256.txt` : vérifier par `sha256sum -c` dans ce dossier.
  Manifeste d'origine de chaque checkpoint conservé en
  `MANIFEST_ORIGINAL_SHA256.txt`.

## Reproduire (copie propre)
```bash
python3 addendum-v2.14.1/monolith/TLog_Universel_Propre.py --verify
python3 addendum-v2.14.1/monolith/TLog_Universel_Propre.py --selftest
cd addendum-v2.14.1 && sha256sum -c MANIFEST_SHA256.txt
```
