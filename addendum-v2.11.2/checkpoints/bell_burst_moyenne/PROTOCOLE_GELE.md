# Protocole gelé — Bell-peak burst de moyenne seulement — 29 déc. 2026, avant tout calcul

## Question gelée
Un lecteur bell-peak **restreint au burst de moyenne** (saut transitoire de
niveau qui revient des deux côtés) tient-il, sur systèmes réservés neufs :
fausses alertes ≤ 7,5 % sur témoins négatifs réservés, puissance ≥ 80 % sur
burst de moyenne réservé aux amplitudes/durées déclarées ci-dessous, zone du
pic contenant le centre vrai dans ≥ 80 % des détectés, abstention hors
périmètre, durable séparé jamais compté comme burst ?
Lecture descriptive seulement : aucun verdict régime, aucune prédiction.
Intégration monolithe seulement si **toutes** les portes sont tenues.

## Provenance et non-recyclage
- Définitions relues dans `RAPPORT_CANDIDATES_V480.md` et `RAPPORT_V480.md`
  (candidate bell-peak V4.8.0 : pic transitoire 8/8, fausses AR1 37,5 %,
  GARCH 25 % ; test 29 déc. : seuils bump ≥ 1,5 / amplitude ≥ 4,0, fausses
  réservées 6,25 %, puissance transitoire 30,6 % dont burst moyenne 83,3 %,
  cloche variance 8,3 %, burst fréquence 0 %, zone 18,2 % — non tenu).
- **Aucun seuil antérieur réutilisé comme preuve** : lecteur redéfini
  proprement ci-dessous (trajectoire de contraste centre-flancs, échelle par
  MAD des moyennes de blocs), seuils recalibrés sur témoins de calibration
  séparés, systèmes et graines neufs (famille 202729xx, jamais utilisée).
- Monolithe de départ 2.11.0, 16 006 lignes, SHA-256
  `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`.
  Théorie C1–C8 SHA-256
  `60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809`,
  inchangée quoi qu'il arrive, livrée avec le monolithe.
- Données 100 % synthétiques générées par le runner aux graines ci-dessous ;
  aucune donnée réelle, aucun mot humain comme mesure. Privé, rien publié.

## Lecteur gelé (définition complète, aucun paramètre libre après gel)
Série univariée `s`, n = 600 dans ce banc.
1. Blocs : 12 fenêtres contiguës de 50, moyennes `m_j`.
   Échelle de bloc `sigma_m = 1,4826 * MAD(m_j)`, plancher
   `0,5 * sd_rob(s) / sqrt(50)` et `1e-12`, où
   `sd_rob(s) = 1,4826 * MAD(s)` (plancher 1e-12).
2. Intervalles candidats : longueurs L ∈ {50, 80, 120}, début `a` par pas de
   10, avec flanc gauche `[a-L/2, a)` et flanc droit `[a+L, a+L+L/2)` tous
   deux dans la série. Contraste
   `c = mean(s[a:a+L]) - (mean(flanc gauche) + mean(flanc droit)) / 2`.
   Écart de contraste approché `sd_c(L) = sigma_m * sqrt(100 / L)`.
3. Pic : intervalle maximisant `|c| / sd_c(L)` sur tous les candidats.
   Scores au pic, signe `sgn = sign(c)` :
   - `bump = |c| / sd_c(L)` (hauteur du pic de la trajectoire) ;
   - `retour = min(sgn*(mean_in - mean_gauche),
     sgn*(mean_in - mean_droit)) / sd_c(L)` (retour des deux côtés) ;
   - `amplitude = |c| / sd_rob(s)` (niveau, en écarts robustes de la série).
   Zone du pic = intervalle `[a, a+L]` du pic, jamais un point seul.
4. Alerte `BURST_MOYENNE` si `bump ≥ T_bump` ET `retour ≥ T_retour` ET
   `amplitude ≥ T_amp`. Sinon `ABSTENTION`, avec raison nommée :
   `durable_like` si `|mean(dernier tiers) - mean(premier tiers)| /
   sd_rob(s) ≥ 1` sans alerte, sinon `sous_seuil_ou_retour_insuffisant`.
   Hors périmètre déclaré (variance, fréquence, durable, tendance) :
   l'abstention est la réponse correcte, l'alerte est une fausse alerte.

## Calibration témoins seulement (avant réservés, jamais les réservés)
6 types × 24 graines `20272901+i` (i = 0..23, même graine par type) :
blanc N(0,1) ; AR1 rho=0,45 stationnaire sd 1 ; AR2 (1,0 ; -0,3) sd
normalisée 1 ; GARCH doux (omega .05, alpha .05, beta .90) ;
Markov 2 états p_stay=0,98, moyennes ±0,9, sd 0,6 ;
mémoire longue d=0,25 (synthèse spectrale, sd 1).
Grille : T_bump ∈ {3,0 ; 3,5 ; 4,0 ; 4,5 ; 5,0},
T_retour ∈ {1,5 ; 2,0 ; 2,5 ; 3,0}, T_amp ∈ {0,5 ; 0,7 ; 0,9}.
Règle gelée : parmi les triplets avec fausses calibration ≤ 5 %, choisir
celui de somme normalisée `T_bump/3 + T_retour/1,5 + T_amp/0,5` minimale ;
égalité départagée par T_bump, puis T_retour, puis T_amp croissants.
Si aucun triplet ≤ 5 % : triplet le plus strict (5,0 ; 3,0 ; 0,9) et porte
calibration déclarée échouée. Les seuils choisis sont ensuite figés.

