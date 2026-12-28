# Provenance dev22-3 rang causal (2026-12-28)

Protocole gelé avant téléchargement complet : PROTOCOLE.md,
SHA-256 56a85a2657c944af2b743984e20a768bebc1a539ed1403a2476b1be6cd676711.
Nature des lignes : mesures instrumentales / comptes de catalogue
officiels, agrégés en mensuel selon le protocole, aucun échantillon
hypothétique, aucune valeur inventée. Fin commune 2025-12.

## hydrologie_debit
- source : https://waterservices.usgs.gov/nwis/dv/?format=json&sites=07010000&startDT=1900-01-01&endDT=2025-12-31&parameterCd=00060&statCd=00003
- brut : data/hydrologie_debit_brut.json
- brut SHA-256 : ed94f71f18fe35a40ee59de54935509027bf370e2f25faa550aa01eb12f1b75b
- site : Mississippi River at St. Louis, MO ; variable : Streamflow, ft&#179;/s (ft3/s)
- tronçon contigu retenu : (1900, 1) à (2025, 12), n=1512 mois
- préparé : data/hydrologie_debit.csv SHA-256 2c818f91f2ed1f20e60515208083ec07aa81d409bdc36eb4779496355084c878

## niveau_marin
- source : https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=monthly_mean&application=dev22&begin_date=19000101&end_date=20251231&datum=MSL&station=8518750&time_zone=gmt&units=metric&format=json
- brut : data/niveau_marin_brut.json
- brut SHA-256 : 5cc912132a2e18f44b0f67852c5a40012e27b0b7f47042d285884bbe53609be8
- station : {'id': '8518750', 'name': 'The Battery', 'lat': '40.7006', 'lon': '-74.0142'}
- tronçon contigu retenu : (1920, 6) à (2025, 12), n=1267 mois
- préparé : data/niveau_marin.csv SHA-256 04d20e6fedb54f7e9abf5a25c958e98f97d9697a49197645be35f6e3bb9bfe3e

## geomagnetique_ap
- source : https://kp.gfz.de/app/files/Kp_ap_Ap_SN_F107_since_1932.txt
- brut : data/geomagnetique_ap_brut.txt
- brut SHA-256 : ab8852339211442713043acabb76b15ded94179eb840fb3c6800156f6efac9ed
- licence/citation : CC BY 4.0 (en-tête du fichier), citer Matzka et al. 2021 doi:10.1029/2020SW002641, données doi:10.5880/Kp.0001
- tronçon contigu retenu : (1932, 1) à (2025, 12), n=1128 mois
- préparé : data/geomagnetique_ap.csv SHA-256 1d4f4c992eff1f020e9e458bc1d080e2484c2411a77e533ea01a639b1f36c8af

## sismique_compte
- source : https://earthquake.usgs.gov/fdsnws/event/1/query?starttime=YYYY-01-01&endtime=YYYY+1-01-01&minmagnitude=5.0&format=csv&orderby=time-asc&limit=20000
- brut : data/sismique_compte_brut_YYYY.csv (1973-2025)
- événements M>=5,0 total 1973-2025 : 88357 (SHA-256 par année dans provenance.json)
- tronçon contigu retenu : [1973, 1] à [2025, 12], n=636 mois
- préparé : data/sismique_compte.csv SHA-256 b18f45b6679f4b969e6decfd7777aa2a7ac4106d3e65150901e65a5cf677ff65

Manque / limites : ruptures de mesure possibles (station, datum,
catalogue sismique, types de magnitude), géomagnétique adjacent au
solaire physiquement, aucune vérité terrain, événement par construction.
