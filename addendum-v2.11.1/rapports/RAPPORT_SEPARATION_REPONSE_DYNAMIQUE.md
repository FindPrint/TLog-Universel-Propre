# Séparation réponse observée / dynamique réelle C1–C8 — rapport
29 décembre 2026. Privé, rien publié. Suite de la carte linéaire/non linéaire/mixte non tenue.

## Verdict
**Non tenue. Aucune intégration, monolithe 2.11.0 intact.**
En simple : déclarer la réponse, la retirer par les rangs quand elle est monotone, et s'abstenir sinon, réduit fortement la confusion d'origine — les faux « non linéaire/mixte » sur dynamique linéaire à réponse monotone passent de 84,6 % (carte précédente, autre banc) à 40,0 % ici — mais ne la supprime pas, et le vote des familles, abstention comptée comme erreur, reste à 0,417 contre 0,60 exigé. La séparation est un progrès mesuré, pas un lecteur de dynamique tenu. Le point dur n'est plus seulement la réponse : c'est la frontière linéaire/mixte et la famille C6, au hasard.

## Protocole et provenance
- Protocole gelé avant tout calcul : `checkpoints/separation_reponse_dynamique/PROTOCOLE_GELE.md`, SHA-256 `90c6f35084b779e410b999c5326146bd9545ea3feca9181b7a673de2a0b172f3`. Correction avant tout record : collision de nom dans le runner, 0 record produit, protocole inchangé (`ERRATUM_AVANT_RUN.md`).
- Principe gelé : réponse déclarée d'abord ; gaussianisation par rangs (inversion exacte d'une réponse statique strictement monotone, aux égalités près) si réponse linéaire/monotone déclarée ; abstention sans lecture si réponse non monotone déclarée ou non déclarée ; dynamique lue seulement ensuite. Aucune chaîne, référence 4 non déplacée, T_log absent des traits et des étiquettes.
- Échelle primaire déclarée d'avance : micro (n=3200, sans blocs), justifiée a priori — l'inversion par rangs n'est exacte qu'à la résolution où la réponse point par point a agi ; moyenner après réponse non linéaire mélange réponse et dynamique (Jensen). Aucun score antérieur recyclé. Méso seulement pour le nul IAAFT, après séparation.
- 18 systèmes connus × 4 graines neuves (72, calibration) et 18 systèmes réservés neufs × 3 graines neuves (54), familles distinctes entre connus/réservés et distinctes des connus/réservés de la carte précédente. Réservés : 36 scorables (réponse linéaire/monotone déclarée), 18 d'abstention de conception (non monotone déclarée ou non déclarée). Vérité par construction simulée.
- 26 champs estimables déclarés (exclus d'avance : SpectralRegime catégoriel, SpectralDimension, CorrelationD2). Familles C2 (7), C3 (4), C5 (6), C6 (9), un vote par famille, jamais moyennées. C1/C4 directs en lecture séparée. Baselines linéaires sur série gaussianisée. C8 IAAFT 3 substituts méso gaussianisé, score = médiane des proportions de familles.
- Classifieur gelé : centroïde le plus proche par famille, standardisation apprise sur connus seulement, abstention sur égalité de votes, exactitude équilibrée principale avec abstention comptée comme erreur.
- Run : 126/126 records, 844,9 s, lanceur reprenable systemd, checkpoints individuels dans `checkpoints/separation_reponse_dynamique/records/`.

## Portes gelées (réservés)
| Porte | Exigé | Mesuré | Tenue |
|---|---:|---:|---|
| 1a Abstention réponse non déclarée / non monotone | 100 % | 100 % (18/18) | Oui |
| 1b Faux non-linéaire/mixte, linéaire + réponse monotone | ≤25 % | 40,0 % (2/5 non abstenues, 6 séries) | Non |
| 2 Dynamique vote familles, abstention = erreur | ≥0,60 | 0,417 | Non |
| 3 Vote ≥ baseline linéaire +0,05 | ≥0,522 | 0,417 (baseline 0,472) | Non |
| 4 Abstention scorable | ≤40 % | 30,6 % | Oui |
| 5 Invariance réponse (linéaire et monotone ≥0,55, écart ≤0,20) | — | 0,389 / 0,444, écart 0,056 | Non |
| 6 IAAFT AUC non-lin.+mixte vs linéaire, scorable | ≥0,70 | 0,830 | Oui |
| 7 Champs manquants (26 déclarés) | ≤5 % | 3,6 % (100/2808) | Oui |

Confusion dynamique vote (36 scorables) : linéaire → 4 linéaire, 0 non-linéaire, 6 mixte, 2 abstentions sur 12. Non-linéaire → 3/5/0/4. Mixte → 1/0/6/5.
Lecture : plus aucun linéaire lu « non linéaire » — la confusion réponse→dynamique non linéaire a disparu sur ce banc ; il reste linéaire lu « mixte » (6/12), surtout long_ma (3/3 mixte, réponse linéaire) et fgn_b06 (2/3 mixte, réponse monotone cube). Ce n'est donc pas la réponse monotone qui trompe encore ici, c'est la ressemblance dynamique linéaire longue mémoire / mixte pour ce lecteur.
Vote hors abstention : 0,627 — au-dessus de 0,60, mais la porte gelée comptait l'abstention comme erreur ; recycler le dénominateur après lecture serait un nouveau protocole, pas un PASS.

## Familles, estimateurs, baselines, IAAFT
- Familles dynamique : C5 0,694, C2 0,639, C3 0,556, C6 0,306 (hasard équilibré 0,333). C6 chaos lit 11/12 dynamiques non linéaires comme linéaires : elle vote contre, et crée égalités et abstentions. Sans elle le vote changerait — mais retirer une famille après lecture des réservés serait du réglage sur réservés, interdit par le protocole ; c'est une hypothèse pour un protocole neuf, pas un résultat.
- Meilleurs estimateurs seuls : PermutationEntropy 0,750, LevinaBickel 0,750, LZ76_Witness 0,750, SampleEn 0,722, Petrosian 0,694. Des champs d'ordre/complexité, cohérents avec une séparation par rangs qui conserve l'ordre.
- C1 direct 0,472 ; C4 direct 0,417. Baseline linéaire 0,472, meilleure que le vote 0,417 : la batterie votée ne bat toujours pas des traits simples sur ce banc, à cause des abstentions et de C6.
- IAAFT après séparation : AUC 0,830, porte tenue. Score médian par cellule : linéaire|linéaire 0,310, linéaire|monotone 0,280, non-linéaire|linéaire 0,806, non-linéaire|monotone 0,583, mixte|linéaire 0,510, mixte|monotone 0,415. Après gaussianisation, IAAFT sépare la dynamique sans s'effondrer sous réponse monotone, contrairement au banc précédent (AUC 0,644, effondrement sous observation non linéaire). C'est le signal le plus net de la campagne — un nul qui discrimine, pas encore un classifieur trois classes.

## Limites nommées
- Cellule critique petite : 6 séries linéaire+monotone réservées ; 40,0 % = 2/5, intervalle large. La comparaison 84,6 % → 40,0 % traverse deux bancs différents (systèmes, échelle, lecteur) : direction, pas effet isolé de la seule gaussianisation.
- La réponse est déclarée, pas détectée : rien ici ne reconnaît une réponse inconnue ; le lecteur s'abstient, ce qui est honnête mais limite l'usage réel où la réponse du capteur est rarement déclarée proprement.
- Réponse statique seulement ; réponse dynamique (filtre, hystérésis, saturation avec mémoire) non testée, et la gaussianisation par rangs ne la retirerait pas.
- Un système connu, chua, a 20/26 champs déclarés absents sur ses 4 records (imputés médiane connus selon protocole, comptés) : la calibration non linéaire effective est plus pauvre que déclarée.
- Graines neuves par rapport aux campagnes précédentes, mais chevauchement numérique connu/réservé sur systèmes différents (formule i×100) : aucun système partagé, donc pas de fuite d'identité, nommé quand même.
- MIXTE reste une étiquette de construction hétérogène ; la frontière linéaire/mixte peut être en partie un artefact d'étiquetage (longue mémoire linéaire contre volatilité stochastique se ressemblent).
- Centroïde simple non optimisé, 3 substituts IAAFT, vérité simulée.

## Suite possible, seulement sous protocole gelé neuf
1. Retirer ou requalifier C6 du vote (hypothèse née ici, à tester sur réservés neufs, jamais moyennée).
2. Lecteur à abstention assumée comme produit (score de rang / verdict seulement quand les familles concordent), porte sur la couverture autant que sur l'exactitude.
3. IAAFT après séparation comme porte de non-linéarité dynamique binaire, avant toute lecture trois classes.
Aucune de ces voies n'est un PASS ici.

## État
Monolithe 2.11.0, 16 006 lignes, SHA-256 `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`, inchangé avant/après. Théorie C1–C8 inchangée. Référence 4, T_log loi, régime et prédiction toujours non démontrés.
Fichiers : `checkpoints/separation_reponse_dynamique/PROTOCOLE_GELE.md`, `runner.py`, `analyse.py`, `resultats.json`, `records/` (126), `MANIFEST_SHA256.txt`. Privé, rien publié.
