# Addendum v2.14.4 — calibration locale des mixes, confirmation WISDM

**Verdict.** WISDM 25/26 : éligibilité tenue (calibration
23/25, réservés 26/26, avant tout mix), proportion de signes
opposés forte sur sujets neufs (10 226/12 212 = 0,837,
par sujet 0,704 à 0,914), mais gain contre hors strate
+0,019, sous la porte gelée +0,03. **Confirmation non tenue
au protocole gelé, aucune intégration, monolithe 2.14.0
inchangé** (`d74a705b...`, 17 184 lignes), théorie C1-C8
inchangée livrée ici. Après MotionSense (0,829, gain
+0,056), la reproduction locale forte se répète dans un
second domaine nommé ; l'apport du conditionnement par
strate, lui, n'est pas confirmé ici. Référence 4, T_log
loi, régime, prédiction, causalité, clinique : non
démontrés.

## Contenu
- `RAPPORT_CALIBRATION_LOCALE_WISDM.md` — verdict, chiffres,
  limites, lecture bornée.
- `checkpoints/calibration_locale_wisdm/` — protocole gelé
  avant téléchargement, provenance, runner, meta
  d'éligibilité, records (2 352 batteries), cellules,
  résultats, manifeste original.
- `monolith/` — monolithe 2.14.0 inchangé + modules source.
- `theorie/` — théorie C1-C8 inchangée.
- `PROVENANCE.md`, `MANIFEST_SHA256.txt` (vérifier :
  `sha256sum -c MANIFEST_SHA256.txt` dans ce dossier).

## Reproduire
```bash
python3 monolith/TLog_Universel_Propre.py --verify
python3 monolith/TLog_Universel_Propre.py --selftest
```
Le runner du checkpoint retélécharge WISDM depuis la source
officielle UCI (DOI 10.24432/C5HK59, CC BY 4.0, brut non
redistribué ici) et régénère records/résultats.
