# D multivarié + statut de calibration — rapport, 28 décembre 2026
# Privé, rien publié, protocoles gelés avant runs

## Verdict d'abord

**1. D multivarié : porte fermée, pont non fait.** Au protocole
gelé, Levina-Bickel multivarié (primaire) n'est pas monotone
utilisable sur D=1..6 dans aucune des 3 familles (0/3) ;
le pont flot n'a donc pas été exécuté, sans substitution
d'estimateur. CorrelationD2 tient 3/3 en secondaire : piste
nommée sous nouveau protocole gelé, pas un pont démontré.

**2. Statut de calibration hors échantillon : intégré et
conforme.** `statut_calibration_hors_echantillon` gradué
CALIBREE_VALIDEE_HORS_ECHANTILLON / CALIBREE_FRAGILE /
NON_VALIDEE, seuils gelés avant campagne, dans
`--calibration-d`, `--tlog-conditions` (calibration externe)
et les figures (copié, jamais recalculé). Verrous théoriques
inchangés partout : `verdict_regime = None`,
`prediction = NON_DEMONTREE`, aucun champ loi/référence 4 créé.

En langage simple : le statut empirique passe maintenant au
vert quand la calibration réussit vraiment hors échantillon,
et dit fragile ou non validée sinon — sans jamais prétendre
une loi, un régime ou une prédiction démontrée. En revanche,
la dimension géométrique multivariée au plus proche voisin
lit encore le bruit à D=1 : le pont entre géométrie et flot
reste fermé tant qu'un lecteur monotone n'est pas démontré
seul, au primaire gelé.

## 1. D multivarié — monotonie seule, puis pont si tient

Protocole gelé et haché avant runs :
`checkpoints/d_multivarie_statut/PROTOCOLE_A_GELE.md`,
SHA-256 `30a3c4b7…` ; le script refuse de tourner si le
fichier change. Banc : matrices N=2000 × P=12 flux,
D vrai 1..6, 10 répétitions/cellule, 3 familles (linéaire
gaussien, tore T^D, sinusoïdal non linéaire), 180 nuages,
bruit σ=0,01/flux, colonnes standardisées, graines neuves.
Estimateurs importés du monolithe, jamais moyennés :
LevinaBickel (primaire), TwoNN, PCA95, CorrelationD2.
Critère gelé par famille : exclusions ≤10 %, Spearman ≥0,85,
pente OLS ∈ [0,40 ; 1,60] IC95 borne basse >0, ≥4/5
incréments de médianes >0 aucun <−0,20, dynamique D6−D1 ≥2,0,
incrément D5→D6 ≥0,10, médiane D6 ≤10. Porte pont =
LevinaBickel tenu 3/3 ; critères pont gelés dans le même
protocole. Exclusions 0/60 partout.

| Estimateur | Tenu | Lecture |
|---|---|---|
| LevinaBickel (primaire) | 0/3 | médianes D1 ≈5,9–6,3 puis chute D2 ≈2,4–3,1, remontée D6 ≈5,5–7,0 ; ρ=0,42/0,47/0,14 ; renversements D1→D2 −2,79/−3,62/−3,71 |
| TwoNN | 0/3 | ρ=0,11/0,10/0,05 ; D1 médian 7,0–8,2 |
| PCA95 | 1/3 | linéaire exact 1..6 tenu ; tore pente 2,0 saturation ambiante D6=12=P ; sinusoïdal plateau D5→D6=0 |
| CorrelationD2 | 3/3 | ρ=0,969/0,986/0,986 ; pentes 0,862/1,216/0,856 ; surestimation tore D6 nommée |

De D=2 à 6, les médianes LevinaBickel croissent strictement
dans les 3 familles : l'échec est localisé à D=1, fait
descriptif qui ne rouvre pas la porte. Diagnostic d'échelle
post-hoc : à D=1, le rayon au 10e voisin est sous le
déplacement RMS du bruit après standardisation ; les
estimateurs au plus proche voisin lisent la géométrie du
bruit, D2 (rayons plus grands) et PCA (variance globale)
lisent au-dessus. Qualification descriptive : nul
permutation-colonnes > réel 9/9 (LB, TwoNN, D2), garde
ambiante 12→24 colonnes sans suivi de l'ambiant.

**Pont flot : non exécuté** (`pont: null` avec raison dans
`resultats.json`), conformément au protocole. Aucune
intégration du chantier A, monolithe/modules non modifiés
par A. Limite : régime gelé P=12, N=2000, σ=0,01,
standardisation, 3 familles simulées hypothétiques, D latent.
D2 tenu ne démontre ni pont, ni d_c, ni référence 4/T_log/
régime/prédiction. Pistes nommées non faites : nouveau
protocole gelé D2 primaire pour le pont ; balayage σ/N ;
tri des flux à faible chargement.

