# Protocole gelé audit V4.8.0 — 29 déc 2026 avant retest
Nouveautés testées: trajectoire z_gap V4.7, bell-peak V4.7.1, trio dynamique V4.8 (force/vitesse-persistance/direction).
Systèmes 20 graines neuves chacun n=600, X=[s, roll1, |s|], fenêtres=5, n_null=9:
durable (moy/var shift moitié), transient (burst milieu retour), bell (var bump milieu), témoins AR1 stationnaire, GARCH stationnaire.
Portes: durable étiquette DURABLE_SHIFT ou TRAJECTORY_REGIME_SHIFT_DETECTED >=70%; transient TRANSIENT_REVERSIBLE_EXCURSION ou bell détecté >=50%; témoins fausses DURABLE/shift <=20% chacun.
Aucune adoption telle quelle; candidates classées intégrer/tester/refuser.
Amendement avant tout résultat (coût mesuré >12 s/trajectoire): 8 graines/système, n=400, n_null=7. Portes inchangées en proportions.
