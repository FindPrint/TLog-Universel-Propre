# Reproduction — copie propre / clean copy

Objectif : un lecteur externe, sans contexte, vérifie en quelques minutes que le logiciel livré est celui annoncé. Cela prouve l'intégrité et les contrats logiciels, **pas** la science.

## 1. Environnement
Python 3.12 ; `numpy>=1.26` ; `scipy>=1.11` (`requirements.txt`). Systèmes testés par l'auteur : Linux. Windows/macOS non garantis ; chemins en `/` dans les exemples.
```bash
python3 -m venv .venv
. .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 2. Commandes et sorties attendues (2.12.0)
```bash
sha256sum addendum-v2.12.0/monolith/TLog_Universel_Propre.py
# attendu: fb90a3ecbf41d1dde6a56d255700eb3637d641ed1db569967535d20e64908ffd
python3 addendum-v2.12.0/monolith/TLog_Universel_Propre.py --verify
# attendu: code retour 0, sceau/verify OK
python3 addendum-v2.12.0/monolith/TLog_Universel_Propre.py --doctor
# attendu: version 2.12.0..., Python/numpy/scipy affichés
python3 addendum-v2.12.0/monolith/TLog_Universel_Propre.py --capabilities
# attendu: carte des routes canoniques, aucune route dormante
python3 addendum-v2.12.0/monolith/TLog_Universel_Propre.py --selftest
# attendu: 25/25 (durée variable selon machine)
python3 addendum-v2.12.0/monolith/TLog_Universel_Propre.py --theory
# attendu: théorie C1-C8 embarquée verbatim
```
Vérifier un manifeste d'addendum : `cd addendum-v2.12.0 && sha256sum -c MANIFEST_SHA256.txt` (écart 0 attendu ; le manifeste ne se contient pas lui-même).

## 3. Exemple minimal
Voir [../examples/README.md](../examples/README.md) : CSV synthétique étiqueté comme tel, commande exacte, champs à lire, ce qu'il ne prouve pas.

## 4. Rejouer une campagne
Chaque addendum nomme protocole gelé (avant résultats), runner, graines, résultats et checkpoints. Rejouer = même code + mêmes données + mêmes graines → mêmes sorties, aux champs volatils près (durées, chemins). Si une donnée tierce est exclue pour licence, le runner ne peut pas la recréer : la provenance donne source, DOI/URL, licence et hachages pour la retélécharger légalement.

## 5. Dépannage
- `ModuleNotFoundError: numpy/scipy` → venv non activé ou `pip install -r requirements.txt` manquant.
- Refus code retour 2 → souvent voulu : qualification, opt-in manquant, permutation sans IID déclaré, fuite de groupe, baseline absente. Lire le JSON de refus, ne pas contourner en silence.
- SHA différent → mauvaise version (racine `code/` = 2.10.0 historique) ou fichier modifié ; retélécharger la Release.
- Selftest lent → normal sur petite machine ; ne pas conclure échec avant la fin, noter durée et `--doctor`.
- Différences flottantes minimes entre plateformes → noter versions ; un écart qui change un verdict est un bug à signaler avec commande complète.
