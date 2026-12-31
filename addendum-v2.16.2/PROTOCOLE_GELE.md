# Protocole gelé — retest théorème TLog 2.16.1, trois pistes, solutions propres
Date gel: 2026-12-30 20:52 EST, avant tout résultat lu de ce lot.
Choix Zackary 20:51 EST. Lot 311 autre agent non perturbé (batteries terminées à la reprise, resultats.json présent 20:51, non lu ici).

## Fichiers
- 2.16.0 SHA e229967d... 18496 lignes; 2.16.1 SHA 42bcf32d... 18516; théorie 60717262...; TLog a9cf6880...
- Référence propre 2.15.0 SHA 4057bcb4... 17526 lignes.

## 1 Retest (portes)
- Preuves relues: hypothèses cachées listées; théorème jugé sur énoncé exact, pas sur annonce.
- verify rc0 PROPRE_VERIFIE; selftest complet; refus sans opt-in rc2; mode complet; séparabilité CSV neuf; flot CSV Bernoulli bruité A/B, leurre aléatoire, fuite A/B.
- Équivalence anciennes routes: diff structurel 2.15.0 vs 2.16.1 (hors theoreme/gouvernance/version/sceau) + sorties identiques sur entrées synthétiques gelées pour routes échantillonnées (ancres, rang, mixes refus, conditions refus).
- Écarts annoncés vs mesurés nommés. Aucune acceptation sans retest.

## 2 Trois pistes
- Piste A: IC95 bootstrap grappes (blocs/trajectoires) sur (R,s,a) + permutation D bloc B, hors code monolithe d'abord (harnais externe), graines gelées 20261230, B=200 permutations, bootstrap 200.
- Piste B: vrai jeu multi-échelles: Ising 2D/3D simulé neuf (graines neuves, jamais PASS recyclé) OU réel réservé; construire (D,b,u,bloc) avec u observable déclarée avant valeurs; A/B disjoints; portes: R2_B>0.5, réduction MAE>=30% vs constante, permutation p<0.05, IC95 R largeur <2. Sinon NON_CONFIRME/FRAGILE.
- Piste C: note formelle après résultats seulement, séparant prouvé/empirique/non démontré.

## 3 Solutions propres candidates (prédiction)
Candidates agnostiques, aucun domaine codé, aucun 4 figé:
 S1 intensivité+support comme garde (descriptif, pas prédiction)
 S2 vecteur tension perte moyennage comme feature rang
 S3 abstention observabilité (couverture vs exactitude)
 S4 mixes locaux calibrés (déjà 2.15.0, rappel borné)
 S5 w mesuré intervalles signés (déjà testé, rappel)
Test prédiction neuf: tâche synthétique multi-régimes graines neuves + baseline simple; porte: gain AUC >=+0.03 hors échantillon vs baseline, sinon non tenue. Aucune prédiction revendiquée sans porte.

## Intégration
Seulement candidates tenues, opt-in, monolithe+théorie ensemble; théorie modifications minimales seulement sur décision Zackary (aucune ici sans son mot sur texte). Addendum préparé non publié.

## Amendement transport/calcul (avant tout résultat pistes lu)
Run initial tué après ~10 min: Ising Metropolis boucles Python trop lent, log bufferisé,
aucun résultat pistes lu. Remplacé par Ising checkerboard vectorisé, mêmes D/L/Tc/graines,
bootstrap réduit 200->100 refits (grappes), permutation 200 inchangée. Portes inchangées.
