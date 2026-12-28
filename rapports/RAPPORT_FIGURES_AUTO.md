# Rapport figures, auto, monolithe V3, S80-D — 28 décembre 2026

Privé, rien publié. Protocoles gelés avant résultats partout.

## Verdicts

1. **Figures micro/méso/macro : OUI lecture humaine en opt-in, NON étiquettes/prédiction.**
   Intégrées monolithe v2.5.0 `--figures` défaut OFF. Test proxy pixel : seuil erreur médiane 0,020 % étendue, zone 0,034 %, étiquettes macro 4/4, relations 4/5, 0 faux candidat. Perte 99,5 % des champs JSON : figure ne remplace jamais JSON, aucune information nouvelle. Aucun humain testé, proxy nommé.
2. **Rotation+ablation automatique : NON**, ni défaut ni opt-in auto. Coût tenu 1,19×, FP tenu, gain chaîne 6/6, mais étiquette sigmoïde échouée 6/6 SOLIDE, ablation porteurs fantômes 3/6 stationnaire, gouvernance : automatisme ne peut fabriquer déclaration IID. Route `--rotation` manuelle reste opt-in, lue jointe à `--cassure`, ablation seulement si SOLIDE.
3. **Options dormantes : 139/158 non actives par défaut inventoriées classées risque.**
   Jamais auto-déclaration 74, jamais auto-garde/décision 11, opt-in coût 13, déjà auto interne 20. Auto seulement lectures bon marché : qualification, gouvernance, ancres n-null 0, aiguillage descriptif.
4. **Monolithe externe V3 agnostique : ne pas adopter, rien copier tel quel.**
   Empilement archive+propre+extensions+survie, 19 164 lignes, versions incohérentes, compactage silencieux, moyenne niée, bug DFA, gates sans protocole seuils codés. Seule famille candidate : `--survie` après réécriture propre (KM exact, Cox HR 0,302 vrai 0,333, abstention Schoenfeld ; faux signal divergence sur nul à corriger). Décision Zackary : route durée/événement dans universel ou à côté.
5. **S80-D RG : mécanisme conditionnel TENU, référence 4 universelle RÉFUTÉE même test.**
   Quartique φ⁴ R̂=4,00005 IC95 [3,996;4,004] hors-échantillon ; sextique φ⁶ R̂=3,001 ; non-linéaire R̂=4,003 ; leurre R=2,5 retrouvé ; leurres sans référence quasi-4 par artefact de grille rejetés par garde-fous gelés. Estimateurs série unique NON TENUS : médiane C3 D=4 1,547, AUC 0,538, champs lisent couplage pas D, non-identifiabilité tenue, artefact m confirmé d TwoNN m=4 dans [3,5;4,5] 156/156. « 4 » = signature φ⁴ en dimension d'espace, retrouvable seulement axe D déclaré + multi-échelles + opérateur identifié + garde-fous + garde m. T_log/référence 4 générale toujours non démontrés.

## Livrable

Monolithe propre v2.5.0-universel-propre-figures-opt-in, 12 017 lignes,
SHA-256 47634dbedfefe2083f9510e35b73a67468eeba7ddf0033b91ffaa076bdb7ac2e,
verify rc0, selftest 19/19, régénération byte-identique, équivalence sans flag zéro feuille mesurée différente, archive intacte a17b6068…

## Détail

- Audit V3 : checkpoints/figures_auto/audit_v3/RAPPORT_AUDIT_V3.md
- Figures test : checkpoints/figures_auto/figures/RAPPORT_FIGURES_TEST.md
- Intégration figures : checkpoints/figures_auto/figures/RAPPORT_INTEGRATION_FIGURES.md
- Auto : checkpoints/figures_auto/auto/RAPPORT_AUTO_TEST.md, inventaire_options.json/csv
- S80-D : checkpoints/figures_auto/s80d/RAPPORT_S80D.md
