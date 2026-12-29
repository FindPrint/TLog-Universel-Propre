# Addendum v2.14.2 — conditions, mixes conditionnés, multivarié

[English](README_EN.md) · [Provenance](PROVENANCE.md)

**Verdict d'abord.** Les mixes conditionnés tiennent en synthétique
réservé (0,664) mais **pas sur le réel neuf PAMAP2 : 115/198 =
0,581, porte 0,60 non tenue, avec 1 seul sujet éligible sur 9**
selon la règle gelée — limite majeure, ni confirmation ni
réfutation générale. Conditions→signe univarié 0,487 et axe fin
réel (76,9 % des estimateurs au même niveau) non tenus. Le modèle
multivarié s'abstient sur 21/28 estimateurs après validation
système laissé-de-côté : couverture 0,293, exactitude 0,577,
portes non tenues. **Aucune intégration, monolithe 2.14.0
inchangé** (17 184 lignes, SHA-256
`d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
selftest 26/26), théorie C1–C8 inchangée livrée ensemble.

| Lot | Porte | Résultat | Verdict |
|---|---|---|---|
| Conditions→signe (576 batteries) | exact. >= 0,65, gain >= +0,10 | 0,487, gain -0,092 | Non tenu |
| Axe fin MHEALTH 7 niveaux | résolution, modal <= 50 % | Spearman 0,650, modal 76,9 % | Non tenu |
| Mixes conditionnés synthétique | opposées >= 0,60 | 976/1469 = 0,664 | Tenu, synthétique seulement |
| Mixes réel PAMAP2 (paires figées) | opposées >= 0,60 | 115/198 = 0,581, 1 sujet/9 | Non tenu, limite majeure |
| Conditions multivarié LOSO→réservés | couv. >= 0,50, exact. >= 0,65, gain >= +0,10 | 0,293 / 0,577 / +0,107 | Non tenu |

En simple : oui, les estimateurs réagissent selon les conditions,
et des paires opposées déclarées se reproduisent mieux dans leurs
strates en synthétique. Mais ni la règle conditions→signe, ni sa
version multivariée, ni les mixes sur ce terrain réel ne passent
leurs portes gelées. Les moyenner effacerait l'information ; les
choisir après coup serait du surajustement.

**Non démontrés, inchangés : référence 4 universelle, T_log comme
loi, régime physique, prédiction supérieure, causalité, clinique.**

## Contenu
- 2 rapports `RAPPORT_*.md`, monolithe + modules, théorie.
- `checkpoints/` protocoles gelés + SHA, amendements/incidents,
  runners rejouables, résultats, CSV (synthétique généré ici ;
  MHEALTH et PAMAP2 dérivés CC BY 4.0 avec attribution, bruts non
  redistribués).
- `MANIFEST_SHA256.txt` : vérifier par `sha256sum -c` dans ce
  dossier. Manifeste d'origine de chaque checkpoint conservé en
  `MANIFEST_ORIGINAL_SHA256.txt`.

## Reproduire (copie propre)
```bash
python3 addendum-v2.14.2/monolith/TLog_Universel_Propre.py --verify
python3 addendum-v2.14.2/monolith/TLog_Universel_Propre.py --selftest
cd addendum-v2.14.2 && sha256sum -c MANIFEST_SHA256.txt
```
