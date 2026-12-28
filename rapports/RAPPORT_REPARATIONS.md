# Réparations des trois chemins + rotation/ablation — 28 décembre 2026

Verdict d'ensemble : **1 réparation tient et est intégrée (découplage garde m), 1 partielle non intégrée (votes), 1 réfutée (orientation C4), rotation 5/6 et ablation 7/8 avec deux fragilités nouvelles nommées.** Privé, rien publié. Monolithe propre 2.4.0, 11 173 lignes, SHA-256 `6f1b6fc48b46173415cd3b67ae8f2d1e4e49bbc678e9a297ba78759dae37c8c1`, sceau vérifié, `--verify` code 0, selftest 18/18, régénération byte-identique, archive intacte `a17b6068…`. Protocoles gelés et hachés avant données, graines neuves disjointes partout. Candidat ≠ régime démontré ; référence 4, T_log universel, régime et prédiction restent non démontrés.

En simple : la garde m ne bloque plus le candidat transition à tort, une protection contre les rampes lisses la remplace, et les témoins restent bloqués. Les votes s'améliorent sans tenir leur barre. Retourner C4 ne répare pas la prédiction. La rotation montre que la loupe choisit le maillon de la chaîne causale, et l'ablation montre ce qui porte vraiment le candidat.

## 1. Découplage garde m — TIENT 4/4, intégré
Rapport : `checkpoints/reparations/1_decouplage/RAPPORT.md` (protocole `f7b3bba8…`, graines 7101–7536).
- Sensibilité 20/24 (Ising 9/12 au seuil du critère, Kuramoto 5/6, percolation 6/6), FP primaires 0/40, sigmoïde+bruit 0/16 bloquée par protection pic R (max 1,66 < 2,0) alors qu'elle rejette les nuls. Ancien couplage 2/24 candidats.
- Garde réparée au banc : échappatoire bruit bas supprimée, lisses non-artefact 27/27 ; trou nommé TwoNN suit avec LB < 0,5 (Kuramoto, sigmoïde AR) — proposition « indéterminé TwoNN seul » non appliquée, à geler.
- Adversarial sigmoïde hétéroscédastique 4/4 candidat (descriptif gelé) : candidat ≠ régime.
- **Intégration 2.4.0** (`modules_propre/18_portes.py`) : garde m bloque dimension/seuil-4/T_log seulement, protection pic `_portes_protection_pic` rapportée et requise pour candidat transition (désactivable seulement par protocole préenregistré `protection_pic_requise:false`), autotest portes étendu. Votes et prédiction inchangés.

## 2. Votes ancres — PARTIEL, non intégré
Rapport : `checkpoints/reparations/2_votes/RAPPORT.md` (protocole `b481d81a…`, A 63 séries, B neuf 66).
- Rang nul C7/C8 + accord 2 classes : correct 29/54 (53,7 %), faux régime 12/54, FP témoins 0/12 ; ancienne règle 0/54 mêmes A/B. Barre manquée : faux 12 > correct/3 = 9,7.
- Saturation 14/18, transition 10/18, surge 5/18 ; logistique 0/9 (biais de famille partagé C1+C4) ; C3/C6 quasi muets contre leurs nuls.
- Non intégré : candidat de vote ≠ candidat de porte, nouveau gel exigé pour brancher cascade/Holm/anti-bord/protection avec cette règle.

## 3. Orientation C4 — ECHEC_BASELINE, réfuté
Rapport : `checkpoints/reparations/3_orientation/RAPPORT.md` (protocole `43fa00cc…`, A 4 000 / B 8 000 origines neuves).
- Signe lag1 appris sur A = −1, identique hérité ; AUC stratifiées par famille toutes ≈ 0,5, AUC regroupées loin de 0,5 : effet entre familles, pas timing. Aucun signe C4 universel (Ising +, pitchfork/Kuramoto −).
- Brier B 0,2002 vs persistance 0,1833, rappel 0. Retourner C4 ne répare pas ; chemins nommés non appliqués (standardisation intra-famille, signe par famille), nouveau gel requis.

## 4. Rotation flux cible contrôle axe + ablation
Rapport : `checkpoints/reparations/4_rotation_ablation/RAPPORT.md` (protocole `3d667774…`, graines 910001+/920001+).
- Rotation 5/6 : détection 8/8 brutes et familles, ordre mono 8/8 ; **A5 non tenu, résultat principal** : brutes lisent seuil précoce 40 %, familles un vote seuil tardif 65 % — deux seuils réels, chaîne causale, la loupe choisit le maillon. Témoins FP 1/8 brutes, 4/8 familles (flux lisse amplifié). Bord masqué 4/4, contrat 20/20.
- Ablation 7/8 : porteurs = protection pic (−protection → FP lisse 6/6), flux principal, découplage. **Fragilité nouvelle** : −flux lisse → 0/8, p fbm 0,05 → 0,41–0,63 ; rapporter p fbm + composition familles avec tout candidat. Chaque nul seul redondant sur ce banc ; classes effet candidat primaire 0/24 chacune, −C7 plus portante sur votes ; prédiction composite C1–C8 Brier constante rappel 0 ; T_log −garde m évalue 4/8, −C2/−C6 fabrique accord lisse (avertissement).
- Historique : rotation déjà appliquée familles un vote (chantier 3/dev20), `--rotation` monolithe autotest+exemple seulement, jamais banc gelé multi-tables témoins/bord avant ce lot. Ablation systématique classes/flux/nuls/gardes absente des rapports avant ce lot.

## Provenance
100 % synthétique maison, formules/graines/protocoles gelés hachés avant données dans chaque checkpoint, manifestes SHA256 vérifiés (133 + 290 + 14 + 107 fichiers). Aucune donnée externe, aucune conclusion clinique/financière/climatique. Privé, rien publié.