Provenance A : 100 % échantillons hypothétiques simulés,
aucune donnée réelle ; rejeu `resultats.json` identique
octet par octet. Note nommée : protocole gelé sous v2.8.0,
runs A importés sous v2.9.0 intégré en parallèle par B ;
code estimateur identique, A n'a rien modifié.

## 2. Statut de calibration hors échantillon gradué

Protocole gelé avant campagne :
`checkpoints/d_multivarie_statut/PROTOCOLE_B_GELE.md`,
SHA-256 `359b782b…`. Seuils constants du code, non
surchargeables par le protocole appelant, tous les critères
sans moyenne :

- **CALIBREE_VALIDEE_HORS_ECHANTILLON** : zéro fuite + tenu
  existant + R² test ln u ≥0,90, R² D ≥0,90, mae_D ≤0,10,
  réduction MAE vs nul ≥0,50, vs référence R ≥0,30, largeur
  IC95 bootstrap R ≤0,50, largeur IC95 bootstrap mae_D ≤0,20,
  taux d'identifiabilité bootstrap ≥0,90, trajectoires B ≥5.
- **CALIBREE_FRAGILE** : planchers 0,50/0,50/0,30/0,20/0,10/
  2,00/0,60/0,70/3, zéro fuite, tenu, ≥1 critère validée manqué.
- **NON_VALIDEE** sinon (fuite/refus, non tenu, métrique
  indisponible, plancher manqué).

Bootstrap R par grappes conditions (calibration-d : bloc A ;
conditions : jeu B, lignes A non fournies, limite nommée),
n_boot=200 déterministe ; bootstrap mae_D par trajectoires B.
Intégration : `20_conditions_tlog.py` (calibration externe
seulement ; mécanisme et correction non linéaire =
NON_VALIDEE nommés), `22_calibration_d.py` (tous chemins,
refus/garde m = NON_VALIDEE), `19_figures.py` (copié
extraction/sidecars/étiquette macro, absent = null, jamais
recalculé), gouvernance schémas v2, capabilities. Aucune
nouvelle route/argument, statuts existants inchangés.

Campagne (données existantes calibration_d/conditions_tlog
+ fragile synthétique) :

| Cas | Gradué | mae_D | R² ln u |
|---|---|---|---|
| Quartique / sextique / leurre 2,5 | VALIDEE ×3 | 0,003–0,005 | 1,000 |
| ERA5 / solaire / finance réels | FRAGILE ×3 | 0,217 / 0,240 / 0,063 | 0,961 / 0,928 / 0,997 |
| Fragile dérive synthétique | FRAGILE | 0,151 | 0,958 |
| Sans référence, fuites, mécanisme, même jeu | NON_VALIDEE (refus rc 2 quand fuite) | — | — |
| Conditions calibré C7 | VALIDEE | 0,013 | 0,999 |
| Figures macro | sidecar [VALIDEE, FRAGILE, null] | — | — |

Écart nommé : finance attendue validée, sortie fragile sur
le seul taux d'identifiabilité bootstrap 0,87 < 0,90 gelé,
aucun seuil déplacé. Limites : seuils = conventions gelées,
pas constantes physiques ; mae_D en unités D déclarées ;
bootstrap grappes grossier à 5–6 conditions ; R² = structure
de pente, pas prédiction absolue ; SHA distinct ≠
indépendance ; validée simulée en partie algébrique.
Validée/fragile ≠ loi, ≠ référence 4, ≠ régime,
≠ prédiction supérieure — toujours non démontrés.

## Livrable

- Monolithe : `monolith/TLog_Universel_Propre.py`, version
  `2.9.0-universel-propre-statut-calibration`, schéma
  `tlog-universel-propre-v9`, 14 925 lignes, SHA-256
  `8b81ee19790f1f13dce0c11519c2e51f4a778591aaa10325a626537add18d406`,
  sceau `28b3129b…` vérifié, `--verify` code 0
  `PROPRE_VERIFIE`, régénération `modules_propre` identique
  octet par octet (revérifiée à la synthèse), archive
  `a17b6068…` intacte.
- `--selftest` 22/22 ; autotests étendus calibration_d 16/16,
  conditions 12/12, figures 10/10, gouvernance 11/11.
- Équivalence qualification/ancres vs baseline 2.8.0 :
  identique hors gouvernance et sceau source.

## Provenance

Chantier A : `checkpoints/d_multivarie_statut/RAPPORT_A.md`,
protocole, script, résultats, diagnostic, manifeste A.
Chantier B : `checkpoints/d_multivarie_statut/RAPPORT_B.md`
(copie racine `RAPPORT_STATUT_CALIBRATION_B.md`), protocole,
campagne, résultats, manifeste B. Nature des lignes :
simulé = échantillons hypothétiques graines écrites ;
réel B = tables provenancées des campagnes calibration_d/
conditions_tlog. Privé, rien publié.
