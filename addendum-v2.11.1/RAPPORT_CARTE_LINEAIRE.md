# Carte linéaire / non linéaire / mixte C1–C8 — rapport
29 décembre 2026. Privé, rien publié. Idée apportée par Zackary (autre IA), retestée en protocole gelé.

## Verdict
**Non tenue. Aucune intégration, monolithe 2.11.0 intact.**
En simple : les 29 estimateurs ne retrouvent pas la carte dynamique × réponse sur systèmes réservés. La réponse observée non linéaire fait crier « dynamique non linéaire ou mixte » sur des dynamiques pourtant linéaires : 84,6 % de faux. C'est exactement la confusion que l'idée voulait séparer, et elle n'est pas résolue par ce lecteur.

## Protocole et provenance
- Protocole gelé avant calcul : `checkpoints/carte_lineaire/PROTOCOLE_GELE.md`, SHA-256 `c5cdd602…`. Correction avant tout résultat : chemin absolu du monolithe (systemd HOME=/root), aucun record produit, protocole inchangé (`ERRATUM_AVANT_RUN.md`).
- 18 systèmes connus × 4 graines neuves (72 séries, calibration) et 18 systèmes réservés distincts × 3 graines neuves (54 séries). Vérité par construction simulée : dynamique LINEAIRE / NON_LINEAIRE / MIXTE × observation LINEAIRE / NON_LINEAIRE (transformation statique).
- n=3200, échelles micro 3200 / méso 800 (blocs de 4) / macro 200 (blocs de 16). Principal gelé : méso.
- 29 champs du monolithe, familles C2 (7), C3 (5), C5 (6), C6 (11), un vote par famille, jamais moyennés en verdict. C1/C4 directs en lecture séparée. Baselines linéaires simples. C8 IAAFT 3 substituts méso. Aucune chaîne, aucun ordre, référence 4 non déplacée, T_log absent des traits et des étiquettes.
- Classifieur gelé : centroïde le plus proche, standardisation apprise sur connus seulement, abstention sur égalité de votes.
- Run : 126/126 records, 573,6 s, lanceur reprenable, checkpoints individuels dans `checkpoints/carte_lineaire/records/`.

## Portes gelées (réservés, méso)
| Porte | Exigé | Mesuré | Tenue |
|---|---:|---:|---|
| 1 Dynamique vote familles, exactitude équilibrée | ≥0,60 | 0,351 | Non |
| 2 Vote ≥ baseline linéaire +0,05 | ≥0,365 | 0,351 (baseline 0,315) | Non |
| 3 Faux non-linéaire/mixte sur dynamique linéaire | ≤25 % | 84,6 % | Non |
| 4 Abstention | ≤40 % | 29,6 % | Oui |
| 5 Observation vote familles | ≥0,60 | 0,456 | Non |
| 6 Carte 6 cellules | ≥0,45 | 0,074 | Non |
| 7 IAAFT AUC dynamique non-lin.+mixte vs linéaire, obs. linéaire | ≥0,70 | 0,644 | Non |

Confusion dynamique méso (réservés) : linéaire → 2 linéaire, 3 non-linéaire, 8 mixte, 5 abstentions sur 18. Non-linéaire → 9/18 corrects. Mixte → 3/18 corrects, 7 lus linéaires, 8 abstentions.
Confusion observation méso : linéaire 14 corrects / 11 faux / 8 abstentions ; non-linéaire 6 corrects / 11 faux / 4 abstentions. La réponse elle-même n'est pas retrouvée.

## Familles, estimateurs seuls, échelles
- Familles dynamique méso : C2 0,444, C3 0,444, C5 0,537, C6 0,333 (hasard équilibré 0,333). C6 chaos au hasard sur cette tâche.
- Meilleurs estimateurs seuls dynamique méso : TwoNN 0,556, LevinaBickel 0,537, MFA_Dim 0,519, BoxCounting 0,500, SampleEn 0,463. Aucun ne tient seul la porte 0,60.
- C1 direct dynamique 0,389 ; C4 direct 0,167. Observation : C1 0,442, C4 0,461.
- Échelles, vote dynamique : micro 0,513, méso 0,351, macro 0,538. Familles micro : C2 0,704, C5 0,630, C3 0,444, C6 0,333. Le micro/macro font mieux que le méso gelé, mais aucun n'atteint 0,60 et recycler l'échelle après lecture serait un nouveau protocole, pas un PASS.
- Tous-29 comparateur : 0,333 aux trois échelles. Empiler les champs ne crée pas la carte.
- Baseline linéaire observation 0,576, meilleure que le vote familles 0,456 : des traits simples lisent mieux la réponse que la batterie sur ce banc.

## IAAFT et réponse contre dynamique
Score IAAFT médian par cellule : linéaire|linéaire 0,419 ; linéaire|non-linéaire 0,366 ; non-linéaire|linéaire 0,538 ; non-linéaire|non-linéaire 0,353 ; mixte|linéaire 0,497 ; mixte|non-linéaire 0,347.
Lecture : IAAFT sépare un peu la dynamique quand l'observation est linéaire (AUC 0,644, sous la porte), et s'effondre quand l'observation est non linéaire. Il ne sépare pas, seul, dynamique réelle et réponse observée sur ce banc.

## Limites nommées
- Champs manquants 13,1 % au méso : SpectralRegime catégoriel non numérique 378/378 lectures, SpectralDimension absent 370/378, CorrelationD2 absent 307/378, plus un système à champs largement absents (18 lectures par champ concerné). La batterie effective est donc plus pauvre que 29 champs pleins ; imputés par médiane connus selon protocole, comptés, pas masqués.
- Vérité simulée par construction, observation non linéaire statique seulement, centroïde simple non optimisé, 3 substituts IAAFT seulement.
- Le résultat falsifie ce lecteur (centroïde familles méso) pour cette carte, pas l'idée de carte à deux dimensions elle-même. Une organisation empirique reste possible seulement sous nouveau protocole gelé : échelle primaire déclarée d'avance (micro ou macro), champs effectivement estimables déclarés, séparation réponse/dynamique comme porte première, systèmes réservés neufs.

## État
Monolithe 2.11.0, 16 006 lignes, SHA-256 `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`, inchangé avant/après. Théorie C1–C8 inchangée. Référence 4, T_log loi, régime et prédiction toujours non démontrés.
Fichiers : `checkpoints/carte_lineaire/PROTOCOLE_GELE.md`, `runner.py`, `analyse.py`, `resultats.json`, `records/` (126), `MANIFEST_SHA256.txt`.
