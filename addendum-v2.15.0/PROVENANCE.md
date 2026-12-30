# Provenance — addendum v2.15.0 (2026-12-30)

## Instrument et théorie
Monolithe 2.15.0 `monolith/TLog_Universel_Propre.py`, 17 526
lignes, SHA-256
4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be,
assemblé depuis `monolith/modules_propre/` par
`build_propre.py`, selftest 27/27, `--verify` PROPRE_VERIFIE.
Théorie C1–C8 inchangée `theorie/TLog_theorie_C1_C8.txt`,
SHA-256
60717262c14c64d2602cfdd049115ec6e69c47792263891d4896682a55f03809.
Batteries des bras calculées avec le monolithe 2.14.0 ;
intégration 2.15.0 après verdicts gelés. Code et textes
originaux sous MIT.

## Bras 1 électricité
ElectricityLoadDiagrams20112014, Trindade (2015), UCI Machine
Learning Repository dataset 321, DOI 10.24432/C58C86, licence
CC BY 4.0, https://archive.ics.uci.edu/dataset/321.
Archive officielle téléchargée après gel du protocole :
261 335 609 octets, SHA-256
f6c4d0e0df12ecdb9ea008dd6eef3518adb52c559d04a9bac2e1b81dcfc8d4e1.
Lignes : consommation kW mesurée aux 15 minutes, clients
portugais MT_001..MT_080 utilisés, été 2014 bas, hiver
2013-2014 haut. Brut non redistribué ; records/cellules sont
des dérivés calculés par le runner publié, graines gelées.
Protocole SHA-256
ac41977286b514c5073fe3438ee1b7896f8dcb4d3bf9c075580b0713e579ff76,
deux amendements d'acquisition datés avant éligibilité.

## Bras 2 Beijing air, non évaluable
Beijing Multi-Site Air Quality, Chen (2017), UCI dataset 501,
DOI 10.24432/C5RK5G, CC BY 4.0, données Beijing Municipal
Environmental Monitoring Center, PM2.5 horaire, NA manquants.
Archive 8 192 212 octets, SHA-256
b04da438b2f331ac0ffd45aebdfec0d20d2367feb5f6948c4b1f7ce1191e33c4.
Protocole SHA-256
fcbf22fe884f8051c84128020c8e5251bcbe1bf49df06caea66d43c9cc990bd6.
Éligibilité 0/6 et 0/6, aucun mix. Brut non redistribué.

## Bras 2b parole
Speech Commands v0.02, Warden, Google (2018), CC BY 4.0,
arXiv:1804.03209, archive officielle
https://storage.googleapis.com/download.tensorflow.org/data/speech_commands_v0.02.tar.gz
2 428 923 189 octets, SHA-256
af14739ee7dc311471de98f5f9d2c9191b18aedfe957f4a6ff791c709868ff58.
Lignes : formes d'onde audio 16 kHz des mots no/yes, locuteurs
par préfixe de fichier, 40 calibration et 40 réservés disjoints.
Brut non redistribué, archive locale supprimée après hash et
extraction des dérivés. Protocole SHA-256
9ea796ce8f934f7fb815621b5e602d262c4e09fd8f0385175b93bc117afc2d6e,
amendement préfixe tar et incident redémarrage datés.

## Options w
Protocole gelé avant résultats du bras 1, SHA-256
f80c68d1213a495f41cc45cee5e13db940fd7be599f8d3766b30a49f133f76e0 ;
amendement intervalle avant jugement w, SHA-256
bda64ed3e7709375213f39f420dac00bdc2e2cfbe17a00458535aac7e6e69905.
Pondérations calculées depuis les cellules dérivées des bras 1
et 2b, calibration disjointe seulement. Banc T_log(w)
synthétique neuf, graines gelées, d(w) champ CorrelationD2 de
la batterie calculé par la même fonction correlation_d2 A2,
égalité vérifiée, cache déterministe `cache_d.json` publié.
Grilles d'invariance synthétiques, graine gelée. Aucune donnée
personnelle, aucun scalaire libre ajusté par domaine.

## Ce qui manque
Bruts tiers exclus volontairement, retéléchargeables aux
sources officielles avec les hachages ci-dessus. Aucune figure
dans cet addendum. Référence 4, T_log loi, régime, prédiction,
causalité, clinique non démontrés.
