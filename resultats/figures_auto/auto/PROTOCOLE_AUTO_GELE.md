# Protocole gelé — rotation/ablation automatique ? (avant résultats)
Date gel: 2026-12-28. Monolithe: TLog_Universel_Propre.py v2.4.0,
11173 lignes, sha256 6f1b6fc48b46173415cd3b67ae8f2d1e4e49bbc678e9a297ba78759dae37c8c1.
AUCUNE modification du monolithe. Privé, rien publié. Agnostique domaine.
Probe de dimensionnement exclu des verdicts: graine 999001, 1 dataset
transition, timings seulement (rotation CLI n_null19/n_boot50 iid 33,2 s;
cascade CLI n_boot50/n_null5 20,6 s; rotation() importée 27,4 s;
ancres n_null9 47,5 s vs n_null0 1,3 s; rotation CLI sans
--exchangeability iid = NON_QUALIFIE en 0,9 s). Aucune graine du test
n'a été lue avant ce gel.

## Question
Rotation (chaque colonne contrôle à tour de rôle, brutes + familles
un vote + mono, FDR) + ablation (retirer flux/famille/classe/nul/garde
un à un) doivent-elles tourner automatiquement par défaut, en opt-in
explicite, ou non ? Et quelles autres options inactives passer en auto ?

## Synthétiques vérité connue (graines neuves)
n=300, x=linspace(0,1), colonnes x,tot,tard,m,m2,bruit.
6 graines/scénario: transition 2026122811..16, stationnaire
2026122821..26, sigmoïde 2026122831..36. RNG numpy default_rng(graine),
tirages dans l'ordre tot,tard,bruit.
- transition: tot=2*[x>=0,40]+N(0,0,3), tard=2*[x>=0,65]+N(0,0,3),
  m=tot (copie exacte, famille dérivée), m2=m^2, bruit=N(0,1) témoin.
  Vérité: chaîne 40 % puis 65 %, bruit sans lien.
- stationnaire (témoin): tot,tard=N(0,0,3) sans x, m=tot, m2=m^2,
  bruit=N(0,1). Vérité: aucun seuil, tout SOLIDE = faux positif (FP).
- sigmoïde lisse: tot=2*sigmoid((x-0,50)/0,04)+N(0,0,3),
  tard=2*sigmoid((x-0,50)/0,08)+N(0,0,3), m=tot, m2=m^2, bruit=N(0,1).
  Vérité: centre 50 %, pas de cassure nette; SOLIDE lu comme cassure =
  FP d'étiquette; aiguillage attendu lisse_pics ou ambigu, pas bruite_scan.

## Bras
- BASE (défaut actuel simulé): cascade_seuils sur Y familles agrégées
  (familles_agreger), seuil central seul. Moteur importé du monolithe.
- AUTO: rotation() importée, n_null=39 (défaut route), n_boot=20
  (réduit déclaré: le bootstrap n'entre dans aucun critère; coût du
  défaut CLI complet mesuré séparément sur 1 dataset transition).
  Lectures: brutes/familles par contrôle (verdict, seuil_pct, q FDR),
  mono qui-mène-qui-suit, aiguillage.
- ABLATION (harnais externe, mêmes moteurs importés):
  flux: cascade_seuils familles en retirant chaque famille (4) et
  chaque flux brut puis ré-agrégation (5); porteur si |Δseuil central|
  >=10 pts ou chute score >=50 %.
  nul: cascade_nulls n_null=5, sélection iaaft,blanc,fbm_h05 (défaut
  sûr) puis chaque nul seul; effet = qualification score hors/dans nul.
  classe: ancres_c1_c8(tot, n_null=0); retrait Ck du vecteur tension,
  dominante = max du vecteur (indices déclarés non commensurables:
  l'ablation classe ne peut pas déplacer un seuil, seulement une lecture).
  garde: anti_bord_seuil strict vs descriptive_bord sur les splits
  rotation; + garde échangeabilité: rotation CLI sans déclaration.
- COÛT CLI défauts: sur transition graine 11: --cascade défaut,
  --rotation défaut avec --exchangeability iid --order ordered_time
  (déclarations synthétiques assumées), et --rotation défaut sans
  déclaration (attendu NON_QUALIFIE). Temps mural, 1 run chacun.

## Critères gelés
AUTO PAR DÉFAUT seulement si TOUS:
 C1 coût: médiane(auto+ablation) <= 3x base CLI cascade défaut ET
    <=60 s/dataset (n=300, 5 flux).
 C2 FP: stationnaire SOLIDE (brut ou familles, contrôle x) <=1/6;
    contrôle bruit SOLIDE <=1/18 tous scénarios.
 C3 étiquette sigmoïde: aiguillage != bruite_scan dans >=5/6.
 C4 gain transition: chaîne récupérée >=5/6 (familles x seuil
    40±5 % ET mono tard 65±5 % après tot/m/m2) — la base ne donne
    qu'un seuil central, gain = deuxième seuil + ordre.
 C5 ablation: porteur tot ou famille m+m2 identifié >=5/6 en
    transition; aucun porteur >=5/6 en stationnaire.
 C6 gouvernance: l'auto ne doit exiger aucune déclaration fabriquée
    (iid, ordre, pas, familles, protocole, étiquettes). Si une
    déclaration de l'appelant est requise, plafond = opt-in,
    quels que soient C1-C5.
OPT-IN si C2-C5 tenus mais C1 ou C6 échoué. NON si C2, C3 ou C4 échoué.
Autres options: candidate auto seulement si risque total faible
(coût/FP/fuite gouvernance/interprétation, chacun 1-3) ET aucune
déclaration fabriquée ET effet mesuré ou borné dans ce test ou par
construction (lecture seule). Sinon opt-in nommé ou jamais auto.
Limites déclarées: 6 graines/scénario (IC larges, pas de p de
campagne), 1 taille n, 1 amplitude, flux gaussiens iid conditionnels,
n_boot réduit dans AUTO, coût CLI 1 run. Analyse seulement:
aucun verdict régime, aucune prédiction, référence 4/T_log non démontrés.