## Systèmes réservés (distincts de la calibration, paramètres neufs)
Graines neuves : témoins `20272951+i`, burst `20272981+i`,
durable `20272991+i` (i = index de réplique ; le type/cellule entre dans la
graine par décalage 1000*index_type, voir runner figé avec ce protocole).

### Témoins négatifs réservés — 10 types × 24 = 240
1. AR1 rho=0,85 stationnaire sd 1.
2. AR1 rho=-0,4 stationnaire sd 1.
3. GARCH fort (omega .02, alpha .14, beta .84).
4. Mémoire longue d=0,4 (synthèse spectrale, sd 1).
5. Markov persistant p_stay=0,992, moyennes ±1,0, sd 0,55
   (régime persistant : séjour moyen 125 pas).
6. Régime persistant de variance : Markov p_stay=0,99, sd 0,5 / 1,6,
   moyenne 0.
7. Burst de variance retour (hors périmètre) : sd 2,2 sur [250,350),
   sd 1 ailleurs, moyenne 0.
8. Burst de fréquence retour (hors périmètre) : base
   0,4*sin(2πt/40) + N(0,0,5), sur [250,350) remplacée par
   1,6*sin(2πt/6) + N(0,0,5).
9. Tendance lente durable : niveau linéaire de -0,75 à +0,75 + N(0,1).
10. Student-t df=4 blanc, variance normalisée à 1.

### Burst de moyenne réservé — 16 cellules × 8 = 128
Forme {plateau rectangulaire, trapèze rampes 15 pas} × durée {60, 120} ×
amplitude A ∈ {1,4 ; 2,0} écarts de la base × base {blanc sd 1,
AR1 rho=0,5 stationnaire sd 1}. Centre par réplique i :
fraction [0,35 ; 0,5 ; 0,65 ; 0,42 ; 0,58 ; 0,35 ; 0,5 ; 0,65][i] de n ;
signe + si i pair, - si i impair. Le burst s'ajoute à la base.

### Durable séparé — 4 types × 16 = 64 (jamais compté comme burst)
Shift de moyenne +1,8 à partir de 300, base blanc ; idem base AR1 rho=0,5 ;
rampe de niveau 0 → 2 sur toute la série + N(0,1) ;
shift de variance sd 1 → 2,2 à partir de 300, moyenne 0.

## Baselines simples comparées (sans porte, rapportées)
- CUSUM durable : max sur coupures 10 %..90 % de
  `|mean(après) - mean(avant)| / sd_rob(s)`.
- Fenêtre glissante : max sur fenêtres de 60 pas de 10 de
  `|mean(fenêtre) - médiane(s)| / (sd_rob(s)/sqrt(60))`.
Seuil de chaque baseline calibré sur les mêmes témoins de calibration :
plus petit seuil de grille {2,0 ; 2,5 ; ... ; 8,0} avec fausses ≤ 5 %
(à défaut 8,0). Fausses, puissance burst et taux durable rapportés.

## Portes gelées (toutes requises pour intégration)
1. Calibration : fausses ≤ 5 % au triplet choisi.
2. Fausses témoins réservés poolées ≤ 7,5 % (≤ 18/240) ET chaque type
   ≤ 33,3 % (≤ 8/24). Abstention hors périmètre = 1 - fausses, rapportée.
3. Puissance burst poolée ≥ 80 % (≥ 103/128), par amplitude ≥ 70 %,
   par durée ≥ 70 %. Par cellule rapportée, jamais cachée.
4. Zone du pic contient le centre vrai dans ≥ 80 % des burst détectés ;
   erreur médiane |centre de zone - centre vrai| rapportée.
5. Durable classé BURST_MOYENNE ≤ 10 % poolé (≤ 6/64), rapporté par type.
Si une porte échoue : aucune intégration, monolithe 2.11.0 intact vérifié
par SHA, raisons et limites nommées. Si toutes tiennent : réécriture propre
opt-in descriptive (route `--bell-burst --enable-bell-burst`, seuils figés
nommés avec ce protocole), refus gouvernés, autotest ajouté au selftest,
régénération modules identique, équivalence sans flag, théorie C1–C8
inchangée livrée ensemble, SHA nommés. Référence 4, T_log loi, régime et
prédiction non démontrés quel que soit le résultat.

## Livrables privés
Ce protocole (SHA nommé dans le rapport), runner `run_bell_burst.py`,
`resultats.json`, checkpoints individuels `records/*.json` (un par série),
`MANIFEST_SHA256.txt` vérifié, rapport
`RAPPORT_BELL_BURST_MOYENNE.md` français simple d'abord, provenance nommée.
Aucun seuil, générateur, graine ou critère ne change après ce gel ; tout
écart d'exécution est nommé dans le rapport, jamais corrigé en silence.
