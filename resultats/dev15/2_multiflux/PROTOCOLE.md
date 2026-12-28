# Dev15 chantier 2 — multi-flux vs mono — PROTOCOLE GELÉ avant résultats
Date : 2026-12-27 (soir EST). Privé, tests hors monolithe, rien publié,
monolithe inchangé (lu : familles déclarées `pn_family_aggregate`,
cascade `pn_v62_cascade` = lecture de seuils successifs, pas une alerte ;
l'adaptation prospective ci-dessous est nommée comme telle, hors monolithe).
Contexte : alerte mono non démontrée (dev13 sens/spec non tenus ensemble,
dev14 résidus non tenu). Question : à protocole identique, l'agrégation
par familles / le vote cascade battent-ils le mono quand la transition
est connue ?

## Bras (même score de base, mêmes positions, mêmes seuils de règle)
Score par flux sur fenêtre passée W : z robustes (médiane/IQR de la
calibration seulement) de [lag1, log variance], moyenne des deux z.
- MONO : flux 0 déclaré avant (jamais le meilleur après lecture).
- MONO_BEST_CAL : flux choisi sur les 20 réplicats de calibration
  transition (AUC moyenne max), évalué sur les 40 réplicats test.
- FAMILLES : moyenne intra-famille déclarée, puis moyenne des familles
  (anti double-comptage des dérivés, esprit `pn_family_aggregate` mais
  causal : standardisation calibration seulement, pas toute la série).
- NAIF : moyenne de tous les flux (témoin double-comptage).
- CASCADE : vote = fraction des familles dont le score >= q90
  stationnaire de cette famille (adaptation prospective du vote de
  seuils successifs ; ce n'est pas `pn_v62_cascade`).

## Synthétique (transitions connues, vérité terrain du générateur)
N=1200, transition t_c=900, horizon/lead H=150, fenêtre W=200, pas 10,
positions p=200..890 (fenêtre [p-W,p) seulement, causal). Étiquette :
positif si p dans [t_c-H, t_c), négatif si p < t_c-H ; p>=t_c exclu.
60 réplicats transition + 60 stationnaires par scénario (paramètre gelé
à sa valeur initiale, même bruit) ; 20 premiers transition = calibration
(choix MONO_BEST_CAL), 40 derniers = test pour TOUS les bras.
Seuil d'alerte par bras/scénario : q90 des scores aux positions des
réplicats stationnaires (jamais les test). Graines : base 20261227,
dérivées par scénario/réplicat de façon déterministe dans le script.
AR(1) : x_t = phi(t) x_{t-1} + eps, eps ~ N(0,1) sauf mention.
- S1 faibles indépendants : 6 flux, phi 0,3->0,95 linéaire t=600..900,
  bruits indépendants, familles [[0,1],[2,3],[4,5]].
- S2 un seul porteur (falsification) : flux0 phi monte comme S1,
  flux1-5 phi=0,3 constant ; mêmes familles. Le multi doit diluer.
- S3 bruit commun : 6 flux phi monte comme S1, eps = 0,8*commun +
  0,6*propre (corrélation d'innovation 0,64) ; mêmes familles.
- S4 dérivés redondants : latent x phi monte, flux=[x,|x|,x^2,sign(x)x^2,
  y, y^2], y AR indépendant phi monte aussi ; familles [[0,1,2,3],[4,5]].
  FAMILLES vs NAIF teste le double-comptage.
- S5 cascade décalée : 3 familles x2 flux, phi monte 0,3->0,95 sur
  t=450..900 (fam0), 600..900 (fam1), 750..900 (fam2).
- Stationnaire apparié par scénario pour seuils et fausses alertes.

## Critères écrits avant résultats
- Primaire : ΔAUC(FAMILLES-MONO) moyen sur S1,S3,S4,S5 >= 0,05 ET
  AUC FAMILLES >= 0,70 dans au moins 3 de ces 4 scénarios.
- Sensibilité >= 0,5 et spécificité >= 0,8 (positions test poolées,
  seuil q90 stationnaire) pour FAMILLES sur S1,S3,S4,S5 poolés.
- CASCADE : ΔAUC(CASCADE-FAMILLES) >= 0,03 sur S5, ou lead médian
  CASCADE >= lead FAMILLES + 20 pas à détection comparable.
- Lead : premier p d'alerte dans [t_c-H,t_c), lead=t_c-p ; taux de
  détection (au moins une alerte dans la fenêtre lead) et lead médian
  des détectés, par bras/scénario. Aucun lead hors fenêtre compté.
- S2 lu comme falsification : si FAMILLES y bat MONO, le dire comme
  surprise à expliquer, pas comme succès du critère primaire.
- AUC par réplicat puis moyenne ; IC95 bootstrap sur réplicats test
  (2000 tirages, graine gelée). Positions d'un réplicat corrélées :
  pas d'IC sur positions poolées présenté comme indépendant.
- Aucun réglage après lecture, aucun recyclage des graines test.

## Bras public multi-flux (exploratoire, jamais poolé au synthétique)
Si téléchargeable : FRED mensuel 1976->, flux T10Y2Y (mono déclaré),
DGS10, UNRATE, INDPRO (log-diff x100), événement USREC=1 dans les
12 mois suivants (vérité NBER via FRED, indépendante des flux).
Familles [[T10Y2Y,DGS10],[UNRATE,INDPRO]]. W=120 mois, pas 3, H=12,
détendance linéaire causale dans la fenêtre (continuité dev13),
z/seuil q90 sur première moitié des positions, prospectif seconde
moitié seulement. AUC/sens/spec/lead (mois avant début de récession
pour les vrais positifs). Petit nombre de récessions : descriptif,
aucun critère de succès, provenance URL + SHA des CSV bruts.
Les 3 séries dev12 (climat/solaire/finance) ne sont PAS combinées :
domaines et pas différents, pas un même système multi-flux.

## Limites nommées d'avance
Synthétique AR(1) = ralentissement critique construit dans le
générateur (phi->1 fait monter lag1 et variance par construction) :
un succès y prouve l'agrégation, pas une alerte réelle. Score CSD
simple, pas les 29 champs ni le monolithe. Public : 1 pays, peu
d'événements, USREC daté après coup.
