# Protocole gelé S82 — Lot C estimateurs / cartes / validation (28 déc. 2026)

Gelé AVANT tout run du lot. Privé, rien publié, monolithe intact
(lecture seule, importé comme module ; SHA-256 au départ :
8b81ee19790f1f13dce0c11519c2e51f4a778591aaa10325a626537add18d406,
version 2.9.0-universel-propre-statut-calibration).
Graines neuves : espace S82, base 82000000, offsets par bras
(A +100000, interactions +200000, B +300000, C +400000), une graine
par série, jamais réutilisée entre bras. Aucune moyenne d'ancres :
chaque estimateur est jugé seul ; une famille est résumée par
comptages et médiane/min/max des SCORES de ses membres (jamais par
moyenne des valeurs, non commensurables). Aucun réglage après lecture
des résultats ; tout écart au protocole sera nommé dans le rapport.

## Objet mesuré
Batterie du monolithe `batterie_champs` = 29 champs
(C2 rugosité 7, C3 transition 5, C5 complexité 6, C6 chaos 11 dont
SpectralRegime catégoriel, exclu des scores numériques), plus champs
directs C1 confinement (5) et C4 ralentissement (4) : 38 champs au
total, 37 numériques. Séries brutes telles que générées (échelles du
générateur déclarées ci-dessous, pas de z-score ajouté : la route
--ancres n'en fait pas).

## Bras A — estimateurs / familles / interactions vs flux indépendants
n=1024, 8 répliques par condition, 32 conditions (256 batteries) :
blanc gaussien ; AR(1) phi ∈ {-0.8,-0.4,0,0.4,0.8,0.95,0.99}
(variance stationnaire 1) ; fGn H ∈ {0.1,0.3,0.5,0.7,0.9} (synthèse
spectrale, variance 1) ; logistique r ∈ {3.2,3.57,3.83,3.99} ;
Lorenz x/10 rho ∈ {10,28,60} (RK4 dt=0.01, décimation 10) ;
OU theta ∈ {0.001,0.01,0.1,0.5} (variance 1) ;
sinus période 64, SNR amplitude/bruit ∈ {30,3,1,0.3} ;
marche aléatoire ; tendance linéaire pente ∈ {0,0.001,0.01} + bruit.
Contrastes gelés (AUC signée P(groupe2>groupe1)+½ égalités) :
blanc→AR0.95, blanc→fGn0.9, blanc→logistique3.99, blanc→sinus SNR3,
blanc→marche, OU0.5→OU0.001, AR-0.8→AR0.8, blanc→Lorenz28.
Monotonie : Spearman poolé valeur vs paramètre dans les familles
graduées AR, fGn, OU, sinus SNR, logistique, Lorenz, tendance.
Stabilité : IQR intra-condition médian (relatif à l'IQR global).
Redondance/interactions entre estimateurs : matrice Spearman sur les
256 séries ; doublon si |rho|>=0.90 ; médiane |rho| intra-famille vs
inter-familles.
Interactions facteur : AR phi ∈ {0,0.9} × bruit d'observation
∈ {0,0.5,2} × n ∈ {256,1024}, 8 répliques (96 batteries).
Indice d'interaction = [effet phi à bruit 2 − effet phi à bruit 0]
/ écart-type poolé (phi=0,bruit=0,n=1024) ; signalé si |I|>0.5.
Critères gelés : « discriminant » si max|AUC−0.5|>=0.35 sur les 8
contrastes ET disponibilité >=90 % ; « monotone » si |Spearman|
>=0.8 dans au moins une famille graduée.

## Bras B — cartes micro / méso / macro, signe, contradictions, incertitude
6 systèmes longs N=8192, 3 répliques : blanc, AR0.95, fGn0.9,
logistique3.99, Lorenz28, marche.
Échelles fenêtre : micro 128 (6 fenêtres non chevauchantes),
méso 512 (6), macro 2048 (3) par série.
Signe_vs_nul : signe(médiane système-échelle − médiane blanc même
échelle). Signe_pente : signe(médiane macro − médiane micro).
Contradictions : parmi les 16 estimateurs « dimension » gelés
(Higuchi, Katz, Petrosian, Sevcik, BoxCounting, DFA_Dim,
CorrelationD2, InformationD1, TwoNN, VisibilityGraph, FisherInfo,
LevinaBickel, PCAIntrinsic95, LocalPCA, GraphDimension, MFA_Dim),
fraction de paires de signes_pente non nuls opposés, par système ;
idem signe_vs_nul par système-échelle. Incertitude : IQR des
fenêtres (poolé répliques) et largeur d'IC bootstrap 95 % de la
médiane (500 tirages, graine S82 fixe d'analyse 82999999).
Disponibilité par échelle rapportée (un None est un résultat).
Neuf orientations temporelles gelées, sur le segment n=1024 de tête :
1 avant, 2 arrière, 3 signe inversé −x, 4 différenciée,
5 intégrée (cumsum centrée, détendancée linéaire), 6 décimée ×2,
7 décimée ×4, 8 blocs de 64 inversés en ordre, 9 mélangée
(permutation seedée, nul). Invariance par estimateur : Spearman du
profil des 18 séries avant vs orientation ; « invariant » si >=0.9 ;
changement standardisé médian aussi rapporté.
Variations n : préfixes {256,512,1024,2048,4096} ; cadence :
décimation {1,2,4,8} puis 1024 points. Dérive standardisée =
médiane_séries(valeur extrême − valeur base)/IQR inter-systèmes à la
base ; fraction de séries monotones en log n / log cadence.

## Bras C — validation indépendante, observables physiques, systèmes et échelles réservés
Systèmes jamais utilisés aux bras A/B pour régler quoi que ce soit
(aucun réglage n'existe) ; étiquettes physiques jointes APRÈS calcul
des estimateurs (cécité du calcul). Baselines simples gelées :
écart-type, lag-1, moyenne |diff| — calculées hors monolithe.
1. Ising 2D Metropolis damier, série m(t) 1024 balayages après
   500 de chauffe, T ∈ {1.8,2.0,2.15,2.269,2.4,2.6,3.0,3.5} ;
   L=32, 4 répliques ; échelles réservées L=16 et L=48, 3 répliques.
   Observables mesurées : |m| moyen, susceptibilité chi=L²·Var(m)/T,
   énergie par spin. Tc exacte Onsager 2.269185314 (jugement
   post-hoc seulement). Localisation : T* = milieu de l'intervalle
   de grille au plus grand |saut de médiane| ; erreur |T*−Tc|.
2. Kuramoto champ moyen N=128, K ∈ {0,0.5,1,1.5,2,3,4}, 4 répliques,
   série r(t) n=1024 ; observable mesurée r moyen.
3. Lorenz-96 N=20, F ∈ {2,4,6,8,12,16}, 4 répliques, série x0(t)
   n=1024 décimée ; observable mesurée énergie moyenne mean(x²).
Critère gelé par estimateur et par système : « suit l'observable »
si |Spearman poolé estimateur vs observable| >= 0.8 ;
« au-delà des baselines » si en plus > meilleure baseline + 0.05 ;
« baseline suffit » si suit sans dépasser ; sinon « ne suit pas ».
Aucune conclusion de régime, de référence 4 ni de T_log n'est
autorisée par ce protocole : analyse seulement.

## Sorties
checkpoints/s82_estimateurs/ : ce protocole + SHA, script,
CSV par bras (une ligne par batterie, champs bruts), JSON de
synthèse, figures PNG, MANIFEST_SHA256.txt.
Rapport : RAPPORT_LOT_C_ESTIMATEURS.md à la racine du dossier privé.
