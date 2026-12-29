# Addendum v2.11.3 — protocole v2.3 (A, B, C, D) + Lorenz plafond de plongement

En simple : quatre questions testées en protocole gelé (règles et critères
de succès écrits avant les calculs, le 29 décembre 2026). **Un bras tenu
sur quatre : B oui, A non, C non, D non concluant.** Le critère de plateau
sait certifier la criticité sur le cube 4D quand on lui donne 8 000 points,
sans fausse criticité sur les cubes 3D et 5D. En revanche, allonger la
série de Lorenz ne répare rien, la classe nulle C4 sépare mais ne calibre
pas, et le biais sinus reste non concluant selon les critères gelés.

Aucune intégration : le monolithe 2.11.0 (SHA-256
`364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`)
est intact, la théorie C1–C8 est inchangée. Référence 4, T_log comme loi,
régime et prédiction restent **non démontrés**. Aucun branchement PDAC,
aucune conclusion clinique.

## Lorenz plafond de plongement — non tenu

Rapport complet : `rapports/RAPPORT_LORENZ_PLAFOND.md` (copie à la racine).
Même test que le bras A, un seul changement déclaré : plongement
**1 968 vecteurs, pas fixe stride 10** au lieu du plafond 260 vecteurs /
stride ~77, graines neuves 3000–3019, critère plateau inchangé.
Résultat : plateau ponctuel **1/20** (graine 3003, d_plateau 1,760,
fréquence bootstrap 0,695 < 0,80), **succès 0/20** contre ≥ 16/20 ;
témoins propres **k = 0/60** faux régimes, IAAFT 95/95 sans plateau.
Le plafond de plongement n'était pas le verrou ; aucune intégration.

## Verdicts chiffrés v2.3

Rapport complet : `rapports/RAPPORT_PROTOCOLE_V23.md` (copie à la racine).

1. **Bras B — cube, tenu.** À n = 8 000, 20 graines par cube :
   cube4 **criticité 20/20**, d_plateau 3,81–4,15, fréquences bootstrap
   0,96–1,00 ; cube3 **saturation 20/20** (d_plateau 2,91–3,04) ;
   cube5 **0 criticité** (2 divergence, 16 indéterminés, 2 pas de
   plateau ; d_plateau 4,64–4,92). Critère gelé (criticité ≥ 16/20
   cube4, 0 criticité cube3/cube5) : tenu. Au pilote à n = 2 000, le
   maximum de fréquence cube4 était 0,785 : l'échec du pilote était un
   effet de taille d'échantillon, pas de logique. Cela valide le critère
   de plateau sur son cas positif central, dans cette configuration
   exacte ; cela ne démontre ni l'universalité de d_ref = 4 ni T_log.
2. **Bras A — Lorenz long, échec.** Plateau 2/20 graines à n = 8 000,
   **0/20 à n = 20 000** ; succès 0/20 aux deux tailles (critère gelé
   ≥ 16/20 à n = 20 000). Témoins longs propres : **k = 0 faux régime
   sur 120** cellules nulles (bruit blanc, AR 0,5/0,9, n = 8 000/20 000),
   substituts IAAFT Lorenz 100 % pas de plateau. Lecture gelée :
   l'estimateur D2 dans cette configuration (plongement plafonné à
   260 vecteurs, stride croissant avec n) ne sature pas sur Lorenz ;
   plus de points bruts étire le stride sans ajouter de vecteurs.
   Ne démontre pas que Lorenz n'a pas de dimension finie (≈ 2,05).
3. **Bras C — d_null / C4, échec (2 tests sur 4).** Séparation tenue
   (AUC bilatérale 1,000 sur graines neuves) et non-circularité tenue
   (audit statique : aucune bande, aucun d_ref dans le chemin) ;
   invariance échouée (pente +0,036/doublement, IC95 [+0,027 ; +0,045]
   exclut 0) et calibration échouée (pondération par cohérence C4 :
   MAE 0,592 contre 0,171 pour la médiane, −246 %). d_null sépare mais
   n'est pas validé comme contrepoids décisionnel ; C4 reste un témoin
   descriptif. T_log toujours non démontré.
4. **Bras D — biais sinus, non concluant.** Biais moyen
   d_plateau − 1,0 de **+0,13 à +0,23** aux trois périodes (37, 50, 61)
   hors pic, avec un pic spécifique période 50 × n = 2 000 à +0,34 qui
   redescend à n = 8 000 (+0,196) ; 20/20 plateaux partout. Ni
   l'artefact de commensurabilité ni le biais croissant simple ne sont
   démontrés selon les critères gelés. d_plateau sinus ne se lit pas en
   mesure absolue sans calibration ; le régime saturation n'est pas
   menacé.

## Contenu et reproduction

- `rapports/RAPPORT_PROTOCOLE_V23.md` et copie `RAPPORT_PROTOCOLE_V23.md`
  à la racine : rapport complet, verdicts, limites.
- `checkpoints/protocole_v23/` : protocole gelé
  (`PROTOCOLE_GELE_V23.md`, SHA-256 `955778d1...`), erratum gelé avant la
  première cellule (`ERRATUM_GELE_V23.md`), `GEL_SHA256.txt`, runner
  `run_v23.py`, analyse `analyse_v23.py`, noyau C `cube_hist.c`,
  `resultats.json`, logs texte `run_w0.log` / `run_w1.log`,
  `MANIFEST_SHA256.txt` du lot, et `checkpoints/` : **655 checkpoints
  individuels** (un JSON par cellule, graine et SHA-256 de la
  série/nuage). Données 100 % synthétiques, vérité par construction.
- `checkpoints/lorenz_plafond/` : protocole gelé
  (`PROTOCOLE_GELE_LORENZ_PLAFOND.md`, SHA-256 `082aab5f...`),
  `GEL_SHA256.txt`, runner, analyse, noyau C `slope_fast.c`,
  `resultats.json`, manifeste du lot, et `checkpoints/` :
  **85 checkpoints individuels**. Rejouer : compiler
  `gcc -O3 -shared -fPIC -o slope_fast.so slope_fast.c -lm`, puis
  `python3 run_lorenz_plafond.py --concordance`, deux travailleurs
  `--worker 0/1 --nworkers 2`, `python3 analyse_lorenz_plafond.py`
  (chemins absolus du runner à adapter localement).
- `PROVENANCE.md` : source, nature des données, production de chaque
  valeur, hachages, exclusions, ce qui manque.
- `MANIFEST_SHA256.txt` : SHA-256 de chaque fichier de cet addendum
  (sauf lui-même). Vérifier : `sha256sum -c MANIFEST_SHA256.txt`.
- Rejouer : compiler le noyau
  `gcc -O3 -shared -fPIC -o cube_hist.so cube_hist.c`, puis
  `python3 run_v23.py --concordance`, deux travailleurs
  `--worker 0/1 --nworkers 2` (reprenable), `python3 analyse_v23.py`.
  Le runner gelé contient des chemins absolus de la machine d'origine
  (voir erratum) : les adapter localement avant rejeu, sans modifier le
  fichier gelé publié. Les checkpoints livrés sont ceux du run publié,
  pas une régénération.

English summary: `README.en.md`. Licence : MIT (voir dépôt).
Dépôt : FindPrint/TLog-Universel-Propre, addendum du 29 décembre 2026,
après l'addendum v2.11.2. Aucune intégration au monolithe.
