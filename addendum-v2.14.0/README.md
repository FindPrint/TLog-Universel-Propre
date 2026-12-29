# Addendum v2.14.0 — garde confondants obligatoire

[English](README_EN.md) · [Provenance](PROVENANCE.md)

**Verdict d'abord.** La route opt-in `--apport-structure` du monolithe
**2.14.0** (17 184 lignes, SHA-256
`d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`,
selftest 26/26) exige désormais les confondants déclarés — ou la
déclaration explicite qu'aucun confondu n'est connu —, rapporte les
gains sans et avec confondants côte à côte, et juge la porte sur le
gain **avec**. Théorie C1–C8 inchangée livrée ensemble
(`theorie/TLog_theorie_C1_C8.txt`, SHA `60717262…`).

## Résultats, bornes incluses

| Lot | Porte / lecture | Résultat réservé | Verdict |
|---|---|---|---|
| WISDM activité (17 sujets) | gain > 0,03, sans confondants déclarés (démographie non fournie) | +0,083015, IC95 sujet [−0,026481 ; +0,198042] | Tenue au critère gelé, incertitude large |
| PTB-XL âge (sensibilité déclarée, 1 031 patients) | aucune porte recyclée | gain ajusté âge +0,008921 contre +0,033580, IC95 inclut 0 | Gain très affaibli, non démontré au-delà de l'âge |
| Latéralisation BNCI (9 sujets neufs) | gain poolé > 0,03 | +0,039310, nul intra-groupe p = 0,33, 4/9 sujets | Poolé tenu de justesse, par sujet faible, aucune intégration |
| Parkinsons Telemonitoring (14 sujets) | gain avec âge/sexe/temps > 0,03 | +0,010450 (sans −0,021738) | Non tenue |
| Multi-capteurs 67 sujets (22 réservés) | gain avec âge/sexe/taille/poids > 0,03 | +0,000503 (sans −0,004984), IC95 [−0,000009 ; +0,001095] | Non tenue |

En simple : la structure ajoute parfois au-delà de l'amplitude
(EmoDB, PTB-XL sans ajustement, WISDM dans leurs périmètres), mais
une fois les confondants déclarés pris en compte, la porte gelée
> 0,03 n'est tenue sur aucun des deux terrains confondants testés
jusqu'ici. Le modèle secondaire traits directs peut porter de
l'information (multi-capteurs +0,046786) ; il n'est jamais la porte.

**Non démontrés, inchangés : référence 4 universelle, T_log comme
loi, régime physique, prédiction supérieure, causalité, clinique.**
Aucun diagnostic. Résultats négatifs conservés au même niveau.

## Contenu
- 5 rapports `RAPPORT_*.md` (verdict, chiffres, limites, provenance).
- `monolith/` monolithe 2.14.0 + modules ; `theorie/` C1–C8.
- `checkpoints/` protocoles gelés + SHA, runners rejouables,
  résultats, CSV dérivés quand la licence le permet, dictionnaires.
  BNCI (CC BY-ND 4.0) : agrégats seulement, aucun dérivé ligne à
  ligne redistribué, manifeste d'origine conservé.
- `MANIFEST_SHA256.txt` : empreintes de tous les fichiers de
  l'addendum sauf lui-même ; vérifier par `sha256sum -c`.

## Reproduire (copie propre)
```bash
python3 addendum-v2.14.0/monolith/TLog_Universel_Propre.py --verify
python3 addendum-v2.14.0/monolith/TLog_Universel_Propre.py --selftest
cd addendum-v2.14.0 && sha256sum -c MANIFEST_SHA256.txt
```
Les runners de checkpoint retéléchargent les données à la source
(licences et hachages dans PROVENANCE.md) ; aucun compte requis pour
verify/selftest.
