# Addendum v2.14.3 — éligibilité, calibration locale, second domaine

**Verdict.** MotionSense: éligibilité tenue 12/12 et 12/12,
calibration locale des mixes tenue fort sur sujets neufs
(3 831/4 620 = 0,829, gain +0,056), mixes figés du synthétique
non tenus (0,539), gain d'abstention non tenu (+0,024).
Second domaine USC-HAD: éligibilité non tenue (calibration
0/7, réservés 6/7, essais de course trop courts pour les
fenêtres gelées), aucun mix calculé. **Aucune intégration,
monolithe 2.14.0 inchangé** (`d74a705b...`, 17 184 lignes),
théorie C1-C8 inchangée livrée ici. La calibration locale
reste un résultat d'un seul domaine nommé, non confirmé sur
second domaine. Référence 4, T_log loi, régime, prédiction,
causalité, clinique: non démontrés.

## Contenu
- `RAPPORT_ELIGIBILITE_CALIBRATION_LOCALE_ABSTENTION.md` —
  MotionSense, trois bras, chiffres et limites.
- `RAPPORT_CALIBRATION_LOCALE_SECOND_DOMAINE.md` — USC-HAD,
  éligibilité non tenue, arrêt selon protocole.
- `checkpoints/` — protocoles gelés, amendements, provenance,
  runners, records/cellules (MotionSense), meta d'éligibilité
  (USC-HAD), résultats, manifestes originaux.
- `monolith/` — monolithe 2.14.0 inchangé + modules source.
- `theorie/` — théorie C1-C8 inchangée.
- `PROVENANCE.md`, `MANIFEST_SHA256.txt` (vérifier:
  `sha256sum -c MANIFEST_SHA256.txt` dans ce dossier).

## Reproduire
```bash
python3 monolith/TLog_Universel_Propre.py --verify
python3 monolith/TLog_Universel_Propre.py --selftest
```
Les runners des checkpoints retéléchargent les données
tierces depuis leurs sources officielles (brut non
redistribué ici) et régénèrent records/résultats.
