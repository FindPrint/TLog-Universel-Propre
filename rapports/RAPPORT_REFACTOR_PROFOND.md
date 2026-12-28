# Refactor profond du monolithe privé — 27 décembre 2026
Go de Zackary 11 h 41. Privé, rien publié, tests hors monolithe.
Original V3.2.4 intact début/fin :
f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464.
Copie avant 7978b572... 21 880 lignes, après
3ee8cb1521a36e7b82dc38561e5018fa61a740ee9384de09fc7b14b260af0909,
22 015 lignes. Checkpoints checkpoints/refactor_profond/.

## Chantier 1 — champs dans leurs classes
Les formules de la section 03 étaient déjà groupées par classe ;
sous-sections physiques explicites ajoutées : C1 saturation,
C2 criticité, C3 dynamique-complexité, C4 chaos, puis registre commun
et batterie native unique. Registre V25_BATTERY_CLASSES inchangé en
contenu. Partagés nommés, non dupliqués : dfa_alpha sert C1 DFA_Dim et
C4 Hurst ; TwoNN champ C2, témoin de l'ancre C3 ; spectral_beta_detail
produit les cinq champs spectraux C4 ; multifractal_spectrum les deux
multifractaux. Sceau section 03 mis à jour c06320f3..., parent
085e3d90... Équivalence : toutes sorties identiques, --verify ne
diffère que par les octets et l'empreinte de la section 03.
SHA après chantier 1 : c4e0b713...

## Chantier 2 — un seul moteur de lecture
Vérifié par grep après la section 20 : ancres et C5 appellent la seule
batterie native _v25_legacy_battery ; l'axe privé lit les flux.
Aucune route privée n'appelle F3, sauf l'ancien support D2 de la
qualification, retiré au chantier 3. Carte en tête mise à jour :
moteur unique, F3 section 09 moteur témoin dormant nommé, rien
supprimé. SHA après chantier 2 : 18953d1c...

## Chantier 3 — qualification, un seul code
Section 24 réécrite en implémentation unique lisible : support,
intégrité source, contrat de nul, temps et unités, sélection
prospective sans fuite, fenêtre Theiler, support D2. Elle n'appelle
plus S55/S57/S61/S62 ; leurs contrats et routes restent dormants
nommés. Verdicts identiques sur les cas testés : bin200 qualifié,
refus temps sans provenance, série courte refusée. Écarts nommés :
noms de contrats simplifiés (S57_contrat_temps devient temps_unites,
même raison), support D2 descriptif sans valeur, autotest 5/5 avec
refus temps ajouté.

## Équivalence globale avant/après, graines fixes
--capabilities, --private-ancres, --private-c5 n-null 2,
--private-next, --mode axe quantique nulls 9 : sorties identiques.
Autotests dev1/dev2/dev3/dev6 identiques, qualification 5/5.
--verify retourne 1 avant et après, sceau global du parent déjà non
vérifié depuis les sections privées, pas un nouveau défaut.

## Limites honnêtes restantes
Sections 01-02A, 04-19 non déplacées : leurs sceaux et dépendances
croisées restent. F3 non fusionné, audit séparé RAPPORT_AUDIT_F3.md.
Qualification lieu physique fin de fichier, lieu logique avant C1-C5.
