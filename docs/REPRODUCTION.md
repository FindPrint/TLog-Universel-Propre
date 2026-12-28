# Reproduction — copie propre

Vérifié le 28 décembre 2026 depuis un dossier ne contenant que le
monolithe (Python 3.12.3, numpy 1.26.4, scipy 1.11.4) :

| Commande | Code retour | Durée | Attendu |
|---|---|---|---|
| `--verify` | 0 | ~1,1 s | `PROPRE_VERIFIE`, prediction `NON_DEMONTREE` |
| `--capabilities` | 0 | ~0,8 s | routes canoniques, contrats |
| `--help` | 0 | ~0,8 s | aide |
| `--selftest` | 0 | ~88 s | **23/23**, contrats logiciels seulement |
| `modules_propre/build_propre.py --check` | 0 | — | régénération identique |

```bash
python3 -m pip install -r requirements.txt
python3 code/TLog_Universel_Propre.py --verify
python3 code/TLog_Universel_Propre.py --selftest
sha256sum -c MANIFEST_SHA256.txt
```

Les campagnes se relisent dans `rapports/` + `protocoles/` +
`resultats/` (agrégés et manifestes). Les runs bruts complets ne sont pas
dans cet arbre ; leurs protocoles, graines et critères gelés y sont, pour
pouvoir les relancer. Équivalence domaines réels : 30/30 cas, flottants
exacts (voir `rapports/RAPPORT_EQUIVALENCE_REEL_V21.md`).
